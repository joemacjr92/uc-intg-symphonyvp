"""Tests for concise framework logging configuration."""
import logging
import unittest
from unittest.mock import patch

from intg_symphonyvp import _configure_logging


class LoggingConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.entities_logger = logging.getLogger("ucapi.entities")
        self.api_logger = logging.getLogger("ucapi.api")
        self.previous_levels = (
            self.entities_logger.level,
            self.api_logger.level,
        )

    def tearDown(self):
        self.entities_logger.setLevel(self.previous_levels[0])
        self.api_logger.setLevel(self.previous_levels[1])

    @patch("intg_symphonyvp.logging.basicConfig")
    def test_framework_telemetry_debug_is_suppressed(self, basic_config):
        _configure_logging("DEBUG")
        basic_config.assert_called_once()
        self.assertEqual(self.entities_logger.level, logging.INFO)
        self.assertEqual(self.api_logger.level, logging.INFO)


if __name__ == "__main__":
    unittest.main()
