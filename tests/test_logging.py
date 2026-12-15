"""Tests for targeted framework telemetry log filtering."""
import logging
import unittest
from unittest.mock import patch

from intg_symphonyvp import _TelemetryNoiseFilter, _configure_logging


class LoggingConfigurationTests(unittest.TestCase):
    def test_only_repetitive_telemetry_debug_records_are_filtered(self):
        noise_filter = _TelemetryNoiseFilter()
        records = [
            logging.LogRecord(
                "ucapi.entities", logging.DEBUG, "", 0,
                "entity 'sensor.example' attributes updated", (), None,
            ),
            logging.LogRecord(
                "ucapi.api", logging.DEBUG, "", 0,
                '[("10.0.0.20", 49720)] <-: {"kind": "event", "msg": "entity_change", "msg_data": {}, "cat": "ENTITY"}',
                (), None,
            ),
            logging.LogRecord(
                "ucapi.api", logging.DEBUG, "", 0,
                "Remote command received: send_cmd", (), None,
            ),
            logging.LogRecord(
                "ucapi.entities", logging.DEBUG, "", 0,
                "Created number entity: number.example", (), None,
            ),
            logging.LogRecord(
                "ucapi.entities", logging.INFO, "", 0,
                "entity 'sensor.example' attributes updated", (), None,
            ),
        ]
        self.assertEqual(
            [noise_filter.filter(record) for record in records],
            [False, False, True, True, True],
        )

    @patch("intg_symphonyvp.logging.basicConfig")
    def test_configure_logging_does_not_raise_framework_logger_levels(self, basic_config):
        entities_logger = logging.getLogger("ucapi.entities")
        api_logger = logging.getLogger("ucapi.api")
        old_levels = (entities_logger.level, api_logger.level)
        try:
            entities_logger.setLevel(logging.DEBUG)
            api_logger.setLevel(logging.DEBUG)
            _configure_logging("DEBUG")
            self.assertEqual(entities_logger.level, logging.DEBUG)
            self.assertEqual(api_logger.level, logging.DEBUG)
            basic_config.assert_called_once()
        finally:
            entities_logger.setLevel(old_levels[0])
            api_logger.setLevel(old_levels[1])


if __name__ == "__main__":
    unittest.main()
