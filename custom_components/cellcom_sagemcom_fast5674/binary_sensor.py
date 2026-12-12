"""Binary sensors for the Sagemcom FAST5674 router."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import CellcomDetailEntity, CellcomEntity


def _optical_ok(info: dict, opn: dict) -> bool | None:
    status = (info.get("gpon") or {}).get("status")
    if status is None:
        return None
    return status == "OPERATIONAL"


def _internet_ok(info: dict, opn: dict) -> bool | None:
    wan = opn.get("wan_status")
    ip = (opn.get("wan_ipv4") or info.get("publicIpv4Address") or "").strip()
    if wan is None and not info:
        return None
    if wan is not None:
        return wan == "Up" and ip not in ("", "0.0.0.0")
    return info.get("ipv4Status") == "ENABLED" and ip not in ("", "0.0.0.0")


@dataclass(frozen=True, kw_only=True)
class CellcomBinaryDescription(BinarySensorEntityDescription):
    """Describes a router binary sensor."""

    value_fn: Callable[[dict, dict], bool | None]


BINARY_SENSORS: tuple[CellcomBinaryDescription, ...] = (
    CellcomBinaryDescription(
        key="optical_link",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        value_fn=_optical_ok,
    ),
    CellcomBinaryDescription(
        key="internet",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        value_fn=_internet_ok,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    entities: list[BinarySensorEntity] = [
        CellcomBinarySensor(coordinator, d) for d in BINARY_SENSORS
    ]
    details = (coordinator.details.data or {}) if coordinator.details else {}
    if details.get("bridge_mode") is not None:
        entities.append(CellcomBridgeMode(coordinator))
    if details.get("vpn") is not None:
        entities.append(CellcomVpnClient(coordinator))
    for port in details.get("lan_ports") or []:
        if port.get("alias"):
            entities.append(CellcomLanLink(coordinator, port["alias"]))
    async_add_entities(entities)


class CellcomBinarySensor(CellcomEntity, BinarySensorEntity):
    """A router binary sensor."""

    entity_description: CellcomBinaryDescription

    def __init__(self, coordinator, description: CellcomBinaryDescription) -> None:
        super().__init__(coordinator, description.key, "binary_sensor")
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        return self.entity_description.value_fn(self._info, self._open)


class CellcomBridgeMode(CellcomDetailEntity, BinarySensorEntity):
    """Bridge mode (status only: switching it would cut HA off the router)."""

    _attr_icon = "mdi:bridge"

    def __init__(self, main) -> None:
        super().__init__(main, "bridge_mode", "binary_sensor")

    @property
    def available(self) -> bool:
        return super().available and self._details.get("bridge_mode") is not None

    @property
    def is_on(self) -> bool | None:
        return self._details.get("bridge_mode")


class CellcomVpnClient(CellcomDetailEntity, BinarySensorEntity):
    """A WireGuard client is connected to the router VPN."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_icon = "mdi:vpn"

    def __init__(self, main) -> None:
        super().__init__(main, "vpn_client_connected", "binary_sensor")

    @property
    def is_on(self) -> bool | None:
        vpn = self._details.get("vpn") or {}
        if not vpn.get("enabled"):
            return False
        return self._details.get("vpn_client")


class CellcomLanLink(CellcomDetailEntity, BinarySensorEntity):
    """Something is plugged into this LAN port and the link is up."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_icon = "mdi:ethernet"

    def __init__(self, main, alias: str) -> None:
        super().__init__(main, f"{alias.lower()}_link", "binary_sensor", "lan_link", {"port": alias})
        self._alias = alias

    def _port(self) -> dict | None:
        return next(
            (p for p in self._details.get("lan_ports") or [] if p.get("alias") == self._alias),
            None,
        )

    @property
    def available(self) -> bool:
        return super().available and self._port() is not None

    @property
    def is_on(self) -> bool | None:
        port = self._port()
        if port is None:
            return None
        return str(port.get("status", "")).upper() == "UP"

    @property
    def extra_state_attributes(self) -> dict:
        port = self._port() or {}
        return {"status": port.get("status"), "speed_mbps": port.get("speed")}
