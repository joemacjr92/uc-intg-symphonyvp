"""Tests for status-backed Symphony sensors."""
import unittest
from unittest.mock import patch
from ucapi.sensor import Attributes, States
from ucapi_framework import SensorEntity
from intg_symphonyvp.sensor import SymphonyVPSensor, create_sensors
from intg_symphonyvp.config import SymphonyVPConfig


class FakeDevice:
    is_connected = True
    status = {
        "input": {"present": True, "width": 3840, "height": 2160, "rate": 23.976},
        "audio": {"picture_ms": 67},
        "processing": "on",
    }


class SensorTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        patcher = patch.object(SensorEntity, "subscribe_to_device", lambda *_: None)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.device = FakeDevice()

    def test_sensor_inventory(self):
        config = SymphonyVPConfig("test", "Test VP", "vp.local")
        sensors = create_sensors(config, self.device)
        self.assertEqual(len(sensors), 20)
        self.assertEqual(len({sensor.id for sensor in sensors}), len(sensors))
        ids = {sensor.id for sensor in sensors}
        self.assertIn("sensor.test.input_dolby_vision", ids)
        self.assertIn("sensor.test.picture_delay", ids)
        self.assertNotIn("sensor.test.engine_lost_frames", ids)
        self.assertIn("sensor.test.engine_frame_avg", ids)

    async def test_value_unknown_and_unavailable(self):
        sensor = SymphonyVPSensor("sensor.test.delay", "Picture Delay", self.device, "audio.picture_ms", "ms")
        updates = []
        sensor.update = updates.append
        await sensor.sync_state()
        self.assertEqual(updates[-1][Attributes.STATE], States.ON)
        self.assertEqual(updates[-1][Attributes.VALUE], 67)
        self.device.status = {"audio": {}}
        await sensor.sync_state()
        self.assertEqual(updates[-1][Attributes.STATE], States.UNKNOWN)
        self.device.is_connected = False
        await sensor.sync_state()
        self.assertEqual(updates[-1][Attributes.STATE], States.UNAVAILABLE)
