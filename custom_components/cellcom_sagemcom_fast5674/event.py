"""Event: a device that the router has never seen before joined the network."""

from __future__ import annotations

from typing import Any

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import CellcomEntity


async def async_setup_entry(
    hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([CellcomNewDeviceEvent(entry.runtime_data)])


class CellcomNewDeviceEvent(CellcomEntity, EventEntity):
    """Fires once for every new client (name, connection, IP and MAC unless hidden)."""

    _attr_event_types = ["new_device"]
    _attr_icon = "mdi:devices"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "new_device", "event")

    @property
    def available(self) -> bool:
        return True

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        health = self.coordinator.health
        self.async_on_remove(health.async_add_new_device_listener(self._fire))

    @callback
    def _fire(self, device: dict[str, Any]) -> None:
        self._trigger_event("new_device", device)
        self.async_write_ha_state()
