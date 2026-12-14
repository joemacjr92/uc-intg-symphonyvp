"""Unfolded Circle setup flow for Symphony VP."""

import logging
import os
from typing import Any

from ucapi import RequestUserInput
from ucapi_framework import BaseSetupFlow

from intg_symphonyvp.config import DEFAULT_PORT, SymphonyVPConfig, normalize_host
from intg_symphonyvp.probe import probe_symphonyvp
from intg_symphonyvp.web_control.settings import (
    DEFAULT_WEB_CONTROL_PORT,
    WebControlSettings,
    validate_web_control_port,
)

_LOG = logging.getLogger(__name__)
DEFAULT_NAME = "Symphony VP"


class SymphonyVPSetupFlow(BaseSetupFlow[SymphonyVPConfig]):
    """Configure and validate a Symphony VP connection."""

    def _existing_config(self) -> SymphonyVPConfig | None:
        if self._add_mode:
            return None
        return self.selected_config_entry

    def _build_form(
        self,
        name: str,
        host: str,
        port: int | str = DEFAULT_PORT,
        error: str | None = None,
        webview_port: int | str = DEFAULT_WEB_CONTROL_PORT,
    ) -> RequestUserInput:
        settings: list[dict[str, Any]] = []
        if error:
            settings.append({
                "id": "error",
                "label": {"en": "Error"},
                "field": {"label": {"value": {"en": error}}},
            })
        settings.extend([
            {
                "id": "name",
                "label": {"en": "Device Name"},
                "field": {"text": {"value": name}},
            },
            {
                "id": "host",
                "label": {"en": "IP Address or Hostname"},
                "field": {"text": {"value": host}},
            },
            {
                "id": "port",
                "label": {"en": "HTTP Port (default: 80)"},
                "field": {"text": {"value": str(port)}},
            },
            {
                "id": "webview_port",
                "label": {
                    "en": "Dashboard HTTP Port (default: 9990; restart required)"
                    + (" — environment override active" if os.getenv("UC_SYMPHONY_WEBVIEW_PORT", "").strip() else "")
                },
                "field": {"text": {"value": str(webview_port)}},
            },
        ])
        return RequestUserInput({"en": "Symphony VP Setup"}, settings)

    def get_manual_entry_form(self) -> RequestUserInput:
        existing = self._existing_config()
        webview_port = WebControlSettings(self.config.data_path).load_port()
        if existing:
            return self._build_form(
                existing.name, existing.host, existing.port,
                webview_port=webview_port,
            )
        return self._build_form(
            DEFAULT_NAME, "", DEFAULT_PORT, webview_port=webview_port
        )

    async def query_device(
        self, input_values: dict[str, Any]
    ) -> SymphonyVPConfig | RequestUserInput:
        raw_host = input_values.get("host") or ""
        name = (input_values.get("name") or "").strip() or DEFAULT_NAME
        raw_port = input_values.get("port", DEFAULT_PORT)
        raw_webview_port = input_values.get(
            "webview_port", WebControlSettings(self.config.data_path).load_port()
        )

        try:
            host = normalize_host(raw_host)
        except ValueError as err:
            display_host = raw_host if isinstance(raw_host, str) else ""
            return self._build_form(
                name, display_host, raw_port or DEFAULT_PORT, str(err), raw_webview_port
            )

        try:
            if isinstance(raw_port, bool):
                raise ValueError
            port = int(raw_port)
            if isinstance(raw_port, float) and raw_port != port:
                raise ValueError
            if isinstance(raw_port, str) and raw_port.strip() != str(port):
                raise ValueError
            if not 1 <= port <= 65535:
                raise ValueError
        except (TypeError, ValueError, OverflowError):
            display_port = raw_port if isinstance(raw_port, str) else DEFAULT_PORT
            return self._build_form(
                name, host, display_port,
                "Port must be a whole number between 1 and 65535.",
                raw_webview_port,
            )

        try:
            webview_port = validate_web_control_port(raw_webview_port)
        except ValueError as err:
            return self._build_form(name, host, port, str(err), raw_webview_port)

        _LOG.info("Testing Symphony VP at %s:%d", host, port)
        error = await probe_symphonyvp(host, port)
        if error:
            return self._build_form(
                name, host, port, f"{error}. Check the address and port, then try again.",
                webview_port,
            )

        try:
            WebControlSettings(self.config.data_path).save_port(webview_port)
        except OSError as err:
            _LOG.error("Unable to save dashboard HTTP port: %s", err)
            return self._build_form(
                name, host, port, "Unable to save the dashboard HTTP port. Check integration configuration storage.",
                webview_port,
            )
        _LOG.info("Saved shared Web Control HTTP port %d; restart the integration to apply it", webview_port)

        existing = self._existing_config()
        identifier = (
            existing.identifier
            if existing
            else f"symphonyvp_{host.replace('.', '_').replace(':', '_')}_{port}"
        )
        return SymphonyVPConfig(
            identifier=identifier,
            name=name,
            host=host,
            port=port,
        )
