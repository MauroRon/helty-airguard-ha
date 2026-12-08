"""Home Assistant integration for Air Guard panels."""

import logging
from dataclasses import replace
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .protocol import AirGuardClient, PanelState, ProtocolError

DOMAIN = "helty_airguard"
PLATFORMS = [Platform.BUTTON, Platform.FAN, Platform.SELECT, Platform.SENSOR, Platform.SWITCH]


class AirGuardCoordinator(DataUpdateCoordinator[PanelState]):
    """Share a panel snapshot across entities."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            logging.getLogger(__name__),
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=30),
        )
        self.client = AirGuardClient(entry.data[CONF_HOST], entry.data[CONF_PORT])
        self.device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            manufacturer="Helty",
            name=entry.title,
        )

    async def async_set_mode(self, mode: int) -> None:
        try:
            await self.client.set_mode(mode)
        except (OSError, TimeoutError, ProtocolError) as err:
            raise HomeAssistantError("Comando di ventilazione non confermato") from err
        # The panel acknowledged the mode. Publish it before the next sensor poll.
        self.async_set_updated_data(replace(self.data, mode=mode))

    async def _async_update_data(self) -> PanelState:
        try:
            return await self.client.get_state()
        except (OSError, TimeoutError, ProtocolError) as err:
            raise UpdateFailed(str(err)) from err


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = AirGuardCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
