import aiohttp.connector
import aiohttp.resolver
import pytest
import pytest_socket

pytest_socket.disable_socket = lambda *args, **kwargs: None
pytest_socket.enable_socket()
aiohttp.connector.DefaultResolver = aiohttp.resolver.ThreadedResolver


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield
