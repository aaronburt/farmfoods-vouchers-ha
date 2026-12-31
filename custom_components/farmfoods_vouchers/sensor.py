"""Farmfoods voucher sensor."""

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import FarmfoodsConfigEntry, FarmfoodsCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FarmfoodsConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([FarmfoodsVouchersSensor(entry)])


class FarmfoodsVouchersSensor(
    CoordinatorEntity[FarmfoodsCoordinator], SensorEntity, RestoreEntity
):
    """Report unused vouchers and persist local usage across restarts."""

    _attr_icon = "mdi:ticket-percent-outline"

    def __init__(self, entry: FarmfoodsConfigEntry) -> None:
        super().__init__(entry.runtime_data)
        self._attr_unique_id = f"{DOMAIN}_vouchers_{entry.unique_id}"
        self._attr_name = f"{entry.title} Vouchers"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if last_state := await self.async_get_last_state():
            self.coordinator.async_restore_used_ids(
                {
                    v["id"]
                    for v in (last_state.attributes.get("vouchers") or [])
                    if v.get("used")
                }
            )

    @property
    def native_value(self) -> int:
        return sum(
            1 for v in self.coordinator.data if not self.coordinator.is_used(v["id"])
        )

    @property
    def extra_state_attributes(self) -> dict:
        vouchers = [
            {**v, "used": self.coordinator.is_used(v["id"])}
            for v in self.coordinator.data
        ]
        return {
            "vouchers": vouchers,
            "total_vouchers": len(vouchers),
            "unused_vouchers": self.native_value,
        }
