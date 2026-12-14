"""Tests for dashboard cleanup during configured-device removal."""
import asyncio
import unittest
from unittest.mock import AsyncMock, Mock, patch

from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.device import SymphonyVPDevice
from intg_symphonyvp.driver import SymphonyVPDriver


class DriverRemovalTests(unittest.IsolatedAsyncioTestCase):
    async def test_removing_one_configured_device_unregisters_its_dashboard(self):
        driver = SymphonyVPDriver()
        removed = Mock()
        removed.identifier = "living_room"
        removed.disconnect = AsyncMock()
        removed.events.remove_all_listeners = Mock()
        driver._device_instances["living_room"] = removed
        config = SymphonyVPConfig("living_room", "Living Room", "192.0.2.10")

        with patch("intg_symphonyvp.driver.web_control_server") as server:
            driver.on_device_removed(config)
            await asyncio.sleep(0)

        server.unregister_device.assert_called_once_with(removed)
        self.assertNotIn("living_room", driver._device_instances)
        removed.disconnect.assert_awaited_once()

    async def test_clearing_configuration_unregisters_every_dashboard(self):
        driver = SymphonyVPDriver()
        first = Mock(identifier="living_room")
        second = Mock(identifier="theater")
        for device in (first, second):
            device.disconnect = AsyncMock()
            device.events.remove_all_listeners = Mock()
        driver._device_instances.update({"living_room": first, "theater": second})

        with patch("intg_symphonyvp.driver.web_control_server") as server:
            driver.on_device_removed(None)
            await asyncio.sleep(0)

        self.assertCountEqual(
            [call.args[0] for call in server.unregister_device.call_args_list],
            [first, second],
        )
        self.assertEqual(driver._device_instances, {})
        first.disconnect.assert_awaited_once()
        second.disconnect.assert_awaited_once()

    async def test_ordinary_disconnect_does_not_unregister_dashboard(self):
        config = SymphonyVPConfig("living_room", "Living Room", "192.0.2.10")
        with patch("intg_symphonyvp.device.web_control_server") as server:
            device = SymphonyVPDevice(config)
            await device.disconnect()

        server.register_device.assert_called_once_with(device)
        server.unregister_device.assert_not_called()
