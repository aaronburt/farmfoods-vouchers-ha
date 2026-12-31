"""Tests for Farmfoods voucher updates."""

import logging
from datetime import timedelta

import pytest
from aiohttp import ClientResponseError, RequestInfo
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import UpdateFailed
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker
from yarl import URL

from custom_components.farmfoods_vouchers.const import CONF_VOUCHER_URL
from custom_components.farmfoods_vouchers.coordinator import FarmfoodsCoordinator

from . import VALID_URL


async def test_rejects_invalid_stored_domain(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """The periodic refresh also validates the host before sending a request."""
    url = VALID_URL.replace("www.farmfoods.co.uk", "example.com")
    hass.config_entries.async_update_entry(config_entry, data={CONF_VOUCHER_URL: url})
    aioclient_mock.get(url, text="")
    coordinator = FarmfoodsCoordinator(hass, config_entry)
    await coordinator.async_refresh()
    assert isinstance(coordinator.last_exception, UpdateFailed)
    assert aioclient_mock.call_count == 0


async def test_empty_page_on_refresh(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """An account can run out of vouchers after the initial configuration."""
    aioclient_mock.get(VALID_URL, text="<div>no vouchers</div>")
    coordinator = FarmfoodsCoordinator(hass, config_entry)
    await coordinator.async_refresh()
    assert coordinator.last_update_success
    assert coordinator.data == []
    assert timedelta(hours=12) <= coordinator.update_interval <= timedelta(hours=16)


@pytest.mark.parametrize(
    ("failure", "expected"),
    [
        (
            ClientResponseError(
                RequestInfo(URL(VALID_URL), "GET", {}),
                (),
                status=403,
                message=f"Access denied for {VALID_URL}",
            ),
            "403",
        ),
        (TimeoutError(VALID_URL), "timed out"),
        (Exception(VALID_URL.replace("@", "%40")), "Error fetching"),
    ],
)
async def test_refresh_keeps_voucher_url_private(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    caplog: pytest.LogCaptureFixture,
    failure: Exception,
    expected: str,
) -> None:
    """Even a debug traceback must not include a personal URL or query data."""
    aioclient_mock.get(VALID_URL, exc=failure)
    coordinator = FarmfoodsCoordinator(hass, config_entry)

    with caplog.at_level(logging.DEBUG, logger=FarmfoodsCoordinator.__module__):
        await coordinator.async_refresh()

    assert not coordinator.last_update_success
    assert isinstance(coordinator.last_exception, UpdateFailed)
    assert expected in str(coordinator.last_exception)
    assert expected in caplog.text
    for private in ("farmfoods.co.uk", "campaign_id=123", "id=456", "example.com"):
        assert private not in str(coordinator.last_exception)
        assert private not in caplog.text
