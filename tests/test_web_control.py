"""Tests for the embedded dashboard HTTP server and URL resolution."""
import asyncio
import os
import unittest
from unittest.mock import Mock, patch

from aiohttp.test_utils import TestClient, TestServer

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

    def test_listener_port_is_used_for_advertised_url(self):
        self.server.configure_port(8123)
        with patch.dict(os.environ, {"UC_CONFIG_HOME": "/tmp/custom"}):
            os.environ.pop("UC_SYMPHONY_WEBVIEW_PORT", None)
            self.assertEqual(self.server.port, 8123)
            self.assertEqual(
                webview_base_url("192.0.2.20", port=self.server.port),
                "http://127.0.0.1:8123",
            )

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
