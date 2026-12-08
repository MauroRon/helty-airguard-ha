"""Temperature, humidity and air quality readings from the panel."""

from homeassistant.components.sensor import (
    SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass,
)
from homeassistant.const import PERCENTAGE, UnitOfTemperature
from homeassistant.helpers.update_coordinator import CoordinatorEntity

SENSORS = (
    ("indoor_temperature", SensorDeviceClass.TEMPERATURE, UnitOfTemperature.CELSIUS),
    ("outdoor_temperature", SensorDeviceClass.TEMPERATURE, UnitOfTemperature.CELSIUS),
    ("humidity", SensorDeviceClass.HUMIDITY, PERCENTAGE),
    ("co2", SensorDeviceClass.CO2, "ppm"),
    ("voc", SensorDeviceClass.VOLATILE_ORGANIC_COMPOUNDS_PARTS, "ppb"),
)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(
        AirGuardSensor(entry.runtime_data, entry.entry_id, key, device_class, unit)
        for key, device_class, unit in SENSORS
    )


class AirGuardSensor(CoordinatorEntity, SensorEntity):
    """Expose a measurement when provided by the panel."""

    _attr_has_entity_name = True

    def __init__(self, coordinator, entry_id, key, device_class, unit):
        super().__init__(coordinator)
        self.entity_description = SensorEntityDescription(
            key=key,
            translation_key=key,
            device_class=device_class,
            native_unit_of_measurement=unit,
            state_class=SensorStateClass.MEASUREMENT,
            entity_registry_enabled_default=(
                key not in {"co2", "voc"}
                or (
                    coordinator.data.readings is not None
                    and coordinator.data.readings.co2 is not None
                )
            ),
        )
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_device_info = coordinator.device_info

    @property
    def native_value(self):
        readings = self.coordinator.data.readings
        return None if readings is None else getattr(readings, self.entity_description.key)

    @property
    def available(self):
        return super().available and self.native_value is not None
