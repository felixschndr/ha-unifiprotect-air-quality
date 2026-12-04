"""Pick the UniFi Protect entry whose sensors to read. Its connection is reused, so there is nothing else to enter."""

from typing import Any

import probatio
from homeassistant.config_entries import ConfigEntryState, ConfigFlow, ConfigFlowResult
from homeassistant.helpers.selector import SelectOptionDict, SelectSelector, SelectSelectorConfig

from .const import CONF_PROTECT_ENTRY_ID, DOMAIN, PROTECT_DOMAIN


class AirQualityConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            entry_id = user_input[CONF_PROTECT_ENTRY_ID]
            await self.async_set_unique_id(entry_id)
            self._abort_if_unique_id_configured()
            protect = self.hass.config_entries.async_get_entry(entry_id)
            if protect is None or protect.state is not ConfigEntryState.LOADED:
                errors["base"] = "not_loaded"
            elif protect.runtime_data.api.is_public_only:
                errors["base"] = "public_only"
            else:
                return self.async_create_entry(title=protect.title, data={CONF_PROTECT_ENTRY_ID: entry_id})

        options = [
            SelectOptionDict(value=entry.entry_id, label=entry.title)
            for entry in self.hass.config_entries.async_entries(PROTECT_DOMAIN)
        ]
        if not options:
            return self.async_abort(reason="no_protect")
        return self.async_show_form(
            step_id="user",
            data_schema=probatio.Schema(
                {probatio.Required(CONF_PROTECT_ENTRY_ID): SelectSelector(SelectSelectorConfig(options=options))}
            ),
            errors=errors,
        )
