"""Farmfoods Vouchers integration."""

import voluptuous as vol
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN
from .coordinator import FarmfoodsConfigEntry, FarmfoodsCoordinator

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = [Platform.SENSOR, Platform.CALENDAR]

SERVICE_SCHEMA = vol.Schema(
    vol.All(
        {
            vol.Optional("code"): cv.string,
            vol.Optional("id"): cv.string,
        },
        cv.has_at_least_one_key("code", "id"),
    )
)

SERVICE_USED_STATE = {"mark_used": True, "mark_unused": False}


@callback
def _handle_voucher_service(call: ServiceCall) -> None:
    """Apply the requested usage state to loaded accounts."""
    entry: FarmfoodsConfigEntry
    for entry in call.hass.config_entries.async_loaded_entries(DOMAIN):
        entry.runtime_data.async_set_voucher_used(
            voucher_id=call.data.get("id"),
            code=call.data.get("code"),
            used=SERVICE_USED_STATE[call.service],
        )


async def async_setup_entry(hass: HomeAssistant, entry: FarmfoodsConfigEntry) -> bool:
    coordinator = FarmfoodsCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    for service_name in SERVICE_USED_STATE:
        if not hass.services.has_service(DOMAIN, service_name):
            hass.services.async_register(
                DOMAIN, service_name, _handle_voucher_service, schema=SERVICE_SCHEMA
            )

    return True


async def async_unload_entry(hass: HomeAssistant, entry: FarmfoodsConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok and not hass.config_entries.async_loaded_entries(DOMAIN):
        for service_name in SERVICE_USED_STATE:
            if hass.services.has_service(DOMAIN, service_name):
                hass.services.async_remove(DOMAIN, service_name)

    return unload_ok
