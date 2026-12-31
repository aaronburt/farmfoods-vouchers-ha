"""Tests for Farmfoods calendar events."""

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.farmfoods_vouchers.const import DOMAIN

from . import HTML_WITH_VOUCHERS, SENSOR, VALID_URL

CALENDAR = "calendar.farmfoods_user_example_com_vouchers"


async def test_calendar_events(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Calendar events reflect usage and include the full expiry day."""
    aioclient_mock.get(VALID_URL, text=HTML_WITH_VOUCHERS)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    calendar = hass.states.get(CALENDAR)
    assert calendar.attributes["message"] == "Farmfoods: £5 off"
    assert calendar.attributes["all_day"] is True
    assert "Used: No" in calendar.attributes["description"]

    voucher_id = hass.states.get(SENSOR).attributes["vouchers"][0]["id"]
    await hass.services.async_call(
        DOMAIN, "mark_used", {"id": voucher_id}, blocking=True
    )
    assert hass.states.get(SENSOR).state == "1"
    assert hass.states.get(CALENDAR).attributes["message"] == "[Used] Farmfoods: £5 off"

    result = await hass.services.async_call(
        "calendar",
        "get_events",
        {
            "entity_id": CALENDAR,
            "start_date_time": "2026-01-31 00:00:00",
            "end_date_time": "2026-02-01 00:00:00",
        },
        blocking=True,
        return_response=True,
    )
    (event,) = result[CALENDAR]["events"]
    assert event["start"] == "2026-01-01"
    assert event["end"] == "2026-02-01"
    assert event["summary"] == "[Used] Farmfoods: £5 off"
    assert "Used: Yes" in event["description"]

    await hass.services.async_call(
        DOMAIN, "mark_unused", {"id": voucher_id}, blocking=True
    )
    assert hass.states.get(CALENDAR).attributes["message"] == "Farmfoods: £5 off"
    assert hass.states.get(SENSOR).state == "2"
    assert aioclient_mock.call_count == 1


async def test_usage_restored_after_reload(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Restore the same used flag for the sensor and calendar on reload."""
    aioclient_mock.get(VALID_URL, text=HTML_WITH_VOUCHERS)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    await hass.services.async_call(
        DOMAIN, "mark_used", {"code": "AB-12-CD-34"}, blocking=True
    )

    assert await hass.config_entries.async_reload(config_entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(SENSOR).state == "1"
    assert hass.states.get(SENSOR).attributes["vouchers"][0]["used"] is True
    assert hass.states.get(CALENDAR).attributes["message"] == "[Used] Farmfoods: £5 off"
