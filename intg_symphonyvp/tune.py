"""Schema-driven Profile Select, Tune Select and Tune Number entities."""
import logging
import math
from typing import Any

from ucapi import StatusCodes
from ucapi.select import Attributes as SelectAttributes, Commands as SelectCommands, States as SelectStates
from ucapi.number import Attributes as NumberAttributes, Commands as NumberCommands, DisplayMode, Features, Options, States as NumberStates
from ucapi.button import Attributes as ButtonAttributes, Commands as ButtonCommands, States as ButtonStates
from ucapi_framework import ButtonEntity, NumberEntity, SelectEntity

from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.device import SymphonyVPDevice

_LOG = logging.getLogger(__name__)


def _visible(entry: dict[str, Any], profile: dict[str, Any]) -> bool:
    conditions = entry.get("when")
    if not isinstance(conditions, dict):
        return True
    for key, expected in conditions.items():
        actual = profile.get(key)
        if isinstance(expected, list):
            if actual not in expected:
                return False
        elif actual != expected:
            return False
    return True


def _decimal_places(value: Any) -> int:
    text = str(value)
    return len(text.partition(".")[2].rstrip("0")) if "." in text else 0


class SymphonyProfileSelect(SelectEntity):
    """Select the active Symphony profile by its displayed name."""

    def __init__(self, config: SymphonyVPConfig, device: SymphonyVPDevice) -> None:
        self._device = device
        self._option_to_id: dict[str, str] = {}
        super().__init__(
            f"select.{config.identifier}.active_profile",
            f"{config.name} Active Profile",
            {SelectAttributes.STATE: SelectStates.UNKNOWN, SelectAttributes.OPTIONS: [],
             SelectAttributes.CURRENT_OPTION: ""},
            cmd_handler=self._handle_command,
        )
        self.subscribe_to_device(device)

    async def sync_state(self) -> None:
        if not self._device.is_connected:
            self.update({SelectAttributes.STATE: SelectStates.UNAVAILABLE,
                         SelectAttributes.OPTIONS: [], SelectAttributes.CURRENT_OPTION: ""})
            return
        profiles = self._device.profiles
        counts: dict[str, int] = {}
        for p in profiles:
            counts[p.get("name", "Profile")] = counts.get(p.get("name", "Profile"), 0) + 1
        self._option_to_id = {}
        for p in profiles:
            name, pid = p.get("name", "Profile"), p.get("id")
            option = f"{name} ({pid})" if counts[name] > 1 else name
            self._option_to_id[option] = pid
        active = self._device.active_profile
        current = next((o for o, pid in self._option_to_id.items()
                        if active and pid == active.get("id")), "")
        self.update({SelectAttributes.STATE: SelectStates.ON,
                     SelectAttributes.OPTIONS: list(self._option_to_id),
                     SelectAttributes.CURRENT_OPTION: current})

    async def _handle_command(self, _entity: Any, cmd_id: str,
                              params: dict[str, Any] | None) -> StatusCodes:
        if cmd_id != SelectCommands.SELECT_OPTION:
            return StatusCodes.NOT_IMPLEMENTED
        option = params.get("option") if isinstance(params, dict) else None
        profile_id = self._option_to_id.get(option)
        if not profile_id:
            return StatusCodes.BAD_REQUEST
        return StatusCodes.OK if await self._device.set_active_profile(profile_id) else StatusCodes.SERVER_ERROR


class SymphonyTuneSelect(SelectEntity):
    """One schema-derived choice control for the active profile."""

    def __init__(self, config: SymphonyVPConfig, device: SymphonyVPDevice,
                 entry: dict[str, Any]) -> None:
        self._device, self._entry = device, entry
        self._option_values: dict[str, Any] = {}
        key = entry["key"]
        super().__init__(
            f"select.{config.identifier}.tune_{key}",
            f"{config.name} {entry.get('label', key)}",
            {SelectAttributes.STATE: SelectStates.UNKNOWN, SelectAttributes.OPTIONS: [],
             SelectAttributes.CURRENT_OPTION: ""},
            cmd_handler=self._handle_command,
        )
        self.subscribe_to_device(device)

    def _choices(self) -> list[tuple[Any, str]]:
        choices = self._entry.get("choices")
        if not isinstance(choices, list) and isinstance(self._entry.get("stops"), list):
            choices = [[value, f"{value:,} nits"] for value in self._entry["stops"]]
        return [(pair[0], str(pair[1])) for pair in choices or []
                if isinstance(pair, (list, tuple)) and len(pair) == 2]

    async def sync_state(self) -> None:
        profile = self._device.active_profile
        if not self._device.is_connected:
            self.update({SelectAttributes.STATE: SelectStates.UNAVAILABLE,
                         SelectAttributes.OPTIONS: [], SelectAttributes.CURRENT_OPTION: ""})
            return
        if profile is None or not _visible(self._entry, profile):
            self.update({SelectAttributes.STATE: SelectStates.UNAVAILABLE,
                         SelectAttributes.OPTIONS: [], SelectAttributes.CURRENT_OPTION: ""})
            return
        self._option_values = {}
        for value, label in self._choices():
            option = label if label not in self._option_values else f"{label} [{value}]"
            self._option_values[option] = value
        current_value = profile.get(self._entry["key"])
        current = next((o for o, v in self._option_values.items() if v == current_value), "")
        self.update({SelectAttributes.STATE: SelectStates.ON,
                     SelectAttributes.OPTIONS: list(self._option_values),
                     SelectAttributes.CURRENT_OPTION: current})

    async def _handle_command(self, _entity: Any, cmd_id: str,
                              params: dict[str, Any] | None) -> StatusCodes:
        if cmd_id != SelectCommands.SELECT_OPTION:
            return StatusCodes.NOT_IMPLEMENTED
        option = params.get("option") if isinstance(params, dict) else None
        if option not in self._option_values:
            return StatusCodes.BAD_REQUEST
        ok = await self._device.set_profile_value(self._entry["key"], self._option_values[option])
        return StatusCodes.OK if ok else StatusCodes.SERVER_ERROR


class SymphonyTuneNumber(NumberEntity):
    """One schema-derived numeric control for the active profile."""

    def __init__(self, config: SymphonyVPConfig, device: SymphonyVPDevice,
                 entry: dict[str, Any]) -> None:
        self._device, self._entry = device, entry
        self._minimum, self._maximum = entry["min"], entry["max"]
        self._step = entry.get("step", 1)
        if (
            any(isinstance(value, bool) or not isinstance(value, (int, float))
                or not math.isfinite(value)
                for value in (self._minimum, self._maximum, self._step)
            )
            or self._maximum <= self._minimum
            or self._step <= 0
        ):
            raise ValueError(f"Invalid numeric schema range or step for {entry.get('key')!r}")
        self._decimals = max(_decimal_places(self._minimum), _decimal_places(self._maximum),
                             _decimal_places(self._step))
        key = entry["key"]
        display_mode = DisplayMode.STEPPER if key == "display_peak" else DisplayMode.SLIDER
        opts = {Options.MIN: self._minimum, Options.MAX: self._maximum,
                Options.STEP: self._step, Options.DECIMALS: self._decimals,
                Options.READABLE: True, Options.DISPLAY_MODE: display_mode}
        if key == "display_peak":
            opts[Options.UNIT] = "nits"
        super().__init__(
            identifier=f"number.{config.identifier}.tune_{key}",
            name=f"{config.name} {entry.get('label', key)}",
            features=[Features.VALUE],
            attributes={NumberAttributes.STATE: NumberStates.UNKNOWN, NumberAttributes.VALUE: None},
            options=opts,
            cmd_handler=self._handle_command,
        )
        self.subscribe_to_device(device)

    async def sync_state(self) -> None:
        profile = self._device.active_profile
        if not self._device.is_connected:
            self.set_attributes(state=NumberStates.UNAVAILABLE, value=None, update=True)
        elif profile is None or not _visible(self._entry, profile):
            self.set_attributes(state=NumberStates.UNAVAILABLE, value=None, update=True)
        else:
            value = profile.get(self._entry["key"])
            if (isinstance(value, bool) or not isinstance(value, (int, float))
                    or not self._minimum <= value <= self._maximum):
                self.set_attributes(state=NumberStates.UNKNOWN, value=None, update=True)
            else:
                self.set_attributes(state=NumberStates.ON, value=value, update=True)

    async def _handle_command(self, _entity: Any, cmd_id: str,
                              params: dict[str, Any] | None,
                              _websocket: Any | None = None) -> StatusCodes:
        if cmd_id not in (NumberCommands.SET_VALUE, NumberCommands.INCREMENT, NumberCommands.DECREMENT):
            return StatusCodes.NOT_IMPLEMENTED
        if not self._device.is_connected:
            return StatusCodes.SERVER_ERROR
        profile = self._device.active_profile
        if profile is None or not _visible(self._entry, profile):
            return StatusCodes.SERVER_ERROR
        if cmd_id in (NumberCommands.INCREMENT, NumberCommands.DECREMENT):
            amount = params.get("step", self._step) if isinstance(params, dict) else self._step
            if (isinstance(amount, bool) or not isinstance(amount, (int, float))
                    or not math.isfinite(amount) or amount <= 0):
                return StatusCodes.BAD_REQUEST
            delta = amount if cmd_id == NumberCommands.INCREMENT else -amount
            # Device owns the lock so the read, calculation, and API write are atomic
            # across every entity issuing a profile write for this processor.
            ok = await self._device.adjust_profile_value(
                self._entry["key"], delta, minimum=self._minimum,
                maximum=self._maximum, step=self._step,
            )
            return StatusCodes.OK if ok else StatusCodes.SERVER_ERROR

        value = params.get("value") if isinstance(params, dict) else None
        if (isinstance(value, bool) or not isinstance(value, (int, float))
                or not math.isfinite(value) or not self._minimum <= value <= self._maximum):
            return StatusCodes.BAD_REQUEST
        # Symphony rounds to its schema step relative to min; mirror its API validation.
        value = round(round((value - self._minimum) / self._step) * self._step + self._minimum, 6)
        ok = await self._device.set_profile_value(self._entry["key"], value)
        return StatusCodes.OK if ok else StatusCodes.SERVER_ERROR


class SymphonyProcessorSelect(SelectEntity):
    """Curated schema-driven choice control for Symphony processor settings."""

    def __init__(self, config: SymphonyVPConfig, device: SymphonyVPDevice,
                 entry: dict[str, Any]) -> None:
        self._device, self._entry = device, entry
        self._option_values: dict[str, Any] = {}
        key = entry["key"]
        super().__init__(
            f"select.{config.identifier}.processor_{key}",
            f"{config.name} {entry.get('label', key)}",
            {SelectAttributes.STATE: SelectStates.UNKNOWN, SelectAttributes.OPTIONS: [],
             SelectAttributes.CURRENT_OPTION: ""},
            cmd_handler=self._handle_command,
        )
        self.subscribe_to_device(device)

    async def sync_state(self) -> None:
        if not self._device.is_connected:
            self.update({SelectAttributes.STATE: SelectStates.UNAVAILABLE,
                         SelectAttributes.OPTIONS: [], SelectAttributes.CURRENT_OPTION: ""})
            return
        settings = self._device.settings.get("processor", {})
        if not isinstance(settings, dict) or not _visible(self._entry, settings):
            self.update({SelectAttributes.STATE: SelectStates.UNAVAILABLE,
                         SelectAttributes.OPTIONS: [], SelectAttributes.CURRENT_OPTION: ""})
            return
        self._option_values = {}
        for pair in self._entry.get("choices", []):
            if isinstance(pair, (list, tuple)) and len(pair) == 2:
                value, label = pair
                option = str(label)
                if option in self._option_values:
                    option = f"{label} [{value}]"
                self._option_values[option] = value
        current_value = settings.get(self._entry["key"])
        current = next((o for o, v in self._option_values.items() if v == current_value), "")
        self.update({SelectAttributes.STATE: SelectStates.ON,
                     SelectAttributes.OPTIONS: list(self._option_values),
                     SelectAttributes.CURRENT_OPTION: current})

    async def _handle_command(self, _entity: Any, cmd_id: str,
                              params: dict[str, Any] | None) -> StatusCodes:
        if cmd_id != SelectCommands.SELECT_OPTION:
            return StatusCodes.NOT_IMPLEMENTED
        option = params.get("option") if isinstance(params, dict) else None
        if option not in self._option_values:
            return StatusCodes.BAD_REQUEST
        ok = await self._device.set_processor_value(self._entry["key"], self._option_values[option])
        return StatusCodes.OK if ok else StatusCodes.SERVER_ERROR


class SymphonyCompareButton(ButtonEntity):
    """Temporarily bypass tone mapping for a visual A/B comparison."""

    def __init__(self, config: SymphonyVPConfig, device: SymphonyVPDevice) -> None:
        self._device = device
        super().__init__(
            f"button.{config.identifier}.compare",
            f"{config.name} Compare (30 s)",
            cmd_handler=self._handle_command,
        )
        self.subscribe_to_device(device)

    async def sync_state(self) -> None:
        state = ButtonStates.AVAILABLE if self._device.is_connected else ButtonStates.UNAVAILABLE
        self.update({ButtonAttributes.STATE: state})

    async def _handle_command(self, _entity: Any, cmd_id: str,
                              _params: dict[str, Any] | None = None) -> StatusCodes:
        if cmd_id != ButtonCommands.PUSH:
            return StatusCodes.NOT_IMPLEMENTED
        return StatusCodes.OK if await self._device.toggle_compare() else StatusCodes.SERVER_ERROR


def create_tune_entities(config: SymphonyVPConfig, device: SymphonyVPDevice) -> list[Any]:
    """Create controls directly from the schema fetched during device connection."""
    entities: list[Any] = [SymphonyProfileSelect(config, device), SymphonyCompareButton(config, device)]
    # The full schema remains cached; only everyday controls are exposed on the remote.
    remote_profile_keys = {"display_peak", "curve", "brightness", "dark_boost", "mode",
                           "fixed_source_peak", "output_mode"}
    for entry in device.schema.get("profile", []):
        if not isinstance(entry, dict) or entry.get("key") not in remote_profile_keys:
            continue
        if entry.get("type") == "choice" and isinstance(entry.get("choices"), list):
            entities.append(SymphonyTuneSelect(config, device, entry))
        elif (
            entry.get("type") == "number"
            and all(
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and math.isfinite(value)
                for value in (entry.get("min"), entry.get("max"), entry.get("step", 1))
            )
            and entry["max"] > entry["min"]
            and entry.get("step", 1) > 0
        ):
            entities.append(SymphonyTuneNumber(config, device, entry))
    remote_processor_keys = {"processing", "lookahead_unit", "lookahead_ms", "lookahead"}
    for entry in device.schema.get("processor", []):
        if (isinstance(entry, dict) and entry.get("key") in remote_processor_keys
                and entry.get("type") == "choice" and isinstance(entry.get("choices"), list)):
            entities.append(SymphonyProcessorSelect(config, device, entry))
    _LOG.info("Created %d Symphony profile/tune controls for %s", len(entities), config.name)
    return entities
