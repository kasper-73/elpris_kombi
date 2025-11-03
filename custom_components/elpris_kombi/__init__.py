"""Init for Elpris Kombi."""
from homeassistant.helpers.discovery import async_load_platform

DOMAIN = "elpris_kombi"

async def async_setup(hass, config):
    return True

async def async_setup_entry(hass, entry):
    hass.async_create_task(
        async_load_platform(hass, "sensor", DOMAIN, entry.data | entry.options, entry)
    )
    return True

async def async_unload_entry(hass, entry):
    return True
