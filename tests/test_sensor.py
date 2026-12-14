"""Tests for status-backed Symphony sensors."""
import unittest
from unittest.mock import patch

from ucapi.sensor import Attributes, States
from ucapi_framework import SensorEntity

from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.sensor import SymphonyVPSensor, create_sensors


class FakeDevice:
    is_connected = True
    status = {
        "input": {
            "present": True, "width": 3840, "height": 2160, "rate": 23.976,
            "colour_format": "YUV422", "depth": 12, "max_cll": 1000,
            "max_fall": 400, "mastering_peak": 1000, "mastering_black": 0.005,
        },
        "lookahead": {"ms": 67},
        "engine": {
            "frame_avg_nits": 12, "source_peak_nits": 1500,
            "lost": 2, "scene_cuts": 3,
        },
        "aspect": {"state": "detected", "ratio": 2.39},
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
        self.assertEqual(len(sensors), 31)
        self.assertEqual(len({sensor.id for sensor in sensors}), len(sensors))
        ids = {sensor.id for sensor in sensors}
        self.assertIn("sensor.test.input_dolby_vision", ids)
        self.assertIn("sensor.test.picture_delay", ids)
        self.assertIn("sensor.test.engine_frame_avg", ids)
        self.assertIn("sensor.test.input_colour_format", ids)
        self.assertIn("sensor.test.engine_source_peak", ids)
        self.assertIn("sensor.test.lookahead_delay", ids)
        self.assertIn("sensor.test.aspect_ratio", ids)

    async def test_value_unknown_and_unavailable(self):
        sensor = SymphonyVPSensor(
            "sensor.test.delay", "Picture Delay", self.device, "audio.picture_ms", "ms"
        )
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

    async def test_priority_one_telemetry_values(self):
        cases = [
            ("input_colour_format", "input.colour_format", "YUV422"),
            ("input_bit_depth", "input.depth", 12),
            ("input_max_cll", "input.max_cll", 1000),
            ("input_max_fall", "input.max_fall", 400),
            ("input_mastering_peak", "input.mastering_peak", 1000),
            ("input_mastering_black", "input.mastering_black", 0.005),
            ("engine_source_peak", "engine.source_peak_nits", 1500),
            ("lookahead_delay", "lookahead.ms", 67),
            ("engine_missed_measurements", "engine.lost", 2),
            ("engine_scene_cuts", "engine.scene_cuts", 3),
            ("aspect_ratio", "aspect.ratio", 2.39),
        ]
        for entity_key, path, expected in cases:
            with self.subTest(entity=entity_key):
                sensor = SymphonyVPSensor(
                    f"sensor.test.{entity_key}", entity_key, self.device, path
                )
                updates = []
                sensor.update = updates.append
                await sensor.sync_state()
                self.assertEqual(updates[-1][Attributes.STATE], States.ON)
                self.assertEqual(updates[-1][Attributes.VALUE], expected)

    async def test_optional_metadata_remains_unknown_when_not_reported(self):
        sensor = SymphonyVPSensor(
            "sensor.test.input_max_cll", "Input MaxCLL", self.device, "input.max_cll"
        )
        self.device.status = {"input": {"present": True}}
        updates = []
        sensor.update = updates.append
        await sensor.sync_state()
        self.assertEqual(updates[-1][Attributes.STATE], States.UNKNOWN)


if __name__ == "__main__":
    unittest.main()
