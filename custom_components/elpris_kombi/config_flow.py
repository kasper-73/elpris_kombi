import voluptuous as vol
from homeassistant import config_entries
from . import DOMAIN

class ElprisKombiConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title=f"Elpris {user_input['area']}", data=user_input)

        schema = vol.Schema({
            vol.Required("area", default="DK1"): vol.In(["DK1", "DK2"]),
            vol.Required("include_vat", default=False): bool,
            vol.Required("sommer_lav", default=6.46): float,
            vol.Required("sommer_høj", default=9.68): float,
            vol.Required("sommer_spids", default=25.18): float,
            vol.Required("vinter_lav", default=6.46): float,
            vol.Required("vinter_høj", default=19.37): float,
            vol.Required("vinter_spids", default=58.11): float,
            vol.Required("raadigheds_tarif", default=14.52): float,
            vol.Required("infodningstarif", default=0.19): float
        })
        return self.async_show_form(step_id="user", data_schema=schema)

    @staticmethod
    @config_entries.ConfigFlowHandler.async_show_options_flow
    async def async_get_options_flow(config_entry):
        return ElprisKombiOptionsFlow(config_entry)


class ElprisKombiOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry):
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        data = self.config_entry.data | self.config_entry.options
        schema = vol.Schema({
            vol.Required("include_vat", default=data.get("include_vat", False)): bool,
            vol.Required("sommer_lav", default=data.get("sommer_lav", 6.46)): float,
            vol.Required("sommer_høj", default=data.get("sommer_høj", 9.68)): float,
            vol.Required("sommer_spids", default=data.get("sommer_spids", 25.18)): float,
            vol.Required("vinter_lav", default=data.get("vinter_lav", 6.46)): float,
            vol.Required("vinter_høj", default=data.get("vinter_høj", 19.37)): float,
            vol.Required("vinter_spids", default=data.get("vinter_spids", 58.11)): float,
            vol.Required("raadigheds_tarif", default=data.get("raadigheds_tarif", 14.52)): float,
            vol.Required("infodningstarif", default=data.get("infodningstarif", 0.19)): float
        })
        return self.async_show_form(step_id="init", data_schema=schema)
