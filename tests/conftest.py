import aiohttp.connector
import aiohttp.resolver
import pytest
import pytest_socket
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.farmfoods_vouchers.const import CONF_VOUCHER_URL, DOMAIN

from . import VALID_URL

pytest_socket.disable_socket = lambda *args, **kwargs: None
pytest_socket.enable_socket()
aiohttp.connector.DefaultResolver = aiohttp.resolver.ThreadedResolver


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


@pytest.fixture
def config_entry(hass: HomeAssistant) -> MockConfigEntry:
    """Add a Farmfoods account without loading the integration."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Farmfoods (user@example.com)",
        unique_id="user@example.com",
        data={CONF_VOUCHER_URL: VALID_URL},
    )
    entry.add_to_hass(hass)
    return entry
