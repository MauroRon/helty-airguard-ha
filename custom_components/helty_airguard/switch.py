"""Expose the panel's sensor and LED switches."""

from homeassistant.components.switch import SwitchEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import DOMAIN
from .protocol import ProtocolError


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    async_add_entities([
        AirGuardSwitch(coordinator, entry.entry_id, "sensors_enabled", coordinator.client.set_sensors),
        AirGuardSwitch(coordinator, entry.entry_id, "panel_led", coordinator.client.set_panel_led),
    ])


class AirGuardSwitch(CoordinatorEntity, SwitchEntity):
    """Report the setting from panel status and send changes on demand."""

    _attr_has_entity_name = True

    def __init__(self, coordinator, entry_id, key, setter):
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = coordinator.device_info
        self._setter = setter

    @property
    def is_on(self):
        return getattr(self.coordinator.data, self.translation_key)

    async def _async_set(self, enabled: bool) -> None:
        try:
            await self._setter(enabled)
        except (OSError, TimeoutError, ProtocolError) as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="setting_failed"
            ) from err
        await self.coordinator.async_request_refresh()

    async def async_turn_on(self, **kwargs) -> None:
        await self._async_set(True)

    async def async_turn_off(self, **kwargs) -> None:
        await self._async_set(False)
