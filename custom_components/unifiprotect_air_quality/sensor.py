from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, UnitOfDensity, UnitOfRatio, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import AirQualityConfigEntry
from .coordinator import AirQualityCoordinator


def _measurement(key: str, **kwargs: Any) -> SensorEntityDescription:
    return SensorEntityDescription(key=key, state_class=SensorStateClass.MEASUREMENT, **kwargs)


PM = UnitOfDensity.MICROGRAMS_PER_CUBIC_METER

# Keyed like the readings in the sensor's ``airQuality`` object. Readings missing here get no entity.
DESCRIPTIONS = {
    description.key: description
    for description in (
        _measurement("aqi", device_class=SensorDeviceClass.AQI),
        _measurement("vape", translation_key="vape"),
        _measurement(
            "co2", device_class=SensorDeviceClass.CO2, native_unit_of_measurement=UnitOfRatio.PARTS_PER_MILLION
        ),
        # Unit unknown: a UP Air Quality (firmware 1.0.19) reported 1 in normal room air, so it isn't ppb.
        _measurement("tvoc", translation_key="tvoc"),
        _measurement("voc", translation_key="voc_index"),
        _measurement("nox", translation_key="nox_index"),
        _measurement("pm1p0", device_class=SensorDeviceClass.PM1, native_unit_of_measurement=PM),
        _measurement("pm2p5", device_class=SensorDeviceClass.PM25, native_unit_of_measurement=PM),
        _measurement("pm4p0", device_class=SensorDeviceClass.PM4, native_unit_of_measurement=PM),
        _measurement("pm10p0", device_class=SensorDeviceClass.PM10, native_unit_of_measurement=PM),
        _measurement(
            "temperature",
            device_class=SensorDeviceClass.TEMPERATURE,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        ),
        _measurement("humidity", device_class=SensorDeviceClass.HUMIDITY, native_unit_of_measurement=PERCENTAGE),
    )
}


async def async_setup_entry(
    hass: HomeAssistant, entry: AirQualityConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    # ponytail: sensors adopted later only show up after reloading the integration.
    coordinator = entry.runtime_data
    async_add_entities(
        AirQualitySensor(coordinator=coordinator, sensor_id=sensor_id, description=DESCRIPTIONS[key])
        for sensor_id, sensor in coordinator.data.items()
        for key in sensor["airQuality"]
        if key in DESCRIPTIONS
    )


class AirQualitySensor(CoordinatorEntity[AirQualityCoordinator], SensorEntity):
    _attr_has_entity_name = True

    def __init__(
        self, coordinator: AirQualityCoordinator, sensor_id: str, description: SensorEntityDescription
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._sensor_id = sensor_id
        sensor = coordinator.data[sensor_id]
        self._attr_unique_id = f"{sensor['mac']}_{description.key}"
        # A device belongs to a single config entry since Home Assistant 2026.8, so this is a second device for
        # the sensor next to the one of the UniFi Protect integration. They share the MAC.
        self._attr_device_info = DeviceInfo(
            connections={(CONNECTION_NETWORK_MAC, sensor["mac"])},
            name=sensor.get("name"),
            manufacturer="Ubiquiti",
            model=sensor.get("marketName") or sensor.get("type"),
        )

    @property
    def _reading(self) -> dict[str, Any] | None:
        sensor = self.coordinator.data.get(self._sensor_id)
        return sensor["airQuality"].get(self.entity_description.key) if sensor else None

    @property
    def available(self) -> bool:  # pyright: ignore[reportIncompatibleVariableOverride]
        return super().available and self._reading is not None

    @property
    def native_value(self) -> float | None:  # pyright: ignore[reportIncompatibleVariableOverride]
        return reading.get("value") if (reading := self._reading) else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:  # pyright: ignore[reportIncompatibleVariableOverride]
        # Protect's own rating against the thresholds set in the app, e.g. "neutral".
        return {"status": reading.get("status")} if (reading := self._reading) else None
