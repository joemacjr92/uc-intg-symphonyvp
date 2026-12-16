"""Native Symphony VP OSD Remote entity."""
import asyncio
import logging
from typing import Any

from ucapi import StatusCodes
from ucapi.remote import Attributes, Commands, Features, States
from ucapi.ui import Buttons
from ucapi_framework import RemoteEntity

from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.device import SymphonyVPDevice

_LOG = logging.getLogger(__name__)

SIMPLE_COMMANDS = [
    "MENU_OPEN",
    "MENU_CLOSE",
    "UP",
    "DOWN",
    "LEFT",
    "RIGHT",
    "OK",
    "BACK",
    "MENU",
    "DASHBOARD_OPEN",
    "DASHBOARD_CLOSE",
    "DASHBOARD_TOGGLE",
]

KEY_COMMANDS = {
    "UP": "up",
    "DOWN": "down",
    "LEFT": "left",
    "RIGHT": "right",
    "OK": "ok",
    "BACK": "back",
}

BUTTON_MAPPING = [
    {"button": Buttons.DPAD_UP, "short_press": {"cmd_id": "UP"}},
    {"button": Buttons.DPAD_DOWN, "short_press": {"cmd_id": "DOWN"}},
    {"button": Buttons.DPAD_LEFT, "short_press": {"cmd_id": "LEFT"}},
    {"button": Buttons.DPAD_RIGHT, "short_press": {"cmd_id": "RIGHT"}},
    {"button": Buttons.DPAD_MIDDLE, "short_press": {"cmd_id": "OK"}},
    {"button": Buttons.BACK, "short_press": {"cmd_id": "BACK"}},
    {"button": Buttons.MENU, "short_press": {"cmd_id": "MENU"}},
]

UI_PAGES = [
    {
        "page_id": "navigation",
        "name": "OSD",
        "grid": {"width": 4, "height": 6},
        "items": [
            {"type": "icon", "icon": "uc:back", "command": {"cmd_id": "BACK"},
             "location": {"x": 0, "y": 0}, "size": {"width": 2, "height": 1}},
            {"type": "icon", "icon": "uc:menu", "command": {"cmd_id": "MENU"},
             "location": {"x": 2, "y": 0}, "size": {"width": 2, "height": 1}},
            {"type": "icon", "icon": "uc:up-arrow-bold", "command": {"cmd_id": "UP"},
             "location": {"x": 1, "y": 2}, "size": {"width": 2, "height": 1}},
            {"type": "icon", "icon": "uc:left-arrow", "command": {"cmd_id": "LEFT"},
             "location": {"x": 0, "y": 3}, "size": {"width": 1, "height": 2}},
            {"type": "icon", "icon": "uc:check", "command": {"cmd_id": "OK"},
             "location": {"x": 1, "y": 3}, "size": {"width": 2, "height": 2}},
            {"type": "icon", "icon": "uc:right-arrow", "command": {"cmd_id": "RIGHT"},
             "location": {"x": 3, "y": 3}, "size": {"width": 1, "height": 2}},
            {"type": "icon", "icon": "uc:down-arrow-bold", "command": {"cmd_id": "DOWN"},
             "location": {"x": 1, "y": 5}, "size": {"width": 2, "height": 1}},
        ],
    },
    {
        "page_id": "menu_controls",
        "name": "Menu Controls",
        "grid": {"width": 4, "height": 6},
        "items": [
            {"type": "text", "text": "DASHBOARD", "command": {"cmd_id": "DASHBOARD_TOGGLE"},
             "location": {"x": 0, "y": 0}, "size": {"width": 4, "height": 2}},
            {"type": "text", "text": "OPEN", "command": {"cmd_id": "MENU_OPEN"},
             "location": {"x": 0, "y": 3}, "size": {"width": 2, "height": 2}},
            {"type": "text", "text": "CLOSE", "command": {"cmd_id": "MENU_CLOSE"},
             "location": {"x": 2, "y": 3}, "size": {"width": 2, "height": 2}},
        ],
    },
]


class SymphonyVPRemote(RemoteEntity):
    """Control Symphony VP's native OSD menu from the Remote or an Activity."""

    def __init__(self, config: SymphonyVPConfig, device: SymphonyVPDevice) -> None:
        self._device = device
        self._sequence_lock = asyncio.Lock()
        super().__init__(
            f"remote.{config.identifier}",
            f"{config.name} OSD Remote",
            [Features.SEND_CMD],
            {Attributes.STATE: States.UNKNOWN},
            simple_commands=SIMPLE_COMMANDS,
            button_mapping=BUTTON_MAPPING,
            ui_pages=UI_PAGES,
            cmd_handler=self._handle_command,
        )
        # Keep Remote state synchronized with the device lifecycle and reconnects.
        self.subscribe_to_device(device)
        _LOG.info(
            "[%s] OSD Remote registered; physical MENU button is mapped to MENU toggle",
            self.id,
        )

    async def sync_state(self) -> None:
        """Publish a valid Remote state based on Symphony VP connectivity."""
        state = States.UNKNOWN if self._device.is_connected else States.UNAVAILABLE
        self.update({Attributes.STATE: state})

    async def _execute_simple_command(self, command: str) -> StatusCodes:
        """Dispatch one validated simple command through the shared device."""
        _LOG.info("[%s] OSD command %s started", self.id, command)
        if command == "MENU_OPEN":
            success = await self._device.open_menu()
        elif command == "MENU_CLOSE":
            success = await self._device.close_menu()
        elif command == "MENU":
            success = await self._device.toggle_menu()
        elif command == "DASHBOARD_OPEN":
            success = await self._device.open_dashboard()
        elif command == "DASHBOARD_CLOSE":
            success = await self._device.close_dashboard()
        elif command == "DASHBOARD_TOGGLE":
            success = await self._device.toggle_dashboard()
        elif command in KEY_COMMANDS:
            success = await self._device.send_menu_key(KEY_COMMANDS[command])
        else:
            return StatusCodes.BAD_REQUEST
        _LOG.info(
            "[%s] OSD command %s %s",
            self.id,
            command,
            "succeeded" if success else "failed",
        )
        return StatusCodes.OK if success else StatusCodes.SERVER_ERROR

    async def _handle_command(
        self, _entity: Any, cmd_id: str, params: dict[str, Any] | None,
        _websocket: Any | None = None,
    ) -> StatusCodes:
        """Handle direct simple commands and Activity send_cmd/sequence requests."""
        _LOG.info("[%s] OSD Remote command: %s %s", self.id, cmd_id, params or "")
        if cmd_id in SIMPLE_COMMANDS:
            return await self._execute_simple_command(cmd_id)

        if cmd_id == Commands.SEND_CMD:
            command = params.get("command") if isinstance(params, dict) else None
            if not isinstance(command, str) or command not in SIMPLE_COMMANDS:
                return StatusCodes.BAD_REQUEST
            return await self._execute_simple_command(command)

        if cmd_id == Commands.SEND_CMD_SEQUENCE:
            if not isinstance(params, dict):
                return StatusCodes.BAD_REQUEST
            sequence = params.get("sequence")
            if isinstance(sequence, str):
                sequence = sequence.split(",")
            if (
                not isinstance(sequence, list)
                or not sequence
                or len(sequence) > 50
                or any(not isinstance(command, str) or command not in SIMPLE_COMMANDS
                       for command in sequence)
            ):
                return StatusCodes.BAD_REQUEST
            delay = params.get("delay", 0)
            if (
                isinstance(delay, bool)
                or not isinstance(delay, int)
                or not 0 <= delay <= 10000
            ):
                return StatusCodes.BAD_REQUEST
            async with self._sequence_lock:
                for index, command in enumerate(sequence):
                    result = await self._execute_simple_command(command)
                    if result != StatusCodes.OK:
                        return result
                    if delay and index < len(sequence) - 1:
                        await asyncio.sleep(delay / 1000)
            return StatusCodes.OK

        return StatusCodes.NOT_IMPLEMENTED


def create_remote(config: SymphonyVPConfig, device: SymphonyVPDevice) -> list[Any]:
    """Create the single native OSD Remote entity."""
    return [SymphonyVPRemote(config, device)]
