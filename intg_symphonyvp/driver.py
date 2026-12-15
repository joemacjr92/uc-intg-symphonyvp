"""Unfolded Circle driver registration for Symphony VP."""
from ucapi_framework import BaseIntegrationDriver

from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.device import SymphonyVPDevice
from intg_symphonyvp.sensor import create_sensors
from intg_symphonyvp.remote import create_remote
from intg_symphonyvp.tune import create_tune_entities
from intg_symphonyvp.web_control import web_control_server
from intg_symphonyvp.webview import create_webview


class SymphonyVPDriver(BaseIntegrationDriver[SymphonyVPDevice, SymphonyVPConfig]):
    """Symphony VP integration driver."""

    def __init__(self) -> None:
        super().__init__(
            device_class=SymphonyVPDevice,
            entity_classes=[
                lambda config, device: create_sensors(config, device),
                lambda config, device: create_remote(config, device),
                lambda config, device: create_tune_entities(config, device),
                lambda config, device: create_webview(config, device),
            ],
            driver_id="symphony_vp",
            require_connection_before_registry=True,
        )

    def on_device_removed(self, device_config: SymphonyVPConfig | None) -> None:
        """Unregister dashboard state only when configuration removes a device."""
        if device_config is None:
            removed_devices = tuple(self._device_instances.values())
        else:
            device_id = self.get_device_id(device_config)
            device = self._device_instances.get(device_id)
            removed_devices = (device,) if device is not None else ()

        try:
            super().on_device_removed(device_config)
        finally:
            # The framework schedules device.disconnect() during removal. Capture
            # the instances first, then remove their dashboard routes/subscribers.
            for device in removed_devices:
                web_control_server.unregister_device(device)
