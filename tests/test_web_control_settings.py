"""Tests for integration-level Web Control port settings."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from intg_symphonyvp.web_control.settings import (
    DEFAULT_WEB_CONTROL_PORT,
    WebControlSettings,
    validate_web_control_port,
)


class WebControlSettingsTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.settings = WebControlSettings(self.temp_dir.name)

    def test_missing_settings_use_default_port(self):
        self.assertEqual(self.settings.load_port(), DEFAULT_WEB_CONTROL_PORT)

    def test_saved_port_persists_and_reloads(self):
        self.assertEqual(self.settings.save_port("8123"), 8123)
        self.assertEqual(self.settings.load_port(), 8123)
        self.assertEqual(
            json.loads(Path(self.settings.path).read_text(encoding="utf-8")),
            {"port": 8123},
        )

    def test_environment_override_has_precedence(self):
        self.settings.save_port(8123)
        with patch.dict(os.environ, {"UC_SYMPHONY_WEBVIEW_PORT": "9001"}):
            self.assertEqual(self.settings.effective_port(), 9001)

    def test_saved_port_is_used_without_environment_override(self):
        self.settings.save_port(8123)
        with patch.dict(os.environ):
            os.environ.pop("UC_SYMPHONY_WEBVIEW_PORT", None)
            self.assertEqual(self.settings.effective_port(), 8123)

    def test_invalid_persisted_setting_falls_back_to_default(self):
        Path(self.settings.path).write_text('{"port": 70000}', encoding="utf-8")
        self.assertEqual(self.settings.load_port(), DEFAULT_WEB_CONTROL_PORT)

    def test_invalid_environment_override_is_rejected(self):
        with patch.dict(os.environ, {"UC_SYMPHONY_WEBVIEW_PORT": "not-a-port"}):
            with self.assertRaises(ValueError):
                self.settings.effective_port()

    def test_port_validation_rejects_out_of_range_and_fractional_values(self):
        for value in (0, 65536, 80.5, True, "80.5"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    validate_web_control_port(value)

    def test_port_validation_accepts_boundaries(self):
        self.assertEqual(validate_web_control_port("1"), 1)
        self.assertEqual(validate_web_control_port(65535), 65535)
