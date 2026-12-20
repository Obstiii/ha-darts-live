import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector

class Flow(config_entries.ConfigFlow, domain="darts_live"):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id("darts_live")
        self._abort_if_unique_id_configured()
        return form(self, "user", user_input, {})

    @staticmethod
    def async_get_options_flow(config_entry):
        return Options()

class Options(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        return form(self, "init", user_input, self.config_entry.options or self.config_entry.data)

def form(flow, step, data, old):
    errors = {}
    if data is not None:
        key = data.get("api_key", "").strip() or old.get("api_key", "")
        if data["mode"] == "Demo" or key:
            return flow.async_create_entry(title="Darts Live", data={**data, "api_key":key})
        errors["base"] = "missing"
    return flow.async_show_form(step_id=step, errors=errors, data_schema=vol.Schema({
        vol.Required("mode", default=old.get("mode","Demo")):vol.In(["Demo","DartsAPI Free","DartsAPI Live"]),
        vol.Optional("api_key"):selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)),
        vol.Optional("competition_id",default=old.get("competition_id","")):str,
        vol.Optional("favorites",default=old.get("favorites","Schindler, Littler")):str,
        vol.Required("interval",default=str(old.get("interval",10))):vol.In(["10","15","30","60"])
    }))

