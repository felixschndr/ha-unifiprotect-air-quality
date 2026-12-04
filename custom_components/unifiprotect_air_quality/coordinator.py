import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from uiprotect.exceptions import UnifiProtectError

from .const import CONF_PROTECT_ENTRY_ID, DOMAIN, POLL_INTERVAL

_LOGGER = logging.getLogger(__name__)


class AirQualityCoordinator(DataUpdateCoordinator[dict[str, dict[str, Any]]]):
    """Sensors that report air quality, by id, as the private Protect API returns them."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass=hass,
            logger=_LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=POLL_INTERVAL,
            always_update=False,
        )
        self.protect_entry_id: str = entry.data[CONF_PROTECT_ENTRY_ID]

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        # Looked up on every poll: reloading UniFi Protect replaces its API client.
        protect = self.hass.config_entries.async_get_entry(self.protect_entry_id)
        if protect is None or protect.state is not ConfigEntryState.LOADED:
            raise UpdateFailed("The UniFi Protect integration is not loaded")
        api = protect.runtime_data.api
        if api.is_public_only:
            raise UpdateFailed(
                "UniFi Protect is set up with an API key only. Add a local user to it, the readings need the private API"
            )
        try:
            sensors = await api.api_request_list("sensors")
        except UnifiProtectError as err:
            raise UpdateFailed(str(err)) from err
        return {sensor["id"]: sensor for sensor in sensors if isinstance(sensor.get("airQuality"), dict)}
