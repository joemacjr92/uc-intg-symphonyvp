"""Symphony VP device lifecycle, settings cache and shared live status stream."""
import asyncio
import logging
import math
import time
from typing import Any

from ucapi_framework import DeviceEvents, PollingDevice

from intg_symphonyvp.api_client import SymphonyApiClient
from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.web_control import web_control_server

_LOG = logging.getLogger(__name__)
_INITIAL_RETRY_DELAY = 1.0
_MAX_RETRY_DELAY = 30.0
_STABLE_STREAM_INTERVAL = 30.0
_SETTINGS_REFRESH_INTERVAL = 5.0
_NATIVE_UPDATE_INTERVAL = 1.0


class SymphonyVPDevice(PollingDevice):
    """Maintain one API client and publish status/settings to all entities."""

    def __init__(self, device_config: SymphonyVPConfig, **kwargs: Any) -> None:
        super().__init__(device_config, poll_interval=1, **kwargs)
        self._client = SymphonyApiClient(device_config.host, device_config.port)
        # Serialize all profile writes, including read/modify/write adjustments.
        self._write_lock = asyncio.Lock()
        # Keep OSD commands independent from profile/tuning write serialization.
        self._menu_lock = asyncio.Lock()
        # PollingDevice checks _poll_task before awaiting establish_connection();
        # serialize that whole operation to prevent duplicate discovery/SSE workers.
        self._connect_lock = asyncio.Lock()
        self._settings_refresh_task: asyncio.Task[None] | None = None
        self._status: dict[str, Any] | None = None
        self._last_status_at = 0.0
        cached_schema = getattr(device_config, "schema_cache", {})
        self._schema: dict[str, Any] = dict(cached_schema) if isinstance(cached_schema, dict) else {}
        self._settings: dict[str, Any] = {}
        self._live = False
        self._retry_delay = _INITIAL_RETRY_DELAY
        self._next_retry_at = 0.0
        self._last_native_update_at = 0.0
        self._native_update_handle: asyncio.TimerHandle | None = None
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
    def compare_active(self) -> bool | None:
        """Return the live Compare state, or None when telemetry is missing/stale."""
        if (not self.is_connected or self._last_status_at <= 0
                or time.monotonic() - self._last_status_at > 2.0):
            return None
        return self._compare_active_from_status(self._status)

    @staticmethod
    def _compare_active_from_status(status: dict[str, Any] | None) -> bool | None:
        """Interpret the API's compare_s countdown without confusing saved bypass."""
        if not isinstance(status, dict):
            return None
        remaining = status.get("compare_s")
        if (isinstance(remaining, bool) or not isinstance(remaining, (int, float))
                or not math.isfinite(remaining) or remaining < 0):
            return None
        return remaining > 0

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

    def _cancel_pending_native_update(self) -> None:
        handle = self._native_update_handle
        self._native_update_handle = None
        if handle is not None:
            handle.cancel()

    def _publish_native_update(self) -> None:
        """Publish the latest cached state to native entities."""
        self._last_native_update_at = time.monotonic()
        super().push_update()

    def _publish_coalesced_native_update(self) -> None:
        """Publish one latest-state refresh after the native update interval."""
        self._native_update_handle = None
        self._publish_native_update()

    def _publish_telemetry_update(self, previous_status: dict[str, Any]) -> None:
        """Keep dashboard telemetry full-rate while coalescing routine native updates."""
        web_control_server.publish(self)
        compare_changed = (
            self._compare_active_from_status(previous_status)
            != self._compare_active_from_status(self._status)
        )
        important_change = compare_changed or any(
            previous_status.get(section) != (self._status or {}).get(section)
            for section in ("input", "output", "processing", "engine_running")
        )
        if important_change:
            # Signal/processing transitions are events, not noisy measurements:
            # publish each transition immediately, even inside the normal interval.
            self._cancel_pending_native_update()
            self._publish_native_update()
            return

        now = time.monotonic()
        elapsed = now - self._last_native_update_at
        if self._last_native_update_at == 0.0 or elapsed >= _NATIVE_UPDATE_INTERVAL:
            self._cancel_pending_native_update()
            self._publish_native_update()
        elif self._native_update_handle is None:
            delay = max(0.0, _NATIVE_UPDATE_INTERVAL - elapsed)
            self._native_update_handle = asyncio.get_running_loop().call_later(
                delay, self._publish_coalesced_native_update
            )

    def push_update(self) -> None:
        """Immediately publish control/lifecycle changes and update the dashboard."""
        self._cancel_pending_native_update()
        self._publish_native_update()
        web_control_server.publish(self)

    def _on_connected(self, device_id: str) -> None:
        if device_id == self.identifier:
            self.push_update()

    def _schedule_retry(self) -> None:
        """Schedule the next recovery attempt with bounded exponential backoff."""
        self._next_retry_at = time.monotonic() + self._retry_delay
        self._retry_delay = min(self._retry_delay * 2, _MAX_RETRY_DELAY)

    async def refresh_settings(self, *, publish: bool = True) -> dict[str, Any]:
        """Read current profile values and persist the schema used for entity creation."""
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
        # update_config persists this per-device cache through BaseConfigManager.
        self.update_config(schema_cache=schema)
        if publish:
            self.push_update()
        return settings

    async def refresh_external_settings(self) -> bool:
        """Refresh settings changed outside the integration without losing good state."""
        async with self._write_lock:
            settings = await self._client.get("/api/settings")
            if not isinstance(settings, dict) or not isinstance(settings.get("profiles"), list):
                raise ValueError("Symphony VP returned invalid settings data")
            if settings == self._settings:
                return False
            self._settings = settings
        self.push_update()
        return True

    def _start_settings_refresh(self) -> None:
        """Start one low-rate settings refresh worker for the live connection."""
        if self._settings_refresh_task is None or self._settings_refresh_task.done():
            self._settings_refresh_task = asyncio.create_task(
                self._settings_refresh_loop(),
                name=f"{self.identifier}-settings-refresh",
            )

    async def _stop_settings_refresh(self) -> None:
        """Cancel and await the settings worker before closing the shared API client."""
        task = self._settings_refresh_task
        self._settings_refresh_task = None
        if task is not None and task is not asyncio.current_task():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass

    async def _settings_refresh_loop(self) -> None:
        """Refresh external settings sequentially; never overlap requests."""
        try:
            while self._live:
                await asyncio.sleep(_SETTINGS_REFRESH_INTERVAL)
                if not self._live:
                    break
                try:
                    await self.refresh_external_settings()
                except asyncio.CancelledError:
                    raise
                except Exception:
                    # Keep the last-known-good settings and try again next interval.
                    _LOG.warning(
                        "[%s] Settings refresh failed; retaining last-known-good settings",
                        self.name,
                        exc_info=True,
                    )
        except asyncio.CancelledError:
            raise

    async def connect(self) -> bool:
        """Make the framework's check-and-start connection operation idempotent."""
        async with self._connect_lock:
            return await super().connect()

    async def establish_connection(self) -> None:
        """Discover the processor; remain startable offline so cached entities register."""
        try:
            status = await self._client.get("/api/status")
            if not isinstance(status, dict) or "api_version" not in status:
                raise ValueError("Symphony VP returned an invalid /api/status response")
            await self.refresh_settings(publish=False)
            self._status = status
            self._last_status_at = time.monotonic()
            self._live = True
            self._start_settings_refresh()
            self._next_retry_at = 0.0
            _LOG.info(
                "[%s] Connected to Symphony VP API %s; loaded %d profiles and %d tune entries",
                self.name, status.get("api_version"), len(self.profiles),
                len(self._schema.get("profile", [])),
            )
        except Exception:
            # PollingDevice must still start its task: poll_device owns retries and
            # the driver's connection-before-registry flow can use schema_cache.
            self._live = False
            self._status = None
            self._schedule_retry()
            _LOG.warning(
                "[%s] Symphony VP unavailable during connection setup; will retry",
                self.name, exc_info=True,
            )


    async def _menu_action_unlocked(self, path: str) -> bool:
        """Perform one explicit menu action without retrying ambiguous outcomes."""
        if not self.is_connected:
            return False
        try:
            await self._client.request("POST", path, {})
            return True
        except Exception as err:
            status_code = getattr(err, "status_code", None)
            if status_code == 503:
                _LOG.warning(
                    "[%s] OSD action %s returned HTTP 503; outcome may be ambiguous, not retrying",
                    self.name, path,
                )
            elif status_code == 409:
                _LOG.info("[%s] OSD action %s rejected because the menu is closed", self.name, path)
            else:
                _LOG.warning("[%s] OSD action %s failed: %s", self.name, path, err)
            return False

    async def open_menu(self) -> bool:
        """Open the native OSD menu."""
        async with self._menu_lock:
            return await self._menu_action_unlocked("/api/menu/open")

    async def close_menu(self) -> bool:
        """Close the native OSD menu."""
        async with self._menu_lock:
            return await self._menu_action_unlocked("/api/menu/close")

    async def _dashboard_action_unlocked(
        self, path: str, data: dict[str, Any] | None = None
    ) -> bool:
        """Perform one explicit native Dashboard action without retrying ambiguous outcomes."""
        if not self.is_connected:
            return False
        try:
            await self._client.request("POST", path, data)
            return True
        except Exception as err:
            status_code = getattr(err, "status_code", None)
            if status_code == 503:
                _LOG.warning(
                    "[%s] Dashboard action %s returned HTTP 503; outcome may be ambiguous, not retrying",
                    self.name, path,
                )
            elif status_code == 409:
                _LOG.info(
                    "[%s] Dashboard action %s rejected because the menu is closed",
                    self.name, path,
                )
            else:
                _LOG.warning("[%s] Dashboard action %s failed: %s", self.name, path, err)
            return False

    async def open_dashboard(self) -> bool:
        """Open the native Dashboard overlay over video."""
        async with self._menu_lock:
            return await self._dashboard_action_unlocked(
                "/api/menu/open", {"page": "dashboard"}
            )

    async def close_dashboard(self) -> bool:
        """Close the native Dashboard overlay."""
        async with self._menu_lock:
            return await self._dashboard_action_unlocked("/api/menu/close")

    async def toggle_dashboard(self) -> bool:
        """Toggle the Dashboard based on a fresh, validated menu-state read.

        A different OSD page is replaced by the Dashboard. It is not restored
        when the Dashboard is subsequently closed.
        """
        async with self._menu_lock:
            if not self.is_connected:
                return False
            try:
                state = await self._client.get("/api/menu")
            except Exception as err:
                _LOG.warning(
                    "[%s] Unable to read Dashboard state; toggle not sent: %s",
                    self.name, err,
                )
                return False

            if (
                not isinstance(state, dict)
                or type(state.get("open")) is not bool
                or "page" not in state
                or (
                    state["page"] is not None
                    and (
                        not isinstance(state["page"], str)
                        or not state["page"]
                    )
                )
                or (not state["open"] and state["page"] is not None)
            ):
                _LOG.warning(
                    "[%s] Dashboard state response has invalid 'open'/'page' fields; "
                    "toggle not sent",
                    self.name,
                )
                return False

            dashboard_open = state["open"] and state["page"] == "dashboard"
            if dashboard_open:
                return await self._dashboard_action_unlocked("/api/menu/close")
            # A closed menu, the box's own first OSD page (page=null), or any
            # controller page all transition to the Dashboard overlay.
            return await self._dashboard_action_unlocked(
                "/api/menu/open", {"page": "dashboard"}
            )

    async def toggle_menu(self) -> bool:
        """Toggle OSD from a fresh, validated menu-state read."""
        async with self._menu_lock:
            if not self.is_connected:
                return False
            try:
                state = await self._client.get("/api/menu")
            except Exception as err:
                _LOG.warning("[%s] Unable to read OSD state; toggle not sent: %s", self.name, err)
                return False
            if not isinstance(state, dict) or type(state.get("open")) is not bool:
                _LOG.warning(
                    "[%s] OSD state response has no boolean 'open' field; toggle not sent",
                    self.name,
                )
                return False
            path = "/api/menu/close" if state["open"] else "/api/menu/open"
            return await self._menu_action_unlocked(path)

    async def send_menu_key(self, key: str) -> bool:
        """Send one documented OSD navigation key; never replay an ambiguous request."""
        if key not in {"up", "down", "left", "right", "ok", "back"}:
            return False
        async with self._menu_lock:
            if not self.is_connected:
                return False
            try:
                result = await self._client.request("POST", "/api/menu/key", {"key": key})
            except Exception as err:
                status_code = getattr(err, "status_code", None)
                if status_code == 503:
                    _LOG.warning(
                        "[%s] OSD key %s returned HTTP 503; outcome may be ambiguous, not retrying",
                        self.name, key,
                    )
                elif status_code == 409:
                    _LOG.info("[%s] OSD key %s ignored because the menu is closed", self.name, key)
                else:
                    _LOG.warning("[%s] OSD key %s failed: %s", self.name, key, err)
                return False
            if not isinstance(result, dict) or type(result.get("used")) is not bool:
                _LOG.warning("[%s] OSD key %s returned an invalid response", self.name, key)
                return False
            if not result["used"]:
                _LOG.info("[%s] OSD menu did not handle key %s", self.name, key)
                return False
            return True

    async def set_active_profile(self, profile_id: str) -> bool:
        """Serialize profile selection against numeric read/modify/write commands."""
        async with self._write_lock:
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
        """Serialize an absolute profile write against all other profile writes."""
        async with self._write_lock:
            return await self._set_profile_value_unlocked(key, value)

    async def _set_profile_value_unlocked(self, key: str, value: Any) -> bool:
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

    async def adjust_profile_value(
        self, key: str, delta: float, *, minimum: float | None = None,
        maximum: float | None = None, step: float | None = None,
    ) -> bool:
        """Atomically adjust a numeric profile setting within the entity's range."""
        async with self._write_lock:
            profile = self.active_profile
            if not self.is_connected or profile is None:
                return False
            entry = next((e for e in self._schema.get("profile", [])
                          if isinstance(e, dict) and e.get("key") == key), None)
            if not isinstance(entry, dict) or entry.get("type") != "number":
                return False
            current = profile.get(key)
            if isinstance(current, bool) or not isinstance(current, (int, float)):
                return False
            minimum = entry.get("min") if minimum is None else minimum
            maximum = entry.get("max") if maximum is None else maximum
            step = entry.get("step", 1) if step is None else step
            bounds = (minimum, maximum, step)
            if (any(isinstance(value, bool) or not isinstance(value, (int, float))
                    or not math.isfinite(value) for value in bounds)
                    or minimum > maximum or step <= 0
                    or isinstance(delta, bool) or not isinstance(delta, (int, float))
                    or not math.isfinite(delta) or delta == 0):
                return False
            # Number-entity increment/decrement commands are clamped to their bounds.
            value = min(max(current + delta, minimum), maximum)
            value = round(round((value - minimum) / step) * step + minimum, 6)
            return await self._set_profile_value_unlocked(key, value)

    async def set_processor_value(self, key: str, value: Any) -> bool:
        """Update one documented processor setting through PATCH /api/processor."""
        async with self._write_lock:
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

    async def toggle_compare(self) -> bool:
        """Toggle the temporary Compare bypass using fresh /api/live state."""
        if not self.is_connected:
            return False
        active = self.compare_active
        if active is None:
            _LOG.warning("[%s] Cannot toggle Compare without fresh compare_s telemetry", self.name)
            return False

        seconds = 0 if active else 30
        try:
            result = await self._client.request(
                "POST", "/api/compare", {"seconds": seconds}
            )
            if not isinstance(result, dict):
                raise ValueError("Invalid response after changing Compare mode")
            remaining = result.get("compare_s")
            if (isinstance(remaining, bool) or not isinstance(remaining, (int, float))
                    or not math.isfinite(remaining) or remaining < 0):
                raise ValueError("Compare response did not contain a valid compare_s value")
            processing = result.get("processing")
            setting = result.get("setting")
            if processing not in ("on", "bypass") or setting not in ("on", "bypass"):
                raise ValueError("Compare response did not contain valid processing state")
            if (remaining > 0) != (seconds > 0):
                raise ValueError("Compare response did not confirm the requested state")

            # The command response is authoritative immediately; subsequent SSE
            # snapshots continue to track the countdown and automatic expiry.
            self._status = dict(self._status or {})
            self._status.update({
                "compare_s": remaining,
                "processing": processing,
                "setting": setting,
            })
            self._last_status_at = time.monotonic()
            self.push_update()
            return True
        except Exception:
            _LOG.exception("[%s] Unable to toggle Compare mode", self.name)
            return False

    async def _mark_offline(self) -> None:
        if not self._live:
            return
        self._live = False
        self._status = None
        self._last_status_at = 0.0
        await self._stop_settings_refresh()
        _LOG.warning("[%s] Lost the Symphony VP live feed", self.name)
        self.push_update()

    async def poll_device(self) -> None:
        """Maintain one SSE stream and retry discovery after startup or stream failure."""
        if not self._live:
            if time.monotonic() < self._next_retry_at:
                return
            await self.establish_connection()
            if not self._live:
                return
            # A later successful discovery may unlock schema-derived entities.
            self.events.emit(DeviceEvents.CONNECTED, self.identifier)

        stream_started_at = time.monotonic()
        try:
            async for payload in self._client.live_status():
                self._last_status_at = time.monotonic()
                if not self._live:
                    self._status = payload
                    self._last_status_at = time.monotonic()
                    self._live = True
                    _LOG.info("[%s] Symphony VP live feed is back", self.name)
                    self.events.emit(DeviceEvents.CONNECTED, self.identifier)
                elif payload != self._status:
                    previous_status = self._status or {}
                    self._status = payload
                    self._publish_telemetry_update(previous_status)
        except Exception:
            await self._mark_offline()
            if time.monotonic() - stream_started_at >= _STABLE_STREAM_INTERVAL:
                self._retry_delay = _INITIAL_RETRY_DELAY
            self._schedule_retry()
            _LOG.warning("[%s] Symphony VP live feed failed; retry scheduled", self.name,
                         exc_info=True)
            return

        # The server can also end the stream cleanly.
        await self._mark_offline()
        if time.monotonic() - stream_started_at >= _STABLE_STREAM_INTERVAL:
            self._retry_delay = _INITIAL_RETRY_DELAY
        self._schedule_retry()

    async def disconnect(self) -> None:
        """Serialize full teardown against an in-progress initial connection."""
        async with self._connect_lock:
            self._cancel_pending_native_update()
            await self._stop_settings_refresh()
            try:
                await super().disconnect()
            finally:
                self._live = False
                self._status = None
                self._last_status_at = 0.0
                self._settings = {}
                self._next_retry_at = 0.0
                await self._client.close()
                self.push_update()
        _LOG.info("[%s] Symphony VP connection closed", self.name)
