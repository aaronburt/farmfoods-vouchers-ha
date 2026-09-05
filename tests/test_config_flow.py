from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.farmfoods_vouchers.const import (
    CONF_AUTHORIZE_REQUEST,
    CONF_VOUCHER_URL,
    DOMAIN,
)

VALID_URL = "https://www.farmfoods.co.uk/Vouchers?campaign_id=123&id=456&email_address=user@example.com"
HTML_WITH_VOUCHERS = """
<div id="active_vouchers">
  <div class="well">
    <h3>AB-12-CD-34</h3>
    <h4 style="color:red">£5 off</h4>
    <h4>Valid From: 01/01/2026</h4>
    <h4>Expires: 31/01/2026</h4>
  </div>
</div>
"""


async def test_form_shows_on_user_step(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "user"


async def test_unauthorized_shows_error(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
        data={
            CONF_VOUCHER_URL: VALID_URL,
            CONF_AUTHORIZE_REQUEST: False,
        },
    )
    assert result["type"] == FlowResultType.FORM
    assert result["errors"] == {CONF_AUTHORIZE_REQUEST: "not_authorized"}


async def test_invalid_domain_shows_error(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
        data={
            CONF_VOUCHER_URL: "https://evil.com/Vouchers?campaign_id=1&id=2&email_address=a@b.com",
            CONF_AUTHORIZE_REQUEST: True,
        },
    )
    assert result["type"] == FlowResultType.FORM
    assert result["errors"] == {CONF_VOUCHER_URL: "invalid_url"}


async def test_missing_params_shows_error(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
        data={
            CONF_VOUCHER_URL: "https://www.farmfoods.co.uk/Vouchers?id=2",
            CONF_AUTHORIZE_REQUEST: True,
        },
    )
    assert result["type"] == FlowResultType.FORM
    assert result["errors"] == {CONF_VOUCHER_URL: "invalid_url"}


async def test_successful_config_flow(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(VALID_URL, text=HTML_WITH_VOUCHERS)

    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
        data={
            CONF_VOUCHER_URL: VALID_URL,
            CONF_AUTHORIZE_REQUEST: True,
        },
    )
    assert result["type"] == FlowResultType.CREATE_ENTRY
    assert result["title"] == "Farmfoods (user@example.com)"
    assert result["data"] == {CONF_VOUCHER_URL: VALID_URL}
    assert result["result"].unique_id == "user@example.com"


async def test_already_configured_aborts(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(VALID_URL, text=HTML_WITH_VOUCHERS)

    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id="user@example.com",
        data={CONF_VOUCHER_URL: VALID_URL},
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
        data={
            CONF_VOUCHER_URL: VALID_URL,
            CONF_AUTHORIZE_REQUEST: True,
        },
    )
    assert result["type"] == FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_no_vouchers_parsed_shows_error(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(VALID_URL, text="<div>no vouchers</div>")

    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
        data={
            CONF_VOUCHER_URL: VALID_URL,
            CONF_AUTHORIZE_REQUEST: True,
        },
    )
    assert result["type"] == FlowResultType.FORM
    assert result["errors"] == {CONF_VOUCHER_URL: "invalid_url"}


async def test_cannot_connect_shows_error(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(VALID_URL, exc=Exception("Connection refused"))

    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
        data={
            CONF_VOUCHER_URL: VALID_URL,
            CONF_AUTHORIZE_REQUEST: True,
        },
    )
    assert result["type"] == FlowResultType.FORM
    assert result["errors"] == {CONF_VOUCHER_URL: "cannot_connect"}


