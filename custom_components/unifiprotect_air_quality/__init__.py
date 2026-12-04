"""Air-quality readings of UniFi Protect sensors, read from the private API until the public one has them."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .coordinator import AirQualityCoordinator

PLATFORMS = [Platform.SENSOR]

type AirQualityConfigEntry = ConfigEntry[AirQualityCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: AirQualityConfigEntry) -> bool:
    coordinator = AirQualityCoordinator(hass=hass, entry=entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry=entry, platforms=PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: AirQualityConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry=entry, platforms=PLATFORMS)
