"""Coordinate Farmfoods updates and voucher usage for one account."""

import logging
import random
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import VoucherFetchError, async_fetch_vouchers, parse_voucher_url
from .const import (
    CONF_VOUCHER_URL,
    DOMAIN,
    MAX_UPDATE_INTERVAL_SECONDS,
    MIN_UPDATE_INTERVAL_SECONDS,
)

_LOGGER = logging.getLogger(__name__)

type FarmfoodsConfigEntry = ConfigEntry[FarmfoodsCoordinator]


def _random_update_interval() -> timedelta:
    return timedelta(
        seconds=random.randint(MIN_UPDATE_INTERVAL_SECONDS, MAX_UPDATE_INTERVAL_SECONDS)
    )


class FarmfoodsCoordinator(DataUpdateCoordinator[list[dict]]):
    """Share active vouchers and their local used state between entities."""

    config_entry: FarmfoodsConfigEntry

    def __init__(self, hass: HomeAssistant, entry: FarmfoodsConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            config_entry=entry,
            update_interval=_random_update_interval(),
        )
        self._used_voucher_ids: set[str] = set()

    async def _async_update_data(self) -> list[dict]:
        self.update_interval = _random_update_interval()
        url = parse_voucher_url(self.config_entry.data[CONF_VOUCHER_URL])
        if url is None:
            raise UpdateFailed("Invalid voucher URL domain")

        try:
            vouchers = await async_fetch_vouchers(self.hass, url)
        except VoucherFetchError as err:
            raise UpdateFailed(str(err)) from err

        if vouchers:
            self._used_voucher_ids.intersection_update(v["id"] for v in vouchers)
        return vouchers

    def is_used(self, voucher_id: str) -> bool:
        """Return whether a voucher has been marked as used."""
        return voucher_id in self._used_voucher_ids

    @callback
    def async_restore_used_ids(self, used_ids: set[str]) -> None:
        """Restore usage from the sensor, including for an already loaded calendar."""
        self._used_voucher_ids = used_ids
        self.async_update_listeners()

    @callback
    def async_set_voucher_used(
        self, *, voucher_id: str | None, code: str | None, used: bool
    ) -> None:
        """Apply a usage change by ID or code without polling the website."""
        if not voucher_id and code:
            voucher_id = next((v["id"] for v in self.data if v["code"] == code), None)
        if not voucher_id or self.is_used(voucher_id) == used:
            return

        if used:
            self._used_voucher_ids.add(voucher_id)
        else:
            self._used_voucher_ids.discard(voucher_id)
        self.async_update_listeners()
