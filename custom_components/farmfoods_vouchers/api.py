"""Validate Farmfoods voucher links and fetch active vouchers."""

import asyncio
from urllib.parse import ParseResult, urlparse

from aiohttp import ClientResponseError
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import REQUEST_TIMEOUT_SECONDS, VOUCHER_DOMAINS
from .parser import parse_vouchers


class VoucherFetchError(Exception):
    """A voucher request failed without exposing the account URL."""


def parse_voucher_url(url: str) -> ParseResult | None:
    """Return a parsed URL only for a supported Farmfoods domain."""
    try:
        parsed = urlparse(url)
    except ValueError:
        return None
    return parsed if parsed.netloc.lower() in VOUCHER_DOMAINS else None


async def async_fetch_vouchers(hass: HomeAssistant, url: ParseResult) -> list[dict]:
    """Fetch and parse the voucher page using Home Assistant's shared session."""
    try:
        session = async_get_clientsession(hass)
        async with (
            asyncio.timeout(REQUEST_TIMEOUT_SECONDS),
            session.get(url.geturl()) as response,
        ):
            response.raise_for_status()
            html = await response.text()
        return parse_vouchers(html)
    except ClientResponseError as err:
        reason = f"HTTP {err.status}"
    except TimeoutError:
        reason = "Request timed out"
    except Exception as err:  # noqa: BLE001 - any request error may contain the URL
        reason = type(err).__name__

    # Raise outside the handlers so debug tracebacks cannot include the original
    # exception, which may contain a re-encoded or redirected personal URL.
    raise VoucherFetchError(f"Error fetching Farmfoods vouchers: {reason}")
