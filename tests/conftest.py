from collections.abc import Generator
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.unifiprotect_air_quality.const import CONF_PROTECT_ENTRY_ID, DOMAIN, PROTECT_DOMAIN

MAC = "AABBCCDDEEFF"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    return


def air_quality_sensor(**readings: Any) -> dict[str, Any]:
    """A sensor as the private API lists it, trimmed to what the integration reads."""
    return {
        "id": "sensor-1",
        "mac": MAC,
        "name": "Office",
        "type": "UP-AirQuality",
        "marketName": "UP Air Quality",
        "airQuality": {key: {"value": value, "status": "neutral"} for key, value in readings.items()},
    }


# What a UP Air Quality with firmware 1.0.19 reported.
READINGS = {
    "aqi": 22,
    "vape": 0,
    "tvoc": 1,
    "pm1p0": 4.69,
    "pm2p5": 5.19,
    "pm4p0": 5.4,
    "pm10p0": 5.5,
    "humidity": 62.49,
    "temperature": 18.59,
    "voc": 102,
    "nox": 1,
    "co2": 1108,
}

SENSORS = [
    air_quality_sensor(**READINGS, notYetKnown=1),
    {"id": "sensor-2", "mac": "112233445566", "name": "Door", "type": "UFP-SENSE"},
]


@pytest.fixture
def api() -> MagicMock:
    return MagicMock(is_public_only=False, api_request_list=AsyncMock(return_value=SENSORS))


@pytest.fixture
def protect_entry(hass: HomeAssistant, api: MagicMock) -> Generator[MockConfigEntry]:
    """A loaded UniFi Protect entry, without actually setting up Home Assistant's integration."""
    entry = MockConfigEntry(domain=PROTECT_DOMAIN, title="Console")
    entry.add_to_hass(hass)
    entry.mock_state(hass, ConfigEntryState.LOADED)
    entry.runtime_data = SimpleNamespace(api=api)
    yield entry
    # Keeps the teardown from unloading it through the real integration.
    entry.mock_state(hass, ConfigEntryState.NOT_LOADED)


@pytest.fixture
def config_entry(protect_entry: MockConfigEntry) -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        title="Console",
        unique_id=protect_entry.entry_id,
        data={CONF_PROTECT_ENTRY_ID: protect_entry.entry_id},
    )
