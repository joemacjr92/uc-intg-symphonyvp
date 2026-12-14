"""Symphony VP device lifecycle, settings cache and shared live status stream."""
import asyncio
import logging
from typing import Any

from ucapi_framework import DeviceEvents, PollingDevice

from intg_symphonyvp.api_client import SymphonyApiClient
from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.web_control import web_control_server

_LOG = logging.getLogger(__name__)


class SymphonyVPDevice(PollingDevice):
    """Maintain one API client and publish status/settings to all entities."""

    def __init__(self, device_config: SymphonyVPConfig, **kwargs: Any) -> None:
        super().__init__(device_config, poll_interval=1, **kwargs)
        self._client = SymphonyApiClient(device_config.host, device_config.port)
        self._status: dict[str, Any] | None = None
        self._schema: dict[str, Any] = {}
        self._settings: dict[str, Any] = {}
        self._live = False
        self.events.on(DeviceEvents.CONNECTED, self._on_connected)
        web_control_server.register_device(self)

    @property
    def identifier(self) -> str:
        return self._device_config.identifier

    @property
    def name(self) -> str:
        return self._device_config.name

    @property
    def address(self) -> str:
        return self._device_config.host

    @property
    def log_id(self) -> str:
        return self._device_config.name

    @property
    def is_connected(self) -> bool:
        """True only while Symphony VP is reachable, not just while retrying."""
        return super().is_connected and self._live

    @property
    def status(self) -> dict[str, Any] | None:
        return self._status

    @property
    def schema(self) -> dict[str, Any]:
        return self._schema

    @property
    def settings(self) -> dict[str, Any]:
        return self._settings

    @property
    def profiles(self) -> list[dict[str, Any]]:
        return list(self._settings.get("profiles", []))

    @property
    def active_profile(self) -> dict[str, Any] | None:
        active_id = self._settings.get("active_profile")
        return next((p for p in self.profiles if p.get("id") == active_id), None)

    def push_update(self) -> None:
        """Publish native entity changes and fan out the cached status to Web Control."""
        super().push_update()
        web_control_server.publish(self)

    def _on_connected(self, device_id: str) -> None:
        if device_id == self.identifier:
            self.push_update()

    async def refresh_settings(self, *, publish: bool = True) -> dict[str, Any]:
        """Read current profile values; API mutations return this same settings shape."""
        schema, settings = await asyncio.gather(
            self._client.get("/api/schema"),
            self._client.get("/api/settings"),
        )
        if not isinstance(schema, dict) or not isinstance(settings, dict):
            raise ValueError("Symphony VP returned invalid schema/settings data")
        if not isinstance(schema.get("profile"), list) or not isinstance(schema.get("processor"), list):
            raise ValueError("Symphony VP returned an invalid settings schema")
        if not isinstance(settings.get("profiles"), list):
            raise ValueError("Symphony VP returned an invalid profiles list")
        self._schema, self._settings = schema, settings
        if publish:
            self.push_update()
        return settings

    async def establish_connection(self) -> None:
        """Load status, schema and profiles before the framework registers entities."""
        status = await self._client.get("/api/status")
        if not isinstance(status, dict) or "api_version" not in status:
            raise ValueError("Symphony VP returned an invalid /api/status response")
        self._status = status
        await self.refresh_settings(publish=False)
        self._live = True
        _LOG.info("[%s] Connected to Symphony VP API %s; loaded %d profiles and %d tune entries",
                  self.name, status.get("api_version"), len(self.profiles),
                  len(self._schema.get("profile", [])))

    async def set_active_profile(self, profile_id: str) -> bool:
        if not self.is_connected or not any(p.get("id") == profile_id for p in self.profiles):
            return False
        try:
            result = await self._client.request("POST", "/api/active", {"id": profile_id})
            if not isinstance(result, dict) or not isinstance(result.get("profiles"), list):
                raise ValueError("Invalid settings response after profile selection")
            self._settings = result
            self.push_update()
            return True
        except Exception:
            _LOG.exception("[%s] Unable to select profile %s", self.name, profile_id)
            return False

    async def set_profile_value(self, key: str, value: Any) -> bool:
        profile = self.active_profile
        if not self.is_connected or profile is None:
            return False
        entry = next((e for e in self._schema.get("profile", []) if e.get("key") == key), None)
        if not isinstance(entry, dict) or entry.get("type") not in ("choice", "number"):
            return False
        try:
            result = await self._client.request("PATCH", f"/api/profiles/{profile['id']}", {key: value})
            if not isinstance(result, dict) or not isinstance(result.get("profiles"), list):
                raise ValueError("Invalid settings response after profile update")
            self._settings = result
            self.push_update()
            return True
        except Exception:
            _LOG.exception("[%s] Unable to update profile setting %s", self.name, key)
            return False

    async def set_processor_value(self, key: str, value: Any) -> bool:
        """Update one documented processor setting through PATCH /api/processor."""
        if not self.is_connected:
            return False
        entry = next((e for e in self._schema.get("processor", [])
                      if isinstance(e, dict) and e.get("key") == key), None)
        if not isinstance(entry, dict) or entry.get("type") not in ("choice", "number"):
            return False
        try:
            result = await self._client.request("PATCH", "/api/processor", {key: value})
            if not isinstance(result, dict) or not isinstance(result.get("processor"), dict):
                raise ValueError("Invalid settings response after processor update")
            self._settings = result
            self.push_update()
            return True
        except Exception:
            _LOG.exception("[%s] Unable to update processor setting %s", self.name, key)
            return False

    async def start_compare(self) -> bool:
        """Start Symphony's documented 30-second temporary bypass comparison."""
        if not self.is_connected:
            return False
        try:
            await self._client.request("POST", "/api/compare", {"seconds": 30})
            status = await self._client.get("/api/status")
            if not isinstance(status, dict):
                raise ValueError("Invalid status response after starting Compare")
            self._status = status
            self.push_update()
            return True
        except Exception:
            _LOG.exception("[%s] Unable to start Compare mode", self.name)
            return False

    def _mark_offline(self) -> None:
        if not self._live:
            return
        self._live = False
        self._status = None
        _LOG.warning("[%s] Lost the Symphony VP live feed", self.name)
        self.push_update()

    async def poll_device(self) -> None:
        """Keep one SSE stream open; framework handles stream failure/reconnect."""
        try:
            async for payload in self._client.live_status():
                if not self._live:
                    # Profiles may have changed while we were away.
                    await self.refresh_settings(publish=False)
                    self._status = payload
                    self._live = True
                    _LOG.info("[%s] Symphony VP is back", self.name)
                    self.events.emit(DeviceEvents.CONNECTED, self.identifier)
                elif payload != self._status:
                    self._status = payload
                    self.push_update()
        except Exception:
            self._mark_offline()
            raise
        # The server can also end the stream cleanly.
        self._mark_offline()

    async def disconnect(self) -> None:
        try:
            await super().disconnect()
        finally:
            self._live = False
            self._status = None
            self._schema = {}
            self._settings = {}
            await self._client.close()
            self.push_update()
        _LOG.info("[%s] Symphony VP connection closed", self.name)
