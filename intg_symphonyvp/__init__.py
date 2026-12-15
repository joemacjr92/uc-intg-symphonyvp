"""Symphony VP integration for Unfolded Circle Remote."""
import asyncio
import json
import logging
import os
from pathlib import Path

from ucapi import DeviceStates
from ucapi_framework import BaseConfigManager, get_config_path

from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.driver import SymphonyVPDriver
from intg_symphonyvp.setup_flow import SymphonyVPSetupFlow
from intg_symphonyvp.web_control import web_control_server
from intg_symphonyvp.web_control.settings import WebControlSettings

try:
    with (Path(__file__).parent.parent / "driver.json").open(encoding="utf-8") as file:
        __version__ = json.load(file).get("version", "0.0.0")
except (OSError, json.JSONDecodeError):
    __version__ = "0.0.0"

_LOG = logging.getLogger(__name__)


class _TelemetryNoiseFilter(logging.Filter):
    """Drop only repetitive sensor-publication DEBUG records."""

    def filter(self, record: logging.LogRecord) -> bool:
        if record.levelno != logging.DEBUG:
            return True
        message = record.getMessage()
        if record.name == "ucapi.entities" and "attributes updated" in message:
            return False
        if (
            record.name == "ucapi.api"
            and '"msg": "entity_change"' in message
            and '"cat": "ENTITY"' in message
        ):
            return False
        return True


def _configure_logging(level: str) -> None:
    """Configure logging while filtering only repetitive telemetry records."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)-25s | %(message)s",
    )
    # Keep framework DEBUG diagnostics (commands, entities, interactions).
    # Filter only the high-volume sensor updates and their matching Core events.
    telemetry_filter = _TelemetryNoiseFilter()
    for handler in logging.getLogger().handlers:
        handler.addFilter(telemetry_filter)


async def main() -> None:
    """Initialize UC API, restore configured devices, and run indefinitely."""
    level = os.getenv("UC_LOG_LEVEL", "INFO")
    _configure_logging(level)
    driver = SymphonyVPDriver()
    config_path = get_config_path(driver.api.config_dir_path or "")
    web_control_settings = WebControlSettings(config_path)
    try:
        web_control_server.configure_port(web_control_settings.effective_port())
        await web_control_server.start()
    except Exception:
        # The dashboard is optional: never prevent native integration startup.
        _LOG.exception("Unable to start optional Symphony VP Web Control server")
    config_manager = BaseConfigManager(
        config_path, add_handler=driver.on_device_added,
        remove_handler=driver.on_device_removed, config_class=SymphonyVPConfig,
    )
    driver.config_manager = config_manager
    setup_handler = SymphonyVPSetupFlow.create_handler(driver)
    driver_path = Path(__file__).parent.parent / "driver.json"
    await driver.api.init(str(driver_path.resolve()), setup_handler)
    await driver.register_all_device_instances(connect=False)
    count = len(list(config_manager.all()))
    await driver.api.set_device_state(
        DeviceStates.CONNECTED if count else DeviceStates.DISCONNECTED
    )
    _LOG.info("Symphony VP integration started with %d configured device(s)", count)
    try:
        await asyncio.Future()
    finally:
        await web_control_server.stop()
