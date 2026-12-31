import pytest
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.farmfoods_vouchers.const import (
    CONF_AUTHORIZE_REQUEST,
    CONF_VOUCHER_URL,
    DOMAIN,
)

from . import HTML_WITH_VOUCHERS, VALID_URL


async def test_form_shows_on_user_step(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "user"


async def test_unauthorized_shows_error(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(VALID_URL, text=HTML_WITH_VOUCHERS)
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
    assert aioclient_mock.call_count == 0


@pytest.mark.parametrize(
    "url",
    [
        VALID_URL.replace("www.farmfoods.co.uk", "example.com"),
        "https://www.farmfoods.co.uk/Vouchers?id=2",
        "https://[invalid/Vouchers",
    ],
)
async def test_invalid_url_shows_error(hass: HomeAssistant, url: str) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
        data={
            CONF_VOUCHER_URL: url,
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


@pytest.mark.usefixtures("config_entry")
async def test_already_configured_aborts(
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
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    caplog: pytest.LogCaptureFixture,
) -> None:
    aioclient_mock.get(VALID_URL, exc=Exception(f"Connection refused: {VALID_URL}"))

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
    assert "campaign_id=123" not in caplog.text
