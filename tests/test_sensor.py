from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.farmfoods_vouchers.const import CONF_VOUCHER_URL, DOMAIN

from . import HTML_WITH_VOUCHERS, SENSOR, VALID_URL


async def test_sensor_state_and_services(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    aioclient_mock.get(VALID_URL, text=HTML_WITH_VOUCHERS)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    sensor = hass.states.get(SENSOR)
    assert sensor is not None
    assert sensor.state == "2"
    assert sensor.attributes["total_vouchers"] == 2
    assert sensor.attributes["unused_vouchers"] == 2

    await hass.services.async_call(
        DOMAIN,
        "mark_used",
        {"code": "AB-12-CD-34"},
        blocking=True,
    )

    sensor = hass.states.get(SENSOR)
    assert sensor.state == "1"
    assert sensor.attributes["unused_vouchers"] == 1

    first_voucher = next(
        v for v in sensor.attributes["vouchers"] if v["code"] == "AB-12-CD-34"
    )
    assert first_voucher["used"] is True

    await hass.services.async_call(
        DOMAIN,
        "mark_unused",
        {"code": "AB-12-CD-34"},
        blocking=True,
    )

    sensor = hass.states.get(SENSOR)
    assert sensor.state == "2"
    assert sensor.attributes["unused_vouchers"] == 2

    assert await hass.config_entries.async_unload(config_entry.entry_id)
    await hass.async_block_till_done()
    assert not hass.services.has_service(DOMAIN, "mark_used")
    assert not hass.services.has_service(DOMAIN, "mark_unused")


async def test_services_with_multiple_accounts(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Only matching vouchers change and services survive a partial unload."""
    aioclient_mock.get(VALID_URL, text=HTML_WITH_VOUCHERS)
    assert await hass.config_entries.async_setup(config_entry.entry_id)

    other_url = VALID_URL.replace("user@", "other@")
    other_entry = MockConfigEntry(
        domain=DOMAIN,
        title="Farmfoods (other@example.com)",
        unique_id="other@example.com",
        data={CONF_VOUCHER_URL: other_url},
    )
    other_entry.add_to_hass(hass)
    other_sensor = "sensor.farmfoods_other_example_com_vouchers"
    aioclient_mock.get(other_url, text=HTML_WITH_VOUCHERS.replace("AB-12", "XY-34"))
    assert await hass.config_entries.async_setup(other_entry.entry_id)
    await hass.async_block_till_done()

    await hass.services.async_call(
        DOMAIN, "mark_used", {"code": "AB-12-CD-34"}, blocking=True
    )
    assert hass.states.get(SENSOR).state == "1"
    assert hass.states.get(other_sensor).state == "2"

    assert await hass.config_entries.async_unload(config_entry.entry_id)
    await hass.services.async_call(
        DOMAIN, "mark_used", {"code": "XY-34-CD-34"}, blocking=True
    )
    assert hass.states.get(other_sensor).state == "1"
    assert await hass.config_entries.async_unload(other_entry.entry_id)
    assert not hass.services.has_service(DOMAIN, "mark_used")
    assert not hass.services.has_service(DOMAIN, "mark_unused")
