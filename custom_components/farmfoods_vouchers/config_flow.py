"""Config flow for Farmfoods Vouchers."""

from typing import Any
from urllib.parse import parse_qs

import voluptuous as vol
from homeassistant import config_entries

from .api import VoucherFetchError, async_fetch_vouchers, parse_voucher_url
from .const import (
    CONF_AUTHORIZE_REQUEST,
    CONF_VOUCHER_URL,
    DOMAIN,
    REQUIRED_URL_PARAMS,
)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_VOUCHER_URL): str,
        vol.Required(CONF_AUTHORIZE_REQUEST, default=False): bool,
    }
)


class FarmfoodsVouchersConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            if not user_input.get(CONF_AUTHORIZE_REQUEST):
                errors[CONF_AUTHORIZE_REQUEST] = "not_authorized"

            url = user_input.get(CONF_VOUCHER_URL, "").strip()
            parsed_url = parse_voucher_url(url)
            params = parse_qs(parsed_url.query) if parsed_url else {}
            if not REQUIRED_URL_PARAMS.issubset(params):
                errors[CONF_VOUCHER_URL] = "invalid_url"

            if parsed_url and not errors:
                try:
                    if not await async_fetch_vouchers(self.hass, parsed_url):
                        errors[CONF_VOUCHER_URL] = "invalid_url"
                except VoucherFetchError:
                    errors[CONF_VOUCHER_URL] = "cannot_connect"

            if not errors:
                email = params["email_address"][0]
                await self.async_set_unique_id(email)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"Farmfoods ({email})",
                    data={CONF_VOUCHER_URL: url},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )
