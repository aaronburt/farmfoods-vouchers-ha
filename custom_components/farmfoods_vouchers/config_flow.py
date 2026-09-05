import asyncio
from urllib.parse import parse_qs, urlparse

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.data_entry_flow import AbortFlow
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    CONF_AUTHORIZE_REQUEST,
    CONF_VOUCHER_URL,
    DOMAIN,
    REQUIRED_URL_PARAMS,
)
from .parser import parse_vouchers

STEP_USER_DATA_SCHEMA = vol.Schema({
    vol.Required(CONF_VOUCHER_URL): str,
    vol.Required(CONF_AUTHORIZE_REQUEST, default=False): bool,
})


class FarmfoodsVouchersConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(
        self, user_input: dict | None = None
    ) -> config_entries.FlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            if not user_input.get(CONF_AUTHORIZE_REQUEST):
                errors[CONF_AUTHORIZE_REQUEST] = "not_authorized"

            url = user_input.get(CONF_VOUCHER_URL, "").strip()
            parsed_url = urlparse(url)
            params = parse_qs(parsed_url.query)

            if (
                parsed_url.netloc.lower() not in ("farmfoods.co.uk", "www.farmfoods.co.uk")
                or not REQUIRED_URL_PARAMS.issubset(params.keys())
            ):
                errors[CONF_VOUCHER_URL] = "invalid_url"

            if not errors:
                try:
                    session = async_get_clientsession(self.hass)
                    async with asyncio.timeout(15):
                        async with session.get(url) as response:
                            response.raise_for_status()
                            html = await response.text()

                    if not parse_vouchers(html):
                        errors[CONF_VOUCHER_URL] = "invalid_url"
                    else:
                        email = params["email_address"][0]
                        await self.async_set_unique_id(email)
                        self._abort_if_unique_id_configured()
                        return self.async_create_entry(
                            title=f"Farmfoods ({email})",
                            data={CONF_VOUCHER_URL: url},
                        )
                except AbortFlow:
                    raise
                except Exception:
                    errors[CONF_VOUCHER_URL] = "cannot_connect"

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )
