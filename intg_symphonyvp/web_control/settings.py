"""Integration-level settings for the optional Web Control server."""

import json
import logging
import os
from pathlib import Path
from typing import Any

_LOG = logging.getLogger(__name__)
DEFAULT_WEB_CONTROL_PORT = 9990
_SETTINGS_FILENAME = "web_control.json"


def validate_web_control_port(value: Any) -> int:
    """Return a valid TCP port or raise ValueError."""
    if isinstance(value, bool):
        raise ValueError("Dashboard HTTP port must be a whole number between 1 and 65535")
    try:
        port = int(value)
    except (TypeError, ValueError, OverflowError) as err:
        raise ValueError("Dashboard HTTP port must be a whole number between 1 and 65535") from err
    if isinstance(value, float) and value != port:
        raise ValueError("Dashboard HTTP port must be a whole number between 1 and 65535")
    if isinstance(value, str) and value.strip() != str(port):
        raise ValueError("Dashboard HTTP port must be a whole number between 1 and 65535")
    if not 1 <= port <= 65535:
        raise ValueError("Dashboard HTTP port must be a whole number between 1 and 65535")
    return port


class WebControlSettings:
    """Read and persist the one shared dashboard port for this integration."""

    def __init__(self, config_path: str | Path) -> None:
        self.path = Path(config_path) / _SETTINGS_FILENAME

    def load_port(self) -> int:
        """Load the saved port, defaulting safely for missing/invalid settings."""
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Settings file must contain a JSON object")
            return validate_web_control_port(data.get("port", DEFAULT_WEB_CONTROL_PORT))
        except FileNotFoundError:
            return DEFAULT_WEB_CONTROL_PORT
        except (OSError, json.JSONDecodeError, ValueError) as err:
            _LOG.warning("Unable to load Web Control settings from %s: %s; using port %d",
                         self.path, err, DEFAULT_WEB_CONTROL_PORT)
            return DEFAULT_WEB_CONTROL_PORT

    def effective_port(self) -> int:
        """Resolve environment override, saved setting, then the default."""
        override = os.getenv("UC_SYMPHONY_WEBVIEW_PORT", "").strip()
        if override:
            return validate_web_control_port(override)
        return self.load_port()

    def save_port(self, value: Any) -> int:
        """Validate and atomically persist the configured dashboard port."""
        port = validate_web_control_port(value)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary.write_text(json.dumps({"port": port}, indent=2) + "\n", encoding="utf-8")
        temporary.replace(self.path)
        return port
