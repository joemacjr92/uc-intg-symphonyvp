"""Tests for the embedded dashboard HTTP server and URL resolution."""
import asyncio
import os
import unittest
from unittest.mock import Mock

from aiohttp.test_utils import TestClient, TestServer

from intg_symphonyvp.web_control import WebControlServer, webview_base_url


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
