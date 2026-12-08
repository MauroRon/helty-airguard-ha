"""Air Guard ventilation controls."""

import math

from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .protocol import ProtocolError

PRESETS = {"boost": 5, "night": 6, "free_cooling": 7}


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([AirGuardFan(entry.runtime_data, entry.entry_id)])


class AirGuardFan(CoordinatorEntity, FanEntity):
    """Expose the four speeds and three special modes."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_speed_count = 4
    _attr_preset_modes = list(PRESETS)
    _attr_supported_features = (
        FanEntityFeature.SET_SPEED
        | FanEntityFeature.PRESET_MODE
        | FanEntityFeature.TURN_ON
        | FanEntityFeature.TURN_OFF
    )

    def __init__(self, coordinator, entry_id):
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_fan"
        self._attr_device_info = coordinator.device_info
        self._last_mode = coordinator.data.mode or 1

    @property
    def is_on(self):
        return self.coordinator.data.mode != 0

    @property
    def percentage(self):
        mode = self.coordinator.data.mode
        return mode * 25 if mode <= self.speed_count else None

    @property
    def preset_mode(self):
        mode = self.coordinator.data.mode
        return next((preset for preset, value in PRESETS.items() if value == mode), None)

    def _handle_coordinator_update(self):
        if self.coordinator.data.mode:
            self._last_mode = self.coordinator.data.mode
        super()._handle_coordinator_update()

    async def _set_mode(self, mode):
        try:
            await self.coordinator.client.set_mode(mode)
        except (OSError, TimeoutError, ProtocolError) as err:
            raise HomeAssistantError("Comando di ventilazione non confermato") from err
        if mode:
            self._last_mode = mode
        await self.coordinator.async_request_refresh()

    async def async_turn_on(self, percentage=None, preset_mode=None, **kwargs):
        if preset_mode is not None:
            await self.async_set_preset_mode(preset_mode)
        elif percentage is not None:
            await self.async_set_percentage(percentage)
        elif not self.is_on:
            await self._set_mode(self._last_mode)

    async def async_turn_off(self, **kwargs):
        await self._set_mode(0)

    async def async_set_percentage(self, percentage):
        await self._set_mode(math.ceil(percentage / 25))

    async def async_set_preset_mode(self, preset_mode):
        if preset_mode not in PRESETS:
            raise HomeAssistantError("Modalità di ventilazione sconosciuta")
        await self._set_mode(PRESETS[preset_mode])
