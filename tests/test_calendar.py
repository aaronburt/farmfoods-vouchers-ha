from datetime import datetime, timezone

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
</div>
"""


async def test_calendar_events(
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

    calendar = hass.states.get("calendar.farmfoods_user_example_com_vouchers")
    assert calendar is not None

    entry_data = hass.data[DOMAIN][entry.entry_id]
    coordinator = entry_data["coordinator"]
    assert coordinator.data is not None
    assert len(coordinator.data) == 1
