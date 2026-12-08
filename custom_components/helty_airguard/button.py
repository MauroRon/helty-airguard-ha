"""Filter maintenance button for Air Guard panels."""

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import DOMAIN
from .protocol import ProtocolError


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([AirGuardResetFilter(entry.runtime_data, entry.entry_id)])


class AirGuardResetFilter(CoordinatorEntity, ButtonEntity):
    """Reset the filter maintenance counter on request."""

    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_translation_key = "reset_filter"

    def __init__(self, coordinator, entry_id):
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_reset_filter"
        self._attr_device_info = coordinator.device_info

    async def async_press(self) -> None:
        try:
            await self.coordinator.client.reset_filter()
        except (OSError, TimeoutError, ProtocolError) as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="filter_reset_failed"
            ) from err
