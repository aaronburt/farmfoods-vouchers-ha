from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.farmfoods_vouchers.const import CONF_VOUCHER_URL, DOMAIN

VALID_URL = "https://www.farmfoods.co.uk/Vouchers?campaign_id=123&id=456&email_address=user@example.com"
HTML_WITH_VOUCHERS = """
<div id="active_vouchers">
  <div class="well">
    <h3>AB-12-CD-34</h3>
    <h4 style="color:red">£5 off</h4>
    <h4>Valid From: 01/01/2026</h4>
    <h4>Expires: 31/01/2026</h4>
  </div>
  <div class="well">
    <h3>EF-56-GH-78</h3>
    <h4 style="color:red">£2.50 off</h4>
    <h4>Valid From: 01/01/2026</h4>
    <h4>Expires: 31/01/2026</h4>
  </div>
</div>
"""


async def test_sensor_state_and_services(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(VALID_URL, text=HTML_WITH_VOUCHERS)

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Farmfoods (user@example.com)",
        unique_id="user@example.com",
        data={CONF_VOUCHER_URL: VALID_URL},
    )
    entry.add_to_hass(hass)

    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    sensor = hass.states.get("sensor.farmfoods_user_example_com_vouchers")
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

    sensor = hass.states.get("sensor.farmfoods_user_example_com_vouchers")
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

    sensor = hass.states.get("sensor.farmfoods_user_example_com_vouchers")
    assert sensor.state == "2"
    assert sensor.attributes["unused_vouchers"] == 2

    await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.entry_id not in hass.data.get(DOMAIN, {})
