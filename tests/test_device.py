"""Tests for losing and regaining the Symphony VP live feed."""
import asyncio
import json
import time
import unittest
from unittest.mock import PropertyMock, patch

import intg_symphonyvp.device as device_module

from aiohttp import web
from ucapi.number import Attributes as NumberAttributes, States as NumberStates

from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.device import SymphonyVPDevice
from intg_symphonyvp.driver import SymphonyVPDriver


async def wait_for(condition, timeout=5):
    async with asyncio.timeout(timeout):
        while not condition():
            await asyncio.sleep(0.05)


class DeviceTests(unittest.IsolatedAsyncioTestCase):
    async def start_server(self, port=0, schema=None, status_delay=0, settings=None):
        def reply(data):
            async def handler(_request):
                return web.json_response(data)
            return handler

        async def live(_request):
            self.live_streams_started += 1
            self.active_live_streams += 1
            response = web.StreamResponse()
            try:
                await response.prepare(_request)
                while not self.stop.is_set():
                    payload = {"engine": {"frame_avg_nits": 12}, **self.compare_status()}
                    await response.write(
                        f"data: {json.dumps(payload)}\n\n".encode()
                    )
                    await asyncio.sleep(0.1)
                return response
            finally:
                self.active_live_streams -= 1

        self.stop = asyncio.Event()
        self.server_settings = settings or {"profiles": []}
        self.settings_fail = False
        self.settings_delay = 0.0
        self.settings_requests_active = 0
        self.settings_requests_total = 0
        self.settings_requests_max = 0
        self.compare_until = 0.0
        self.compare_setting = "on"
        self.compare_requests = []
        self.dashboard_requests = []
        self.dashboard_open_status = 200
        self.dashboard_close_status = 200
        if not hasattr(self, "live_streams_started"):
            self.live_streams_started = 0
            self.active_live_streams = 0
        app = web.Application()

        def compare_status():
            remaining = max(0.0, self.compare_until - time.monotonic())
            processing = (
                "bypass" if remaining > 0 or self.compare_setting == "bypass" else "on"
            )
            return {
                "processing": processing,
                "setting": self.compare_setting,
                "compare_s": remaining,
            }

        self.compare_status = compare_status

        async def status(_request):
            if status_delay:
                await asyncio.sleep(status_delay)
            return web.json_response({"api_version": 1, **compare_status()})

        async def compare(_request):
            payload = await _request.json()
            seconds = payload.get("seconds")
            if (isinstance(seconds, bool) or not isinstance(seconds, (int, float))
                    or not 0 <= seconds <= 120):
                return web.json_response({"error": "invalid seconds"}, status=400)
            self.compare_requests.append(seconds)
            self.compare_until = time.monotonic() + seconds if seconds else 0.0
            return web.json_response(compare_status())

        async def dashboard_open(request):
            payload = await request.json()
            self.dashboard_requests.append((request.method, request.path, payload))
            return web.json_response(
                {"success": True}, status=self.dashboard_open_status
            )

        async def dashboard_close(request):
            body = await request.text()
            self.dashboard_requests.append((request.method, request.path, body))
            return web.json_response(
                {"success": True}, status=self.dashboard_close_status
            )

        app.router.add_get("/api/status", status)
        app.router.add_post("/api/compare", compare)
        app.router.add_post("/api/menu/open", dashboard_open)
        app.router.add_post("/api/menu/close", dashboard_close)
        app.router.add_get("/api/schema", reply(schema or {"profile": [], "processor": []}))
        async def current_settings(_request):
            self.settings_requests_total += 1
            self.settings_requests_active += 1
            self.settings_requests_max = max(
                self.settings_requests_max, self.settings_requests_active
            )
            try:
                if self.settings_delay:
                    await asyncio.sleep(self.settings_delay)
                if self.settings_fail:
                    return web.Response(status=503)
                return web.json_response(self.server_settings)
            finally:
                self.settings_requests_active -= 1

        app.router.add_get("/api/settings", current_settings)
        app.router.add_get("/api/live", live)
        self.runner = web.AppRunner(app)
        await self.runner.setup()
        await web.TCPSite(self.runner, "127.0.0.1", port).start()
        return self.runner.addresses[0][1]

    async def stop_server(self):
        self.stop.set()
        await self.runner.cleanup()

    async def test_dashboard_actions_use_exact_documented_http_requests(self):
        port = await self.start_server()
        device = SymphonyVPDevice(
            SymphonyVPConfig("dashboard", "Dashboard VP", "127.0.0.1", port)
        )
        try:
            with patch.object(
                SymphonyVPDevice, "is_connected",
                new_callable=PropertyMock, return_value=True,
            ):
                self.assertTrue(await device.open_dashboard())
                self.assertTrue(await device.close_dashboard())

            self.assertEqual(
                self.dashboard_requests,
                [
                    ("POST", "/api/menu/open", {"page": "dashboard"}),
                    ("POST", "/api/menu/close", ""),
                ],
            )
        finally:
            await device._client.close()
            await self.stop_server()

    async def test_dashboard_api_failures_are_reported_without_retry(self):
        port = await self.start_server()
        self.dashboard_open_status = 503
        self.dashboard_close_status = 409
        device = SymphonyVPDevice(
            SymphonyVPConfig("dashboard-errors", "Dashboard Errors", "127.0.0.1", port)
        )
        try:
            with patch.object(
                SymphonyVPDevice, "is_connected",
                new_callable=PropertyMock, return_value=True,
            ):
                self.assertFalse(await device.open_dashboard())
                self.assertFalse(await device.close_dashboard())

            self.assertEqual(
                self.dashboard_requests,
                [
                    ("POST", "/api/menu/open", {"page": "dashboard"}),
                    ("POST", "/api/menu/close", ""),
                ],
            )
        finally:
            await device._client.close()
            await self.stop_server()

    async def test_goes_offline_and_recovers(self):
        port = await self.start_server()
        device = SymphonyVPDevice(SymphonyVPConfig("t", "Test", "127.0.0.1", port))
        updates = []
        device.push_update = lambda: updates.append(device.is_connected)
        self.assertTrue(await device.connect())
        poll_task = device._poll_task
        try:
            await wait_for(lambda: device.status and "engine" in device.status)
            self.assertTrue(device.is_connected)
            settings_task = device._settings_refresh_task
            self.assertIsNotNone(settings_task)

            await self.stop_server()
            await wait_for(lambda: not device.is_connected)
            self.assertIsNone(device._settings_refresh_task)
            self.assertTrue(settings_task.done())
            self.assertIsNone(device.status)
            self.assertFalse(updates[-1])

            await self.start_server(port)
            await wait_for(lambda: device.is_connected)
            await wait_for(lambda: device._settings_refresh_task is not None)
            await wait_for(lambda: updates[-1])
            # is_connected/settings-worker startup happens during discovery,
            # before poll_device has necessarily opened the replacement SSE request.
            # Synchronize on the server-side request rather than treating those
            # earlier lifecycle signals as proof that the stream has started.
            await wait_for(lambda: self.live_streams_started == 2)
            self.assertIs(device._poll_task, poll_task)
            self.assertEqual(self.live_streams_started, 2)
            self.assertEqual(self.active_live_streams, 1)
        finally:
            await device.disconnect()
            await self.stop_server()

    async def test_initial_offline_startup_recovers_using_cached_schema(self):
        schema = {
            "profile": [
                {"key": "brightness", "type": "number", "min": -2, "max": 2, "step": 0.25}
            ],
            "processor": [],
        }
        settings = {
            "active_profile": "p1",
            "profiles": [{"id": "p1", "name": "Cinema", "brightness": 0.5}],
        }
        port = await self.start_server(settings=settings)
        await self.stop_server()

        config = SymphonyVPConfig(
            "offline", "Offline VP", "127.0.0.1", port, schema_cache=schema
        )
        driver = SymphonyVPDriver()
        # Exercise the pinned framework's require_connection_before_registry path.
        self.assertTrue(await driver.async_add_configured_device(config))
        device = driver._device_instances[config.identifier]
        entity_ids = driver.api.available_entities.get_ids()
        self.assertIn("number.offline.tune_brightness", entity_ids)
        brightness_entity = driver.api.available_entities.get("number.offline.tune_brightness")
        self.assertIsNotNone(brightness_entity)
        await brightness_entity.sync_state()
        self.assertEqual(brightness_entity.attributes[NumberAttributes.STATE], NumberStates.UNAVAILABLE)
        self.assertEqual(device.schema, schema)

        try:
            self.assertFalse(device.is_connected)
            self.assertEqual(device.schema, schema)

            # Bring the processor back without another connect/subscribe call.
            await self.start_server(port, schema=schema, settings=settings)
            await wait_for(lambda: device.is_connected)
            await brightness_entity.sync_state()
            self.assertEqual(brightness_entity.attributes[NumberAttributes.STATE], NumberStates.ON)
            self.assertEqual(device.schema, schema)
            self.assertEqual(config.schema_cache, schema)
            self.assertIn("number.offline.tune_brightness", driver.api.available_entities.get_ids())
        finally:
            await device.disconnect()
            driver._device_instances.clear()
            await self.stop_server()


    async def test_repeated_offline_attempts_recover_with_one_live_stream(self):
        schema = {
            "profile": [
                {"key": "brightness", "type": "number", "min": -2, "max": 2, "step": 0.25}
            ],
            "processor": [],
        }
        port = await self.start_server()
        await self.stop_server()

        config = SymphonyVPConfig(
            "retry", "Retry VP", "127.0.0.1", port, schema_cache=schema
        )
        device = SymphonyVPDevice(config)
        attempts = []
        original_get = device._client.get

        async def counted_get(path):
            if path == "/api/status":
                attempts.append(path)
            return await original_get(path)

        device._client.get = counted_get
        self.assertTrue(await device.connect())
        try:
            self.assertFalse(device.is_connected)
            await wait_for(lambda: len(attempts) >= 3, timeout=8)
            self.assertFalse(device.is_connected)

            # Recovery must use the existing polling worker, without another connect().
            await self.start_server(port, schema=schema)
            await wait_for(lambda: device.is_connected, timeout=8)
            # PollingDevice marks itself connected when its worker starts; wait
            # separately for our long-lived SSE request to reach the test server.
            await wait_for(lambda: self.live_streams_started == 1, timeout=3)
            self.assertGreaterEqual(len(attempts), 4)
            self.assertEqual(self.live_streams_started, 1)
            self.assertEqual(self.active_live_streams, 1)

            await asyncio.sleep(1.2)
            self.assertEqual(self.live_streams_started, 1)
            self.assertEqual(self.active_live_streams, 1)
            self.assertEqual(device.schema, schema)
            self.assertEqual(config.schema_cache, schema)
        finally:
            await device.disconnect()
            await self.stop_server()

    async def test_sse_failure_after_http_discovery_keeps_exponential_backoff(self):
        device = SymphonyVPDevice(
            SymphonyVPConfig("backoff", "Backoff VP", "127.0.0.1", 80)
        )
        device._live = True
        device._status = {"api_version": 1}
        device._retry_delay = 4.0
        device.push_update = lambda: None

        async def failed_live_status():
            raise RuntimeError("simulated immediate SSE disconnect")
            yield {}

        device._client.live_status = failed_live_status
        try:
            await device.poll_device()
            self.assertFalse(device._live)
            self.assertEqual(device._retry_delay, 8.0)
            self.assertGreater(device._next_retry_at, time.monotonic())
        finally:
            await device.disconnect()

    async def test_concurrent_connect_calls_start_only_one_live_stream(self):
        port = await self.start_server(status_delay=0.25)
        device = SymphonyVPDevice(SymphonyVPConfig("parallel", "Parallel VP", "127.0.0.1", port))
        original_establish = device.establish_connection
        establish_calls = 0

        async def counted_establish():
            nonlocal establish_calls
            establish_calls += 1
            await original_establish()

        device.establish_connection = counted_establish
        try:
            results = await asyncio.gather(device.connect(), device.connect())
            self.assertEqual(results, [True, True])
            self.assertEqual(establish_calls, 1)
            await wait_for(lambda: self.active_live_streams == 1)
            await asyncio.sleep(0.2)
            self.assertEqual(self.live_streams_started, 1)
            self.assertEqual(self.active_live_streams, 1)
        finally:
            await device.disconnect()
            await self.stop_server()

    async def test_connection_lock_releases_after_failure(self):
        port = await self.start_server()
        device = SymphonyVPDevice(SymphonyVPConfig("retry-connect", "Retry VP", "127.0.0.1", port))
        original_establish = device.establish_connection

        async def fail_establish():
            raise RuntimeError("simulated connection setup failure")

        device.establish_connection = fail_establish
        try:
            self.assertFalse(await device.connect())
            self.assertFalse(device._connect_lock.locked())
            device.establish_connection = original_establish
            self.assertTrue(await device.connect())
            await wait_for(lambda: self.active_live_streams == 1)
            self.assertEqual(self.live_streams_started, 1)
        finally:
            await device.disconnect()
            await self.stop_server()

    async def test_connection_lock_releases_after_cancellation(self):
        port = await self.start_server()
        device = SymphonyVPDevice(SymphonyVPConfig("cancel-connect", "Cancel VP", "127.0.0.1", port))
        original_establish = device.establish_connection
        entered = asyncio.Event()
        never = asyncio.Event()

        async def blocked_establish():
            entered.set()
            await never.wait()

        device.establish_connection = blocked_establish
        try:
            pending = asyncio.create_task(device.connect())
            await entered.wait()
            pending.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await pending
            self.assertFalse(device._connect_lock.locked())

            device.establish_connection = original_establish
            self.assertTrue(await device.connect())
            await wait_for(lambda: self.active_live_streams == 1)
            self.assertEqual(self.live_streams_started, 1)
        finally:
            await device.disconnect()
            await self.stop_server()


    async def test_disconnect_waits_for_slow_initial_connection_and_prevents_late_live_state(self):
        device = SymphonyVPDevice(SymphonyVPConfig(
            "disconnect-race", "Disconnect Race", "127.0.0.1", 80
        ))
        discovery_entered = asyncio.Event()
        release_discovery = asyncio.Event()
        created_workers = []

        async def delayed_establish():
            discovery_entered.set()
            await release_discovery.wait()
            device._status = {"api_version": 1, "compare_s": 0}
            device._last_status_at = time.monotonic()
            device._live = True
            device._start_settings_refresh()
            created_workers.append(device._settings_refresh_task)

        async def idle_poll():
            await asyncio.Event().wait()

        device.establish_connection = delayed_establish
        device.poll_device = idle_poll
        connect_task = asyncio.create_task(device.connect())
        await discovery_entered.wait()

        disconnect_requested = asyncio.Event()
        original_disconnect = device.disconnect

        async def observed_disconnect():
            disconnect_requested.set()
            await original_disconnect()

        device.disconnect = observed_disconnect
        disconnect_task = asyncio.create_task(device.disconnect())
        await disconnect_requested.wait()
        # Let disconnect enter the lock acquisition while connect still owns it.
        await asyncio.sleep(0)
        self.assertFalse(disconnect_task.done())
        self.assertTrue(device._connect_lock.locked())

        release_discovery.set()
        self.assertTrue(await connect_task)
        await disconnect_task

        self.assertFalse(device.is_connected)
        self.assertFalse(device._live)
        self.assertIsNone(device.status)
        self.assertIsNone(device._settings_refresh_task)
        self.assertIsNone(device._poll_task)
        self.assertEqual(len(created_workers), 1)
        self.assertTrue(created_workers[0].done())
        self.assertFalse(device._connect_lock.locked())

        # A delayed continuation must not restore the just-disconnected device.
        await asyncio.sleep(0.1)
        self.assertFalse(device.is_connected)
        self.assertFalse(device._live)
        self.assertIsNone(device.status)

    async def test_reconnect_after_completed_disconnect(self):
        port = await self.start_server()
        device = SymphonyVPDevice(SymphonyVPConfig(
            "reconnect", "Reconnect VP", "127.0.0.1", port
        ))
        try:
            self.assertTrue(await device.connect())
            await wait_for(lambda: self.active_live_streams == 1)
            first_settings_task = device._settings_refresh_task
            self.assertIsNotNone(first_settings_task)

            await device.disconnect()
            self.assertFalse(device.is_connected)
            self.assertFalse(device._live)
            self.assertIsNone(device._poll_task)
            self.assertIsNone(device._settings_refresh_task)
            self.assertTrue(first_settings_task.done())
            await wait_for(lambda: self.active_live_streams == 0)

            self.assertTrue(await device.connect())
            await wait_for(lambda: self.active_live_streams == 1)
            self.assertTrue(device.is_connected)
            self.assertEqual(self.live_streams_started, 2)
            self.assertFalse(device._connect_lock.locked())
        finally:
            await device.disconnect()
            await self.stop_server()

    async def test_compare_toggle_starts_and_stops_from_live_state(self):
        port = await self.start_server()
        device = SymphonyVPDevice(SymphonyVPConfig(
            "compare-toggle", "Compare Toggle", "127.0.0.1", port
        ))
        try:
            self.assertTrue(await device.connect())
            await wait_for(lambda: device.compare_active is False)
            self.assertTrue(await device.toggle_compare())
            self.assertTrue(device.compare_active)
            self.assertEqual(self.compare_requests, [30])

            self.assertTrue(await device.toggle_compare())
            self.assertFalse(device.compare_active)
            self.assertEqual(self.compare_requests, [30, 0])
        finally:
            await device.disconnect()
            await self.stop_server()

    async def test_compare_toggle_uses_timer_not_saved_processing_bypass(self):
        port = await self.start_server()
        self.compare_setting = "bypass"
        device = SymphonyVPDevice(SymphonyVPConfig(
            "compare-saved-bypass", "Compare Saved Bypass", "127.0.0.1", port
        ))
        try:
            self.assertTrue(await device.connect())
            await wait_for(lambda: device.compare_active is False)
            self.assertEqual(device.status["processing"], "bypass")
            self.assertEqual(device.status["setting"], "bypass")

            self.assertTrue(await device.toggle_compare())
            self.assertTrue(device.compare_active)
            self.assertEqual(self.compare_requests, [30])

            self.assertTrue(await device.toggle_compare())
            self.assertFalse(device.compare_active)
            self.assertEqual(self.compare_requests, [30, 0])
            self.assertEqual(device.status["processing"], "bypass")
        finally:
            await device.disconnect()
            await self.stop_server()

    async def test_compare_auto_expiry_is_seen_through_existing_sse_stream(self):
        port = await self.start_server()
        device = SymphonyVPDevice(SymphonyVPConfig(
            "compare-expiry", "Compare Expiry", "127.0.0.1", port
        ))
        try:
            self.assertTrue(await device.connect())
            await wait_for(lambda: device.compare_active is False)
            self.assertTrue(await device.toggle_compare())
            self.assertTrue(device.compare_active)

            # Simulate the processor's countdown reaching expiry without
            # another API command; the existing SSE stream reports it.
            self.compare_until = time.monotonic() + 0.25
            await wait_for(lambda: device.compare_active is False)
            self.assertEqual(self.compare_requests, [30])
        finally:
            await device.disconnect()
            await self.stop_server()

    async def test_compare_toggle_refuses_missing_or_stale_state(self):
        device = SymphonyVPDevice(SymphonyVPConfig(
            "compare-unknown", "Compare Unknown", "127.0.0.1", 80
        ))
        calls = []

        async def request(*args, **kwargs):
            calls.append((args, kwargs))
            return {"processing": "bypass", "setting": "on", "compare_s": 30}

        device._client.request = request
        try:
            with patch.object(
                SymphonyVPDevice, "is_connected", new_callable=PropertyMock,
                return_value=True,
            ):
                device._status = {"compare_s": 0}
                # A nonzero timestamp is still unsafe once it is older than
                # the two-second freshness window.
                device._last_status_at = time.monotonic() - 2.1
                self.assertIsNone(device.compare_active)
                self.assertFalse(await device.toggle_compare())
            self.assertEqual(calls, [])
        finally:
            await device.disconnect()

    async def test_identical_live_snapshots_refresh_compare_freshness(self):
        port = await self.start_server()
        device = SymphonyVPDevice(SymphonyVPConfig(
            "compare-freshness", "Compare Freshness", "127.0.0.1", port
        ))
        try:
            self.assertTrue(await device.connect())
            await wait_for(lambda: device.compare_active is False)
            # Wait for the first SSE payload; the initial /api/status response
            # intentionally has a different shape from the live stream.
            await wait_for(lambda: device.status and "engine" in device.status)

            # The test server emits the same status payload every 100 ms.
            # Identical snapshots must still refresh the telemetry timestamp.
            initial_status = device.status.copy()
            initial_timestamp = device._last_status_at
            await wait_for(
                lambda: device._last_status_at > initial_timestamp + 0.15
            )
            self.assertEqual(device.status, initial_status)
            self.assertGreater(device._last_status_at, initial_timestamp)
            self.assertIs(device.compare_active, False)
        finally:
            await device.disconnect()
            await self.stop_server()

    async def test_compare_api_failure_preserves_last_known_state(self):
        port = await self.start_server()
        device = SymphonyVPDevice(SymphonyVPConfig(
            "compare-failure", "Compare Failure", "127.0.0.1", port
        ))
        try:
            self.assertTrue(await device.connect())
            await wait_for(lambda: device.compare_active is False)

            async def fail(*_args, **_kwargs):
                raise RuntimeError("simulated Compare API failure")

            device._client.request = fail
            self.assertFalse(await device.toggle_compare())
            self.assertFalse(device.compare_active)
        finally:
            await device.disconnect()
            await self.stop_server()

    async def test_external_settings_refresh_recovers_and_cleans_up(self):
        initial = {
            "active_profile": "p1",
            "profiles": [{"id": "p1", "name": "Cinema", "brightness": 0.5}],
        }
        port = await self.start_server(settings=initial)
        device_module._SETTINGS_REFRESH_INTERVAL = 0.05
        device = SymphonyVPDevice(SymphonyVPConfig("settings", "Settings VP", "127.0.0.1", port))
        updates = []
        device.push_update = lambda: updates.append(device.settings.copy())
        try:
            self.assertTrue(await device.connect())
            await wait_for(lambda: self.active_live_streams == 1)
            await wait_for(lambda: device._settings_refresh_task is not None)

            external = {
                "active_profile": "p2",
                "profiles": [
                    {"id": "p1", "name": "Cinema", "brightness": 0.5},
                    {"id": "p2", "name": "Bright", "brightness": 1.0},
                ],
            }
            self.server_settings = external
            await wait_for(lambda: device.settings == external)
            self.assertEqual(device.active_profile["name"], "Bright")
            self.assertTrue(updates)

            last_good = device.settings.copy()
            self.settings_fail = True
            failed_refresh_baseline = self.settings_requests_total
            await wait_for(lambda: self.settings_requests_total > failed_refresh_baseline)
            self.assertEqual(device.settings, last_good)

            self.settings_fail = False
            recovered = {
                "active_profile": "p1",
                "profiles": [{"id": "p1", "name": "Cinema", "brightness": 0.75}],
            }
            self.server_settings = recovered
            await wait_for(lambda: device.settings == recovered)
            self.settings_delay = 0.08
            await asyncio.sleep(0.22)
            self.assertEqual(self.settings_requests_max, 1)
        finally:
            task = device._settings_refresh_task
            await device.disconnect()
            self.assertIsNone(device._settings_refresh_task)
            self.assertTrue(task is None or task.done())
            await self.stop_server()
            device_module._SETTINGS_REFRESH_INTERVAL = 5.0

    async def test_slow_initial_discovery_registers_entities(self):
        schema = {
            "profile": [
                {"key": "brightness", "type": "number", "min": -2, "max": 2, "step": 0.25}
            ],
            "processor": [],
        }
        port = await self.start_server(schema=schema, status_delay=1.2)
        config = SymphonyVPConfig(
            "slow", "Slow VP", "127.0.0.1", port, schema_cache=schema
        )
        driver = SymphonyVPDriver()
        try:
            self.assertTrue(await driver.async_add_configured_device(config))
            device = driver._device_instances[config.identifier]
            self.assertTrue(device.is_connected)
            self.assertIn(
                "number.slow.tune_brightness",
                driver.api.available_entities.get_ids(),
            )
        finally:
            device = driver._device_instances.get(config.identifier)
            if device is not None:
                await device.disconnect()
            driver._device_instances.clear()
            await self.stop_server()


    async def test_routine_telemetry_is_coalesced_and_latest_value_is_published(self):
        original_interval = device_module._NATIVE_UPDATE_INTERVAL
        original_dashboard_publish = device_module.web_control_server.publish
        device_module._NATIVE_UPDATE_INTERVAL = 0.15
        dashboard_updates = []
        native_updates = []
        device_module.web_control_server.publish = lambda current: dashboard_updates.append(current.status)
        device = SymphonyVPDevice(SymphonyVPConfig("coalesce", "Coalesce VP", "127.0.0.1", 80))

        def capture_native_update():
            device._last_native_update_at = device_module.time.monotonic()
            native_updates.append(device.status)

        device._publish_native_update = capture_native_update
        try:
            device._status = {
                "input": {"present": True, "resolution": {"width": 3840, "height": 2160}},
                "engine": {"frame_avg_nits": 10},
            }
            device._last_native_update_at = device_module.time.monotonic()
            previous = device.status
            device._status = {
                "input": previous["input"],
                "engine": {"frame_avg_nits": 11},
            }
            device._publish_telemetry_update(previous)
            previous = device.status
            device._status = {
                "input": previous["input"],
                "engine": {"frame_avg_nits": 12},
            }
            device._publish_telemetry_update(previous)

            self.assertEqual(native_updates, [])
            self.assertEqual(len(dashboard_updates), 2)
            await asyncio.sleep(0.2)
            self.assertEqual(len(native_updates), 1)
            self.assertEqual(native_updates[0]["engine"]["frame_avg_nits"], 12)
        finally:
            device._cancel_pending_native_update()
            device_module._NATIVE_UPDATE_INTERVAL = original_interval
            device_module.web_control_server.publish = original_dashboard_publish
            await device.disconnect()

    async def test_input_signal_transitions_publish_immediately_each_time(self):
        original_interval = device_module._NATIVE_UPDATE_INTERVAL
        original_dashboard_publish = device_module.web_control_server.publish
        device_module._NATIVE_UPDATE_INTERVAL = 1.0
        device_module.web_control_server.publish = lambda _current: None
        device = SymphonyVPDevice(SymphonyVPConfig("signal-events", "Signal Events", "127.0.0.1", 80))
        native_updates = []

        def capture_native_update():
            device._last_native_update_at = device_module.time.monotonic()
            native_updates.append(device.status)

        device._publish_native_update = capture_native_update
        try:
            device._last_native_update_at = device_module.time.monotonic()
            device._status = {"input": {"resolution": "2160p"}}
            previous = device.status
            device._status = {"input": {"resolution": "1080p"}}
            device._publish_telemetry_update(previous)
            previous = device.status
            device._status = {"input": {"resolution": "720p"}}
            device._publish_telemetry_update(previous)

            self.assertEqual(len(native_updates), 2)
            self.assertEqual(
                [update["input"]["resolution"] for update in native_updates],
                ["1080p", "720p"],
            )
        finally:
            device._cancel_pending_native_update()
            device_module._NATIVE_UPDATE_INTERVAL = original_interval
            device_module.web_control_server.publish = original_dashboard_publish
            await device.disconnect()

if __name__ == "__main__":
    unittest.main()
