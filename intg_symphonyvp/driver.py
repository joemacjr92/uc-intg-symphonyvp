"""Unfolded Circle driver registration for Symphony VP."""
from ucapi_framework import BaseIntegrationDriver

from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.device import SymphonyVPDevice
from intg_symphonyvp.sensor import create_sensors
from intg_symphonyvp.tune import create_tune_entities
from intg_symphonyvp.webview import create_webview


class SymphonyVPDriver(BaseIntegrationDriver[SymphonyVPDevice, SymphonyVPConfig]):
    """Symphony VP integration driver."""

    def __init__(self) -> None:
        super().__init__(
            device_class=SymphonyVPDevice,
            entity_classes=[
                lambda config, device: create_sensors(config, device),
                lambda config, device: create_tune_entities(config, device),
                lambda config, device: create_webview(config, device),
            ],
            driver_id="symphony_vp",
            require_connection_before_registry=True,
        )
