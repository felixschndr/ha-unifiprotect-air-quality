from unittest.mock import MagicMock, patch

from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.unifiprotect_air_quality.const import CONF_PROTECT_ENTRY_ID, DOMAIN


async def start(hass: HomeAssistant) -> dict:
    return await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})


async def pick(hass: HomeAssistant, flow_id: str, protect_entry: MockConfigEntry) -> dict:
    with patch("custom_components.unifiprotect_air_quality.async_setup_entry", return_value=True):
        return await hass.config_entries.flow.async_configure(
            flow_id, user_input={CONF_PROTECT_ENTRY_ID: protect_entry.entry_id}
        )


async def test_create_entry(hass: HomeAssistant, protect_entry: MockConfigEntry):
    result = await start(hass)
    assert result["type"] is FlowResultType.FORM
    options = result["data_schema"].schema[CONF_PROTECT_ENTRY_ID].config["options"]
    assert options == [{"value": protect_entry.entry_id, "label": "Console"}]

    result = await pick(hass, result["flow_id"], protect_entry)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Console"
    assert result["data"] == {CONF_PROTECT_ENTRY_ID: protect_entry.entry_id}
    assert result["result"].unique_id == protect_entry.entry_id


async def test_no_protect(hass: HomeAssistant):
    result = await start(hass)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "no_protect"


async def test_protect_not_loaded(hass: HomeAssistant, protect_entry: MockConfigEntry):
    protect_entry.mock_state(hass, ConfigEntryState.SETUP_ERROR)
    result = await pick(hass, (await start(hass))["flow_id"], protect_entry)
    assert result["errors"] == {"base": "not_loaded"}


async def test_protect_without_local_user(hass: HomeAssistant, protect_entry: MockConfigEntry, api: MagicMock):
    api.is_public_only = True
    result = await pick(hass, (await start(hass))["flow_id"], protect_entry)
    assert result["errors"] == {"base": "public_only"}


async def test_already_configured(hass: HomeAssistant, protect_entry: MockConfigEntry, config_entry: MockConfigEntry):
    config_entry.add_to_hass(hass)
    result = await pick(hass, (await start(hass))["flow_id"], protect_entry)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"
