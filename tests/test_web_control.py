"""Tests for the embedded dashboard HTTP server and URL resolution."""
import asyncio
import os
import unittest
from unittest.mock import AsyncMock, Mock, patch

from aiohttp.test_utils import TestClient, TestServer

import intg_symphonyvp

from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.web_control import STATIC_DIR, WebControlServer, webview_base_url
from intg_symphonyvp.webview import create_webview


class WebControlTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.server = WebControlServer()
        self.device = Mock()
        self.device.identifier = "living_room"
        self.device.status = {"engine": {"frame_peak_nits": 123}}
        self.device.is_connected = True
        self.server.register_device(self.device)
        self.client = TestClient(TestServer(self.server._application()))
        await self.client.start_server()

    async def asyncTearDown(self):
        await self.client.close()

    async def test_dashboard_and_assets_are_served_per_device(self):
        response = await self.client.get("/living_room/")
        self.assertEqual(response.status, 200)
        self.assertIn("SymphonyVP", await response.text())
        self.assertEqual((await self.client.get("/living_room/app.js")).status, 200)
        self.assertEqual((await self.client.get("/missing/")).status, 404)

    def test_dashboard_clears_cached_curve_and_svg_when_processing_stops(self):
        script = (STATIC_DIR / "app.js").read_text(encoding="utf-8")

        self.assertIn("function clearCurve(", script)
        self.assertIn("lastCurve=null;", script)
        self.assertIn("$('toneCurve').setAttribute('d','');", script)
        self.assertIn("$('curveFill').setAttribute('d','');", script)
        self.assertIn("$('curveEnd').style.display='none';", script)
        self.assertIn("if(engine===false||!hasInput)clearCurve();", script)
        # An explicit no-input signal must override any stale frame metrics.
        self.assertIn("input!==false&&telemetryPresent", script)

    async def test_sse_stream_starts_with_current_device_status(self):
        response = await self.client.get("/living_room/api/live")
        lines = [
            await asyncio.wait_for(response.content.readline(), 1)
            for _ in range(5)
        ]
        self.assertIn(b"event: bridge", lines[0])
        self.assertTrue(any(b"frame_peak_nits" in line for line in lines))
        response.close()


    async def test_two_devices_have_independent_routes_and_initial_sse_status(self):
        theater = Mock()
        theater.identifier = "theater"
        theater.status = {"engine": {"frame_peak_nits": 456}}
        theater.is_connected = False
        self.server.register_device(theater)

        self.assertEqual((await self.client.get("/living_room/")).status, 200)
        self.assertEqual((await self.client.get("/theater/")).status, 200)
        self.assertEqual((await self.client.get("/theater/styles.css")).status, 200)
        self.assertEqual((await self.client.get("/theater/app.js")).status, 200)

        living_response, theater_response = await asyncio.gather(
            self.client.get("/living_room/api/live"),
            self.client.get("/theater/api/live"),
        )
        try:
            living_lines = [
                await asyncio.wait_for(living_response.content.readline(), 1)
                for _ in range(4)
            ]
            theater_lines = [
                await asyncio.wait_for(theater_response.content.readline(), 1)
                for _ in range(4)
            ]
            self.assertIn(b'"state": "connected"', b"".join(living_lines))
            self.assertIn(b'"frame_peak_nits":123', b"".join(living_lines))
            self.assertIn(b'"state": "disconnected"', b"".join(theater_lines))
            self.assertIn(b'"frame_peak_nits":456', b"".join(theater_lines))
        finally:
            living_response.close()
            theater_response.close()

    async def test_telemetry_updates_are_isolated_between_two_device_subscribers(self):
        theater = Mock()
        theater.identifier = "theater"
        theater.status = {"engine": {"frame_peak_nits": 456}}
        theater.is_connected = True
        self.server.register_device(theater)

        living_response, theater_response = await asyncio.gather(
            self.client.get("/living_room/api/live"),
            self.client.get("/theater/api/live"),
        )
        try:
            for response in (living_response, theater_response):
                for _ in range(2):
                    await asyncio.wait_for(response.content.readuntil(b"\n\n"), 1)

            self.device.status = {"engine": {"frame_peak_nits": 234}}
            self.server.publish(self.device)
            living_update = b"".join([
                await asyncio.wait_for(living_response.content.readuntil(b"\n\n"), 1)
                for _ in range(2)
            ])
            self.assertIn(b'"frame_peak_nits":234', living_update)
            with self.assertRaises(asyncio.TimeoutError):
                await asyncio.wait_for(
                    theater_response.content.readuntil(b"\n\n"), 0.05
                )

            theater.status = {"engine": {"frame_peak_nits": 789}}
            self.server.publish(theater)
            with self.assertRaises(asyncio.TimeoutError):
                await asyncio.wait_for(
                    living_response.content.readuntil(b"\n\n"), 0.05
                )
            theater_update = b"".join([
                await asyncio.wait_for(theater_response.content.readuntil(b"\n\n"), 1)
                for _ in range(2)
            ])
            self.assertIn(b'"frame_peak_nits":789', theater_update)
        finally:
            living_response.close()
            theater_response.close()

    async def test_removing_one_device_preserves_other_device_routes_and_sse(self):
        theater = Mock()
        theater.identifier = "theater"
        theater.status = {"engine": {"frame_peak_nits": 456}}
        theater.is_connected = True
        self.server.register_device(theater)

        living_response, theater_response = await asyncio.gather(
            self.client.get("/living_room/api/live"),
            self.client.get("/theater/api/live"),
        )
        try:
            for response in (living_response, theater_response):
                for _ in range(4):
                    await asyncio.wait_for(response.content.readline(), 1)

            self.server.unregister_device(self.device)
            self.assertEqual((await asyncio.wait_for(living_response.content.read(), 1)).strip(), b"")
            self.assertNotIn("living_room", self.server._devices)
            self.assertNotIn("living_room", self.server._queues)
            self.assertEqual((await self.client.get("/living_room/")).status, 404)

            self.assertIs(self.server._devices["theater"], theater)
            self.assertEqual((await self.client.get("/theater/")).status, 200)
            theater.status = {"engine": {"frame_peak_nits": 987}}
            self.server.publish(theater)
            theater_update = b"".join([
                await asyncio.wait_for(theater_response.content.readuntil(b"\n\n"), 1)
                for _ in range(2)
            ])
            self.assertIn(b'"frame_peak_nits":987', theater_update)
            self.assertIn("theater", self.server._queues)
        finally:
            living_response.close()
            theater_response.close()

    async def test_disconnect_and_reconnect_reuse_existing_dashboard_subscriber(self):
        response = await self.client.get("/living_room/api/live")
        try:
            for _ in range(2):
                await asyncio.wait_for(response.content.readuntil(b"\n\n"), 1)
            self.assertEqual(len(self.server._queues["living_room"]), 1)

            self.device.is_connected = False
            self.device.status = None
            self.server.publish(self.device)
            offline_update = await asyncio.wait_for(
                response.content.readuntil(b"\n\n"), 1
            )
            self.assertIn(b'"state": "disconnected"', offline_update)

            self.device.is_connected = True
            self.device.status = {"engine": {"frame_peak_nits": 321}}
            self.server.publish(self.device)
            online_update = b"".join([
                await asyncio.wait_for(response.content.readuntil(b"\n\n"), 1)
                for _ in range(2)
            ])
            self.assertIn(b'"state": "connected"', online_update)
            self.assertIn(b'"frame_peak_nits":321', online_update)
            self.assertEqual(len(self.server._queues["living_room"]), 1)
        finally:
            response.close()

    async def test_unregister_during_sse_prepare_does_not_leak_subscriber(self):
        prepare_entered = asyncio.Event()
        allow_prepare = asyncio.Event()
        original_prepare = __import__("aiohttp").web.StreamResponse.prepare

        async def delayed_prepare(stream_response, request):
            prepare_entered.set()
            await allow_prepare.wait()
            return await original_prepare(stream_response, request)

        with patch("aiohttp.web.StreamResponse.prepare", new=delayed_prepare):
            request_task = asyncio.create_task(self.client.get("/living_room/api/live"))
            await asyncio.wait_for(prepare_entered.wait(), 1)
            self.server.unregister_device(self.device)
            allow_prepare.set()
            response = await asyncio.wait_for(request_task, 1)
            response.close()

        self.assertNotIn("living_room", self.server._queues)
        self.assertNotIn("living_room", self.server._devices)

    async def test_sse_emits_heartbeat_without_status_changes(self):
        response = await self.client.get("/living_room/api/live")
        # Consume the initial bridge and status events.
        for _ in range(5):
            await asyncio.wait_for(response.content.readline(), 1)
        heartbeat_seen = False
        for _ in range(4):
            line = await asyncio.wait_for(response.content.readline(), 2.5)
            if line.strip() == b"event: heartbeat":
                heartbeat_seen = True
                break
        self.assertTrue(heartbeat_seen)
        response.close()


    async def test_unregister_device_closes_subscribers_and_removes_route(self):
        response = await self.client.get("/living_room/api/live")
        for _ in range(5):
            await asyncio.wait_for(response.content.readline(), 1)

        self.server.unregister_device(self.device)
        self.assertEqual(await asyncio.wait_for(response.content.read(), 1), b"")
        self.assertNotIn("living_room", self.server._devices)
        self.assertNotIn("living_room", self.server._queues)
        self.assertEqual((await self.client.get("/living_room/")).status, 404)

    async def test_unregister_device_delivers_close_sentinel_even_when_queue_is_full(self):
        queue = asyncio.Queue(maxsize=2)
        queue.put_nowait({"stale": 1})
        queue.put_nowait({"stale": 2})
        self.server._queues["living_room"] = {queue}

        self.server.unregister_device(self.device)

        self.assertIsNone(queue.get_nowait())
        self.assertNotIn("living_room", self.server._queues)

    def test_invalid_optional_webview_url_suppresses_only_webview_entity(self):
        config = SymphonyVPConfig("living_room", "Living Room", "192.0.2.20")
        with patch.dict(os.environ, {"UC_SYMPHONY_WEBVIEW_URL": "ftp://example.test/dashboard"}):
            with patch("intg_symphonyvp.webview.web_control_server", Mock(is_running=True)):
                with self.assertLogs("intg_symphonyvp.webview", level="WARNING") as captured:
                    entities = create_webview(config, Mock())

        self.assertEqual(entities, [])
        self.assertIn("optional URL configuration is invalid", captured.output[0])
        self.assertIn("living_room", captured.output[0])

    def test_valid_optional_webview_url_still_creates_entity(self):
        config = SymphonyVPConfig("living_room", "Living Room", "192.0.2.20")
        with patch.dict(os.environ, {"UC_SYMPHONY_WEBVIEW_URL": "https://example.test:8443/dashboard"}):
            with patch("intg_symphonyvp.webview.web_control_server", Mock(is_running=True)):
                entities = create_webview(config, Mock())

        self.assertEqual(len(entities), 1)

    def test_remote_runtime_prefers_configured_integration_interface(self):
        with patch.dict(os.environ, {
            "UC_CONFIG_HOME": "/config",
            "UC_INTEGRATION_INTERFACE": "192.0.2.44",
        }, clear=True):
            self.assertEqual(
                webview_base_url("192.0.2.20", port=9990),
                "http://192.0.2.44:9990",
            )

    def test_remote_runtime_derives_route_address_without_integration_interface(self):
        route = __import__("unittest.mock", fromlist=["MagicMock"]).MagicMock()
        route.__enter__.return_value = route
        route.getsockname.return_value = ("192.0.2.55", 0)

        with patch.dict(os.environ, {"UC_CONFIG_HOME": "/config"}, clear=True):
            with patch("intg_symphonyvp.web_control.socket.socket", return_value=route) as socket_factory:
                self.assertEqual(
                    webview_base_url("192.0.2.20", port=9990),
                    "http://192.0.2.55:9990",
                )

        socket_factory.assert_called_once()
        route.connect.assert_called_once_with(("192.0.2.20", 80))

    def test_listener_port_is_used_for_advertised_url(self):
        self.server.configure_port(8123)
        with patch.dict(os.environ, {"UC_CONFIG_HOME": "/tmp/custom"}):
            os.environ.pop("UC_SYMPHONY_WEBVIEW_PORT", None)
            self.assertEqual(self.server.port, 8123)
            self.assertEqual(
                webview_base_url("192.0.2.20", port=self.server.port),
                "http://127.0.0.1:8123",
            )

    def test_webview_base_url_uses_server_port_when_port_is_omitted(self):
        self.server.configure_port(8123)
        with patch("intg_symphonyvp.web_control.web_control_server", self.server):
            with patch.dict(os.environ, {"UC_CONFIG_HOME": "/tmp/custom"}):
                os.environ.pop("UC_SYMPHONY_WEBVIEW_URL", None)
                os.environ.pop("UC_SYMPHONY_WEBVIEW_PORT", None)
                self.assertEqual(webview_base_url("192.0.2.20"), "http://127.0.0.1:8123")

    async def test_start_uses_configured_port_for_listener(self):
        runner = Mock()
        runner.setup = AsyncMock()
        runner.cleanup = AsyncMock()
        site = Mock()
        site.start = AsyncMock()
        self.server.configure_port(8123)

        with patch("intg_symphonyvp.web_control.web.AppRunner", return_value=runner):
            with patch("intg_symphonyvp.web_control.web.TCPSite", return_value=site) as site_factory:
                with patch.dict(os.environ, {"UC_SYMPHONY_WEBVIEW_BIND": "127.0.0.1"}):
                    await self.server.start()

        site_factory.assert_called_once_with(runner, "127.0.0.1", 8123)
        self.assertTrue(self.server.is_running)
        await self.server.stop()

    async def test_start_cleans_up_when_runner_setup_fails(self):
        runner = Mock()
        runner.setup = AsyncMock(side_effect=OSError("runner setup failed"))
        runner.cleanup = AsyncMock()

        with patch("intg_symphonyvp.web_control.web.AppRunner", return_value=runner):
            with self.assertRaisesRegex(OSError, "runner setup failed"):
                await self.server.start()

        runner.cleanup.assert_awaited_once()
        self.assertFalse(self.server.is_running)
        self.assertIsNone(self.server._runner)
        self.assertIsNone(self.server._site)

    async def test_start_cleans_up_bind_failure_and_can_retry(self):
        runner = Mock()
        runner.setup = AsyncMock()
        runner.cleanup = AsyncMock()
        failed_site = Mock()
        failed_site.start = AsyncMock(side_effect=OSError("address already in use"))
        recovered_site = Mock()
        recovered_site.start = AsyncMock()
        self.server.configure_port(8124)

        with patch("intg_symphonyvp.web_control.web.AppRunner", return_value=runner):
            with patch(
                "intg_symphonyvp.web_control.web.TCPSite",
                side_effect=[failed_site, recovered_site],
            ):
                with self.assertRaisesRegex(OSError, "address already in use"):
                    await self.server.start()

                self.assertFalse(self.server.is_running)
                self.assertIsNone(self.server._runner)
                self.assertIsNone(self.server._site)
                runner.cleanup.assert_awaited_once()

                await self.server.start()

        self.assertTrue(self.server.is_running)
        self.assertIs(self.server._runner, runner)
        self.assertIs(self.server._site, recovered_site)
        await self.server.stop()

    async def test_native_integration_initializes_when_dashboard_start_fails(self):
        driver = Mock()
        driver.api.config_dir_path = ""
        driver.api.init = AsyncMock()
        driver.api.set_device_state = AsyncMock()
        driver.register_all_device_instances = AsyncMock()
        config_manager = Mock()
        config_manager.all.return_value = []

        dashboard = Mock()
        dashboard.configure_port = Mock()
        dashboard.start = AsyncMock(side_effect=OSError("address already in use"))
        dashboard.stop = AsyncMock()
        settings = Mock()
        settings.effective_port.return_value = 9990

        with patch("intg_symphonyvp.SymphonyVPDriver", return_value=driver):
            with patch("intg_symphonyvp.get_config_path", return_value="/tmp"):
                with patch("intg_symphonyvp.WebControlSettings", return_value=settings):
                    with patch("intg_symphonyvp.BaseConfigManager", return_value=config_manager):
                        with patch(
                            "intg_symphonyvp.SymphonyVPSetupFlow.create_handler",
                            return_value=Mock(),
                        ):
                            with patch("intg_symphonyvp.web_control_server", dashboard):
                                with patch("intg_symphonyvp.asyncio.Future", lambda: asyncio.sleep(0)):
                                    with self.assertLogs("intg_symphonyvp", level="ERROR"):
                                        await intg_symphonyvp.main()

        driver.api.init.assert_awaited_once()
        driver.register_all_device_instances.assert_awaited_once_with(connect=False)
        driver.api.set_device_state.assert_awaited_once()
        dashboard.stop.assert_awaited_once()

    def test_webview_is_not_advertised_when_dashboard_is_unavailable(self):
        config = SymphonyVPConfig("living_room", "Living Room", "192.0.2.20")
        with patch("intg_symphonyvp.webview.web_control_server", Mock(is_running=False)):
            self.assertEqual(create_webview(config, Mock()), [])

    def test_server_rejects_invalid_configured_port(self):
        with self.assertRaises(ValueError):
            self.server.configure_port(65536)

    def test_explicit_url_override(self):
        old = os.environ.get("UC_SYMPHONY_WEBVIEW_URL")
        os.environ["UC_SYMPHONY_WEBVIEW_URL"] = "https://example.test:8443/dash"
        try:
            self.assertEqual(webview_base_url("192.0.2.20"), "https://example.test:8443/dash")
        finally:
            if old is None:
                os.environ.pop("UC_SYMPHONY_WEBVIEW_URL", None)
            else:
                os.environ["UC_SYMPHONY_WEBVIEW_URL"] = old
