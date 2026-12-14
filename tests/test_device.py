"""Tests for losing and regaining the Symphony VP live feed."""
import asyncio
import unittest

from aiohttp import web

from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.device import SymphonyVPDevice


async def wait_for(condition, timeout=5):
    async with asyncio.timeout(timeout):
        while not condition():
            await asyncio.sleep(0.05)


class DeviceTests(unittest.IsolatedAsyncioTestCase):
    async def start_server(self, port=0):
        def reply(data):
            async def handler(_request):
                return web.json_response(data)
            return handler

        async def live(request):
            response = web.StreamResponse()
            await response.prepare(request)
            while not self.stop.is_set():
                await response.write(b'data: {"engine": {"frame_avg_nits": 12}}\n\n')
                await asyncio.sleep(0.1)
            return response

        self.stop = asyncio.Event()
        app = web.Application()
        app.router.add_get("/api/status", reply({"api_version": 1}))
        app.router.add_get("/api/schema", reply({"profile": [], "processor": []}))
        app.router.add_get("/api/settings", reply({"profiles": []}))
        app.router.add_get("/api/live", live)
        self.runner = web.AppRunner(app)
        await self.runner.setup()
        await web.TCPSite(self.runner, "127.0.0.1", port).start()
        return self.runner.addresses[0][1]

    async def stop_server(self):
        self.stop.set()
        await self.runner.cleanup()

    async def test_goes_offline_and_recovers(self):
        port = await self.start_server()
        device = SymphonyVPDevice(SymphonyVPConfig("t", "Test", "127.0.0.1", port))
        updates = []
        device.push_update = lambda: updates.append(device.is_connected)
        self.assertTrue(await device.connect())
        try:
            await wait_for(lambda: device.status and "engine" in device.status)
            self.assertTrue(device.is_connected)

            await self.stop_server()
            await wait_for(lambda: not device.is_connected)
            self.assertIsNone(device.status)
            self.assertFalse(updates[-1])

            await self.start_server(port)
            await wait_for(lambda: device.is_connected)
            await wait_for(lambda: updates[-1])
        finally:
            await device.disconnect()
            await self.stop_server()


if __name__ == "__main__":
    unittest.main()
