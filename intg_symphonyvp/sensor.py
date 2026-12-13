"""Read-only sensors sourced from Symphony VP /api/status."""
import logging
from typing import Any

from ucapi.sensor import Attributes, DeviceClasses, Options, States
from ucapi_framework import SensorEntity

from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.device import SymphonyVPDevice

_LOG = logging.getLogger(__name__)


def _read_path(data: dict[str, Any], path: str) -> Any:
    value: Any = data
    for key in path.split("."):
        if not isinstance(value, dict):
            return None
        value = value.get(key)
    return value


class SymphonyVPSensor(SensorEntity):
    """A sensor reading one field from the latest status snapshot."""

    def __init__(
        self, entity_id: str, name: str, device: SymphonyVPDevice,
        path: str, unit: str | None = None, formatter: str | None = None,
    ) -> None:
        options = {Options.CUSTOM_UNIT: unit} if unit else None
        super().__init__(
            entity_id, name, [],
            {Attributes.STATE: States.UNKNOWN, Attributes.VALUE: ""},
            device_class=DeviceClasses.CUSTOM, options=options,
        )
        self._device = device
        self._path = path
        self._formatter = formatter
        self.subscribe_to_device(device)

    async def sync_state(self) -> None:
        if not self._device.is_connected:
            self.update({Attributes.STATE: States.UNAVAILABLE, Attributes.VALUE: ""})
            return
        status = self._device.status
        value = _read_path(status, self._path) if status else None
        if value is None:
            self.update({Attributes.STATE: States.UNKNOWN, Attributes.VALUE: ""})
            return
        if self._formatter == "resolution":
            width = _read_path(status, self._path + ".width")
            height = _read_path(status, self._path + ".height")
            value = f"{width}x{height}" if width and height else None
        elif self._formatter == "rate":
            value = str(value)
        if value is None:
            self.update({Attributes.STATE: States.UNKNOWN, Attributes.VALUE: ""})
            return
        self.update({Attributes.STATE: States.ON, Attributes.VALUE: value})


def create_sensors(config: SymphonyVPConfig, device: SymphonyVPDevice) -> list[SensorEntity]:
    """Create the initial signal, processing, engine and audio sensor set."""
    definitions = [
        ("input_present", "Input Present", "input.present", None, None),
        ("input_resolution", "Input Resolution", "input", None, "resolution"),
        ("input_frame_rate", "Input Frame Rate", "input.rate", "Hz", "rate"),
        ("input_colour_format", "Input Colour Format", "input.colour_format", None, None),
        ("input_bit_depth", "Input Bit Depth", "input.depth", "bit", None),
        ("input_eotf", "Input EOTF", "input.eotf", None, None),
        ("input_dolby_vision", "Dolby Vision Input", "input.dolby_vision", None, None),
        ("input_lldv", "Low Latency Dolby Vision", "input.lldv", None, None),
        ("input_max_cll", "Input MaxCLL", "input.max_cll", "nits", None),
        ("input_max_fall", "Input MaxFALL", "input.max_fall", "nits", None),
        ("output_mode", "Output Mode", "output.mode", None, None),
        ("output_colour_format", "Output Colour Format", "output.colour_format", None, None),
        ("output_bit_depth", "Output Bit Depth", "output.depth", "bit", None),
        ("output_signal", "Output Signal", "output.signal", None, None),
        ("output_colorimetry", "Output Colorimetry", "output.colorimetry", None, None),
        ("processing", "Processing", "processing", None, None),
        ("engine_running", "Engine Running", "engine_running", None, None),
        ("engine_fps", "Engine Frame Rate", "engine.fps", "fps", None),
        ("engine_lost_frames", "Engine Lost Frames", "engine.lost", None, None),
        ("engine_curve_source", "Tone Mapping Curve Source", "engine.curve_source", None, None),
        ("engine_frame_peak", "Frame Peak", "engine.frame_peak_nits", "nits", None),
        ("engine_smoothed_peak", "Smoothed Peak", "engine.smoothed_peak_nits", "nits", None),
        ("engine_source_peak", "Source Peak", "engine.source_peak_nits", "nits", None),
        ("engine_gamut", "Output Gamut", "engine.gamut", None, None),
        ("picture_delay", "Picture Delay", "audio.picture_ms", "ms", None),
        ("audio_delay", "Audio Delay", "audio.delay_ms", "ms", None),
        ("audio_measured_delay", "Measured Audio Delay", "audio.measured_ms", "ms", None),
        ("audio_state", "Audio State", "audio.state", None, None),
        ("audio_format", "Audio Format", "audio.kind", None, None),
        ("audio_sample_rate", "Audio Sample Rate", "audio.rate", "Hz", None),
        ("audio_channels", "Audio Channels", "audio.channels", None, None),
    ]
    sensors = [
        SymphonyVPSensor(
            f"sensor.{config.identifier}.{key}", f"{config.name} {label}",
            device, path, unit, formatter,
        )
        for key, label, path, unit, formatter in definitions
    ]
    _LOG.info("Created %d Symphony VP sensors for %s", len(sensors), config.name)
    return sensors
