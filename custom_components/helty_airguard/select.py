"""Expose all ventilation modes as a selectable list."""

from homeassistant.components.select import SelectEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

MODES = ("off", "speed_1", "speed_2", "speed_3", "speed_4", "boost", "night", "free_cooling")


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([AirGuardModeSelect(entry.runtime_data, entry.entry_id)])


class AirGuardModeSelect(CoordinatorEntity, SelectEntity):
    """Provide direct access to the four speeds and three special modes."""

    _attr_has_entity_name = True
    _attr_translation_key = "ventilation_mode"
    _attr_options = list(MODES)

    def __init__(self, coordinator, entry_id):
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_ventilation_mode"
        self._attr_device_info = coordinator.device_info

    @property
    def current_option(self):
        return MODES[self.coordinator.data.mode]

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.async_set_mode(MODES.index(option))
