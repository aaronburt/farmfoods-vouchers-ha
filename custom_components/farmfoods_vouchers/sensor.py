from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import FarmfoodsCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    entry_data = hass.data[DOMAIN][entry.entry_id]
    coordinator: FarmfoodsCoordinator = entry_data["coordinator"]

    sensor = FarmfoodsVouchersSensor(coordinator, entry)
    entry_data["sensor"] = sensor

    async_add_entities([sensor])


class FarmfoodsVouchersSensor(
    CoordinatorEntity[FarmfoodsCoordinator], SensorEntity, RestoreEntity
):
    _attr_icon = "mdi:ticket-percent-outline"

    def __init__(self, coordinator: FarmfoodsCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{DOMAIN}_vouchers_{entry.unique_id}"
        self._attr_name = f"{entry.title} Vouchers"
        self._used_voucher_ids: set[str] = set()

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if last_state := await self.async_get_last_state():
            self._used_voucher_ids = {
                v["id"]
                for v in (last_state.attributes.get("vouchers") or [])
                if v.get("used")
            }

    @callback
    def _handle_coordinator_update(self) -> None:
        if self.coordinator.data:
            self._used_voucher_ids &= {v["id"] for v in self.coordinator.data}
        self.async_write_ha_state()

    @property
    def native_value(self) -> int:
        data = self.coordinator.data or []
        return sum(1 for v in data if v["id"] not in self._used_voucher_ids)

    @property
    def extra_state_attributes(self) -> dict:
        data = self.coordinator.data or []
        vouchers = [{**v, "used": v["id"] in self._used_voucher_ids} for v in data]
        return {
            "vouchers": vouchers,
            "total_vouchers": len(data),
            "unused_vouchers": self.native_value,
        }

    def _resolve_voucher_id(
        self, voucher_id: str | None, code: str | None
    ) -> str | None:
        if voucher_id:
            return voucher_id
        if code:
            return next(
                (v["id"] for v in (self.coordinator.data or []) if v["code"] == code),
                None,
            )
        return None

    @callback
    def _set_voucher_used(
        self, voucher_id: str | None, code: str | None, used: bool
    ) -> bool:
        target_id = self._resolve_voucher_id(voucher_id, code)
        if not target_id or (target_id in self._used_voucher_ids) == used:
            return False
        if used:
            self._used_voucher_ids.add(target_id)
        else:
            self._used_voucher_ids.discard(target_id)
        self.async_write_ha_state()
        return True

    @callback
    def mark_used(
        self, voucher_id: str | None = None, code: str | None = None
    ) -> bool:
        return self._set_voucher_used(voucher_id, code, used=True)

    @callback
    def mark_unused(
        self, voucher_id: str | None = None, code: str | None = None
    ) -> bool:
        return self._set_voucher_used(voucher_id, code, used=False)
