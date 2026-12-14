"""Unfolded Circle Web View entity for the embedded telemetry dashboard."""
import logging

from ucapi import EntityTypes, webview
from ucapi_framework import WebViewEntity, create_entity_id

from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.device import SymphonyVPDevice
from intg_symphonyvp.web_control import web_control_server, webview_base_url

_LOG = logging.getLogger(__name__)


class SymphonyVPWebView(WebViewEntity):
    """Open the dashboard for one configured Symphony VP processor."""

    def __init__(self, config: SymphonyVPConfig, device: SymphonyVPDevice, base_url: str) -> None:
        super().__init__(
            create_entity_id(EntityTypes.WEBVIEW, config.identifier),
            {"en": f"{config.name} Live Dashboard"},
            options={
                webview.Options.URL: (
                    f"{base_url}/{config.identifier}/"
                ),
                webview.Options.USER_AGENT: webview.UserAgent.DEFAULT,
                webview.Options.ZOOM: 100,
                webview.Options.BACKGROUND_COLOR: "#101317",
                webview.Options.SHOW_NAVIGATION: False,
                webview.Options.RELOAD_INTERVAL: 0,
                webview.Options.DEVICE_API: True,
            },
            icon="uc:chart-line",
            description={"en": "Live Symphony VP tone-mapping and processing telemetry."},
        )


def create_webview(config: SymphonyVPConfig, device: SymphonyVPDevice) -> list[WebViewEntity]:
    """Only advertise the Web View when its server and optional URL are valid."""
    if not web_control_server.is_running:
        return []
    try:
        base_url = webview_base_url(config.host, port=web_control_server.port)
    except ValueError as err:
        _LOG.warning(
            "Skipping Symphony VP Web View for %s because its optional URL configuration is invalid: %s",
            config.identifier,
            err,
        )
        return []
    return [SymphonyVPWebView(config, device, base_url)]
