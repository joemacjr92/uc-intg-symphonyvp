"""Tests for Symphony VP native OSD Remote commands and menu safety."""
import asyncio
import unittest
from unittest.mock import AsyncMock, Mock

from ucapi import StatusCodes
from ucapi.remote import Attributes, Commands, States

from intg_symphonyvp.api_client import SymphonyApiError
from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.device import SymphonyVPDevice
from intg_symphonyvp.remote import (
    BUTTON_MAPPING,
    KEY_COMMANDS,
    SIMPLE_COMMANDS,
    UI_PAGES,
    SymphonyVPRemote,
    create_remote,
)


class FakeMenuDevice:
    """Bind the real menu methods to a small fake device/client."""

    _menu_action_unlocked = SymphonyVPDevice._menu_action_unlocked
    _dashboard_action_unlocked = SymphonyVPDevice._dashboard_action_unlocked
    open_menu = SymphonyVPDevice.open_menu
    close_menu = SymphonyVPDevice.close_menu
    open_dashboard = SymphonyVPDevice.open_dashboard
    close_dashboard = SymphonyVPDevice.close_dashboard
    toggle_dashboard = SymphonyVPDevice.toggle_dashboard
    toggle_menu = SymphonyVPDevice.toggle_menu
    send_menu_key = SymphonyVPDevice.send_menu_key

    def __init__(self):
        self.is_connected = True
        self.name = "Test VP"
        self._menu_lock = asyncio.Lock()
        self._client = Mock()
        self._client.get = AsyncMock(return_value={"open": False, "page": None})
        self._client.request = AsyncMock(return_value={})


class MenuDeviceTests(unittest.IsolatedAsyncioTestCase):
    def make_device(self):
        return FakeMenuDevice()

    async def test_dashboard_device_actions_use_explicit_api_requests(self):
        device = self.make_device()
        self.assertTrue(await device.open_dashboard())
        device._client.request.assert_awaited_once_with(
            "POST", "/api/menu/open", {"page": "dashboard"}
        )

        device._client.request.reset_mock()
        self.assertTrue(await device.close_dashboard())
        device._client.request.assert_awaited_once_with(
            "POST", "/api/menu/close", None
        )

    async def test_dashboard_api_failure_returns_false_without_retry(self):
        device = self.make_device()
        device._client.request.side_effect = SymphonyApiError(
            "service unavailable", status_code=503
        )
        self.assertFalse(await device.open_dashboard())
        device._client.request.assert_awaited_once_with(
            "POST", "/api/menu/open", {"page": "dashboard"}
        )

    async def test_dashboard_close_api_failure_returns_false_without_retry(self):
        device = self.make_device()
        device._client.request.side_effect = SymphonyApiError(
            "service unavailable", status_code=503
        )
        self.assertFalse(await device.close_dashboard())
        device._client.request.assert_awaited_once_with(
            "POST", "/api/menu/close", None
        )

    async def test_dashboard_toggle_opens_when_dashboard_is_closed(self):
        device = self.make_device()
        self.assertTrue(await device.toggle_dashboard())
        device._client.get.assert_awaited_once_with("/api/menu")
        device._client.request.assert_awaited_once_with(
            "POST", "/api/menu/open", {"page": "dashboard"}
        )

    async def test_dashboard_toggle_closes_when_dashboard_is_open(self):
        device = self.make_device()
        device._client.get.return_value = {
            "open": True, "owner": None, "page": "dashboard"
        }
        self.assertTrue(await device.toggle_dashboard())
        device._client.request.assert_awaited_once_with(
            "POST", "/api/menu/close", None
        )

    async def test_dashboard_toggle_replaces_another_open_osd_page(self):
        device = self.make_device()
        device._client.get.return_value = {
            "open": True, "owner": "homeassistant", "page": "tune"
        }
        self.assertTrue(await device.toggle_dashboard())
        device._client.request.assert_awaited_once_with(
            "POST", "/api/menu/open", {"page": "dashboard"}
        )

    async def test_dashboard_toggle_handles_open_box_page_with_null_page(self):
        device = self.make_device()
        device._client.get.return_value = {
            "open": True, "owner": None, "page": None
        }
        self.assertTrue(await device.toggle_dashboard())
        device._client.request.assert_awaited_once_with(
            "POST", "/api/menu/open", {"page": "dashboard"}
        )

    async def test_dashboard_toggle_rejects_missing_or_malformed_state(self):
        states = (
            {},
            {"open": False},
            {"open": True},
            {"open": 1, "page": None},
            {"open": True, "page": 1},
            {"open": True, "page": ""},
            {"open": False, "page": "dashboard"},
        )
        for state in states:
            with self.subTest(state=state):
                device = self.make_device()
                device._client.get.return_value = state
                self.assertFalse(await device.toggle_dashboard())
                device._client.request.assert_not_awaited()

    async def test_dashboard_toggle_does_not_act_when_state_read_fails(self):
        device = self.make_device()
        device._client.get.side_effect = SymphonyApiError("offline")
        self.assertFalse(await device.toggle_dashboard())
        device._client.request.assert_not_awaited()

    async def test_dashboard_toggle_does_not_retry_ambiguous_open_or_close(self):
        cases = (
            ({"open": False, "page": None},
             SymphonyApiError("service unavailable", status_code=503),
             "/api/menu/open"),
            ({"open": False, "page": None},
             SymphonyApiError("timed out"),
             "/api/menu/open"),
            ({"open": True, "page": "dashboard"},
             SymphonyApiError("service unavailable", status_code=503),
             "/api/menu/close"),
            ({"open": True, "page": "dashboard"},
             SymphonyApiError("timed out"),
             "/api/menu/close"),
        )
        for state, failure, expected_path in cases:
            with self.subTest(state=state):
                device = self.make_device()
                device._client.get.return_value = state
                device._client.request.side_effect = failure
                self.assertFalse(await device.toggle_dashboard())
                expected_data = {"page": "dashboard"} if expected_path.endswith("/open") else None
                device._client.request.assert_awaited_once_with(
                    "POST", expected_path, expected_data
                )

    async def test_dashboard_toggle_serializes_two_rapid_requests(self):
        device = self.make_device()
        state = {"open": False, "page": None}
        actions = []

        async def get_state(_path):
            await asyncio.sleep(0.01)
            return dict(state)

        async def request(_method, path, data):
            actions.append((path, data))
            if path.endswith("/open"):
                state.update(open=True, page="dashboard")
            else:
                state.update(open=False, page=None)
            return {}

        device._client.get.side_effect = get_state
        device._client.request.side_effect = request
        results = await asyncio.gather(
            device.toggle_dashboard(),
            device.toggle_dashboard(),
        )
        self.assertEqual(results, [True, True])
        self.assertEqual(actions, [
            ("/api/menu/open", {"page": "dashboard"}),
            ("/api/menu/close", None),
        ])

    async def test_toggle_opens_when_menu_is_closed(self):
        device = self.make_device()
        self.assertTrue(await device.toggle_menu())
        device._client.get.assert_awaited_once_with("/api/menu")
        device._client.request.assert_awaited_once_with("POST", "/api/menu/open", {})

    async def test_toggle_closes_when_menu_is_open(self):
        device = self.make_device()
        device._client.get.return_value = {"open": True}
        self.assertTrue(await device.toggle_menu())
        device._client.request.assert_awaited_once_with("POST", "/api/menu/close", {})

    async def test_toggle_rejects_missing_or_non_boolean_open_state(self):
        for state in ({}, {"open": 1}, {"open": None}, None):
            with self.subTest(state=state):
                device = self.make_device()
                device._client.get.return_value = state
                self.assertFalse(await device.toggle_menu())
                device._client.request.assert_not_awaited()

    async def test_toggle_does_not_act_when_state_read_fails(self):
        device = self.make_device()
        device._client.get.side_effect = SymphonyApiError("offline")
        self.assertFalse(await device.toggle_menu())
        device._client.request.assert_not_awaited()

    async def test_key_requires_used_true(self):
        device = self.make_device()
        device._client.request.return_value = {"used": False}
        self.assertFalse(await device.send_menu_key("down"))
        device._client.request.assert_awaited_once_with(
            "POST", "/api/menu/key", {"key": "down"}
        )

    async def test_key_rejects_unknown_key_without_request(self):
        device = self.make_device()
        self.assertFalse(await device.send_menu_key("menu"))
        device._client.request.assert_not_awaited()

    async def test_ambiguous_503_is_not_retried(self):
        device = self.make_device()
        device._client.request.side_effect = SymphonyApiError(
            "service unavailable", status_code=503
        )
        self.assertFalse(await device.send_menu_key("up"))
        device._client.request.assert_awaited_once()

    async def test_menu_lock_serializes_two_toggles(self):
        device = self.make_device()
        state = {"open": False}
        calls = []

        async def get_state(path):
            await asyncio.sleep(0.01)
            return dict(state)

        async def request(method, path, data):
            calls.append(path)
            state["open"] = path.endswith("/open")
            return {}

        device._client.get.side_effect = get_state
        device._client.request.side_effect = request
        results = await asyncio.gather(
            device.toggle_menu(),
            device.toggle_menu(),
        )
        self.assertEqual(results, [True, True])
        self.assertEqual(calls, ["/api/menu/open", "/api/menu/close"])


class RemoteEntityTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.device = Mock()
        self.device.open_menu = AsyncMock(return_value=True)
        self.device.close_menu = AsyncMock(return_value=True)
        self.device.toggle_menu = AsyncMock(return_value=True)
        self.device.open_dashboard = AsyncMock(return_value=True)
        self.device.close_dashboard = AsyncMock(return_value=True)
        self.device.toggle_dashboard = AsyncMock(return_value=True)
        self.device.send_menu_key = AsyncMock(return_value=True)
        config = SymphonyVPConfig("test_vp", "Test VP", "vp.local")
        self.remote = SymphonyVPRemote(config, self.device)

    def test_command_inventory_and_default_mapping(self):
        self.assertEqual(
            SIMPLE_COMMANDS,
            [
                "MENU_OPEN", "MENU_CLOSE", "UP", "DOWN", "LEFT", "RIGHT",
                "OK", "BACK", "MENU", "DASHBOARD_OPEN", "DASHBOARD_CLOSE", "DASHBOARD_TOGGLE",
            ],
        )
        mapped = {entry["button"]: entry["short_press"]["cmd_id"] for entry in BUTTON_MAPPING}
        self.assertEqual(
            mapped,
            {
                "DPAD_UP": "UP",
                "DPAD_DOWN": "DOWN",
                "DPAD_LEFT": "LEFT",
                "DPAD_RIGHT": "RIGHT",
                "DPAD_MIDDLE": "OK",
                "BACK": "BACK",
                "MENU": "MENU",
            },
        )
        self.assertEqual(len(UI_PAGES), 2)
        self.assertEqual(
            [page["page_id"] for page in UI_PAGES],
            ["navigation", "menu_controls"],
        )

    def test_two_page_ui_layout_and_command_bindings(self):
        self.assertEqual(
            [(page["page_id"], page["grid"]) for page in UI_PAGES],
            [
                ("navigation", {"width": 4, "height": 6}),
                ("menu_controls", {"width": 4, "height": 6}),
            ],
        )
        pages = {page["page_id"]: page for page in UI_PAGES}
        self.assertEqual(pages["navigation"]["name"], "OSD")
        self.assertEqual(pages["menu_controls"]["name"], "Menu Controls")

        def normalized(page_id):
            return {
                item["command"]["cmd_id"]: (
                    item["type"],
                    item.get("icon", item.get("text")),
                    item["location"]["x"],
                    item["location"]["y"],
                    item["size"]["width"],
                    item["size"]["height"],
                )
                for item in pages[page_id]["items"]
            }

        self.assertEqual(
            normalized("navigation"),
            {
                "BACK": ("icon", "uc:back", 0, 0, 2, 1),
                "MENU": ("icon", "uc:menu", 2, 0, 2, 1),
                "UP": ("icon", "uc:up-arrow-bold", 1, 2, 2, 1),
                "LEFT": ("icon", "uc:left-arrow", 0, 3, 1, 2),
                "OK": ("icon", "uc:check", 1, 3, 2, 2),
                "RIGHT": ("icon", "uc:right-arrow", 3, 3, 1, 2),
                "DOWN": ("icon", "uc:down-arrow-bold", 1, 5, 2, 1),
            },
        )
        self.assertEqual(
            normalized("menu_controls"),
            {
                "DASHBOARD_TOGGLE": ("text", "DASHBOARD", 0, 0, 4, 2),
                "MENU_OPEN": ("text", "OPEN", 0, 3, 2, 2),
                "MENU_CLOSE": ("text", "CLOSE", 2, 3, 2, 2),
            },
        )
        self.assertEqual(
            {item["command"]["cmd_id"] for page in UI_PAGES for item in page["items"]},
            set(SIMPLE_COMMANDS) - {"DASHBOARD_OPEN", "DASHBOARD_CLOSE"},
        )

    def test_factory_registers_only_the_remote_entity(self):
        config = SymphonyVPConfig("test_vp", "Test VP", "vp.local")
        entities = create_remote(config, self.device)
        self.assertEqual(len(entities), 1)
        self.assertIsInstance(entities[0], SymphonyVPRemote)

    def test_remote_starts_with_unknown_state(self):
        self.assertEqual(
            self.remote.attributes[Attributes.STATE],
            States.UNKNOWN,
        )

    async def test_remote_subscribes_to_device_updates(self):
        self.device.events.on.assert_called_once()

    async def test_sync_state_tracks_device_connection(self):
        self.remote.update = Mock()
        self.device.is_connected = True

        await self.remote.sync_state()

        self.remote.update.assert_called_once_with(
            {Attributes.STATE: States.UNKNOWN}
        )

        self.remote.update.reset_mock()
        self.device.is_connected = False

        await self.remote.sync_state()

        self.remote.update.assert_called_once_with(
            {Attributes.STATE: States.UNAVAILABLE}
        )

    async def test_command_handler_accepts_ucapi_websocket_argument(self):
        websocket = object()

        result = await self.remote._handle_command(
            self.remote, "UP", None, websocket
        )

        self.assertEqual(result, StatusCodes.OK)
        self.device.send_menu_key.assert_awaited_once_with("up")

    async def test_menu_command_emits_receipt_and_result_logs(self):
        with self.assertLogs("intg_symphonyvp.remote", level="INFO") as captured:
            result = await self.remote._handle_command(None, "MENU", None)
        self.assertEqual(result, StatusCodes.OK)
        self.assertTrue(any("OSD Remote command: MENU" in line for line in captured.output))
        self.assertTrue(any("OSD command MENU started" in line for line in captured.output))
        self.assertTrue(any("OSD command MENU succeeded" in line for line in captured.output))

    async def test_direct_simple_commands_dispatch(self):
        cases = [
            ("MENU_OPEN", "open_menu", ()),
            ("MENU_CLOSE", "close_menu", ()),
            ("MENU", "toggle_menu", ()),
            ("DASHBOARD_OPEN", "open_dashboard", ()),
            ("DASHBOARD_CLOSE", "close_dashboard", ()),
            ("DASHBOARD_TOGGLE", "toggle_dashboard", ()),
            ("UP", "send_menu_key", ("up",)),
            ("DOWN", "send_menu_key", ("down",)),
            ("LEFT", "send_menu_key", ("left",)),
            ("RIGHT", "send_menu_key", ("right",)),
            ("OK", "send_menu_key", ("ok",)),
            ("BACK", "send_menu_key", ("back",)),
        ]
        for command, method, args in cases:
            with self.subTest(command=command):
                result = await self.remote._handle_command(None, command, None)
                self.assertEqual(result, StatusCodes.OK)
                getattr(self.device, method).assert_awaited_with(*args)

    async def test_dashboard_commands_dispatch_as_simple_and_activity_commands(self):
        for command, method in (
            ("DASHBOARD_OPEN", self.device.open_dashboard),
            ("DASHBOARD_CLOSE", self.device.close_dashboard),
            ("DASHBOARD_TOGGLE", self.device.toggle_dashboard),
        ):
            with self.subTest(command=command):
                direct = await self.remote._handle_command(None, command, None)
                self.assertEqual(direct, StatusCodes.OK)
                method.assert_awaited()

                method.reset_mock()
                activity = await self.remote._handle_command(
                    None, Commands.SEND_CMD, {"command": command}
                )
                self.assertEqual(activity, StatusCodes.OK)
                method.assert_awaited_once()

    async def test_send_cmd_wrapper_dispatches_simple_command(self):
        result = await self.remote._handle_command(
            None, Commands.SEND_CMD, {"command": "RIGHT"}
        )
        self.assertEqual(result, StatusCodes.OK)
        self.device.send_menu_key.assert_awaited_once_with("right")

    async def test_activity_sequence_dispatches_in_order(self):
        order = []

        async def key(value):
            order.append(value)
            return True

        self.device.send_menu_key.side_effect = key
        result = await self.remote._handle_command(
            None,
            Commands.SEND_CMD_SEQUENCE,
            {"sequence": ["MENU_OPEN", "DOWN", "OK"], "delay": 0},
        )
        self.assertEqual(result, StatusCodes.OK)
        self.device.open_menu.assert_awaited_once()
        self.assertEqual(order, ["down", "ok"])

    async def test_invalid_activity_command_is_rejected(self):
        result = await self.remote._handle_command(
            None, Commands.SEND_CMD, {"command": "UNSUPPORTED"}
        )
        self.assertEqual(result, StatusCodes.BAD_REQUEST)
        self.device.send_menu_key.assert_not_awaited()

    async def test_sequence_stops_after_failed_command(self):
        self.device.send_menu_key.side_effect = [False, True]
        result = await self.remote._handle_command(
            None,
            Commands.SEND_CMD_SEQUENCE,
            {"sequence": ["DOWN", "OK"], "delay": 0},
        )
        self.assertEqual(result, StatusCodes.SERVER_ERROR)
        self.device.send_menu_key.assert_awaited_once_with("down")


if __name__ == "__main__":
    unittest.main()
