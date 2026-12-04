from unittest.mock import MagicMock

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry
from uiprotect.exceptions import NvrError

from custom_components.unifiprotect_air_quality.const import DOMAIN
from tests.conftest import MAC, READINGS, SENSORS, air_quality_sensor


async def setup(hass: HomeAssistant, config_entry: MockConfigEntry) -> None:
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()


def entity_id(hass: HomeAssistant, key: str) -> str | None:
    return er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{MAC}_{key}")


async def refresh(hass: HomeAssistant, config_entry: MockConfigEntry) -> None:
    await config_entry.runtime_data.async_refresh()
    await hass.async_block_till_done()


async def test_readings(hass: HomeAssistant, config_entry: MockConfigEntry, api: MagicMock):
    await setup(hass, config_entry)
    assert config_entry.state is ConfigEntryState.LOADED
    api.api_request_list.assert_awaited_with("sensors")

    # Every reading the UP Air Quality reports gets an entity.
    for key, value in READINGS.items():
        assert hass.states.get(entity_id(hass, key)).state == str(value)
    co2 = hass.states.get(entity_id(hass, "co2"))
    assert co2.attributes["unit_of_measurement"] == "ppm"
    assert co2.attributes["status"] == "neutral"
    assert co2.name == "Office Carbon dioxide"
    assert hass.states.get(entity_id(hass, "pm2p5")).attributes["unit_of_measurement"] == "μg/m³"
    assert hass.states.get(entity_id(hass, "vape")).name == "Office Vape"
    tvoc = hass.states.get(entity_id(hass, "tvoc"))
    assert (tvoc.name, tvoc.attributes.get("unit_of_measurement")) == ("Office TVOC", None)
    # Unknown readings and sensors without air quality get no entities.
    assert entity_id(hass, "notYetKnown") is None
    assert len(er.async_entries_for_config_entry(er.async_get(hass), config_entry.entry_id)) == len(READINGS)

    device = dr.async_get(hass).async_get(er.async_get(hass).async_get(entity_id(hass, "co2")).device_id)
    assert device.connections == {(dr.CONNECTION_NETWORK_MAC, "aa:bb:cc:dd:ee:ff")}
    assert (device.name, device.model) == ("Office", "UP Air Quality")

    assert await hass.config_entries.async_unload(config_entry.entry_id)
    assert config_entry.state is ConfigEntryState.NOT_LOADED


async def test_protect_not_loaded(hass: HomeAssistant, protect_entry: MockConfigEntry, config_entry: MockConfigEntry):
    protect_entry.mock_state(hass, ConfigEntryState.SETUP_RETRY)
    await setup(hass, config_entry)
    assert config_entry.state is ConfigEntryState.SETUP_RETRY


async def test_protect_without_local_user(hass: HomeAssistant, config_entry: MockConfigEntry, api: MagicMock):
    api.is_public_only = True
    await setup(hass, config_entry)
    assert config_entry.state is ConfigEntryState.SETUP_RETRY
    assert "local user" in config_entry.reason


async def test_protect_error(hass: HomeAssistant, config_entry: MockConfigEntry, api: MagicMock):
    api.api_request_list.side_effect = NvrError("console unreachable")
    await setup(hass, config_entry)
    assert config_entry.state is ConfigEntryState.SETUP_RETRY


async def test_readings_go_unavailable(hass: HomeAssistant, config_entry: MockConfigEntry, api: MagicMock):
    await setup(hass, config_entry)

    api.api_request_list.return_value = [air_quality_sensor(co2=800)]
    await refresh(hass, config_entry)
    assert hass.states.get(entity_id(hass, "co2")).state == "800"
    assert hass.states.get(entity_id(hass, "pm2p5")).state == STATE_UNAVAILABLE

    api.api_request_list.return_value = SENSORS[1:]
    await refresh(hass, config_entry)
    assert hass.states.get(entity_id(hass, "co2")).state == STATE_UNAVAILABLE

    api.api_request_list.return_value = SENSORS
    await refresh(hass, config_entry)
    api.api_request_list.side_effect = NvrError("console unreachable")
    await refresh(hass, config_entry)
    assert hass.states.get(entity_id(hass, "co2")).state == STATE_UNAVAILABLE
