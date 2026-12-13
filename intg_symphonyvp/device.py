"""Symphony VP device lifecycle and shared live status stream."""
import logging
from typing import Any

from ucapi_framework import DeviceEvents, PollingDevice

from intg_symphonyvp.api_client import SymphonyApiClient
from intg_symphonyvp.config import SymphonyVPConfig

_LOG = logging.getLogger(__name__)


class SymphonyVPDevice(PollingDevice):
    """Maintain one API client and publish status snapshots to all entities."""

    def __init__(self, device_config: SymphonyVPConfig, **kwargs: Any) -> None:
        super().__init__(device_config, poll_interval=1, **kwargs)
        self._client = SymphonyApiClient(device_config.host, device_config.port)
        self._status: dict[str, Any] | None = None
        self.events.on(DeviceEvents.CONNECTED, self._on_connected)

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
    def status(self) -> dict[str, Any] | None:
        return self._status

    def _on_connected(self, device_id: str) -> None:
        if device_id == self.identifier:
            self.push_update()

    async def establish_connection(self) -> None:
        """Load the first status snapshot before opening the live stream."""
        payload = await self._client.get("/api/status")
        if not isinstance(payload, dict) or "api_version" not in payload:
            raise ValueError("Symphony VP returned an invalid /api/status response")
        self._status = payload
        _LOG.info("[%s] Connected to Symphony VP API %s", self.name, payload.get("api_version"))

    async def poll_device(self) -> None:
        """Keep one SSE stream open; framework reconnects after a stream failure."""
        async for payload in self._client.live_status():
            if payload != self._status:
                self._status = payload
                self.push_update()

    async def disconnect(self) -> None:
        try:
            await super().disconnect()
        finally:
            self._status = None
            await self._client.close()
            self.push_update()
        _LOG.info("[%s] Symphony VP connection closed", self.name)
