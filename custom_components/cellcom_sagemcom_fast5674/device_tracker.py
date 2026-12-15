"""Presence detection: one device tracker per client the router sees."""

from __future__ import annotations

from typing import Any

from homeassistant.components.device_tracker import SourceType
from homeassistant.components.device_tracker.config_entry import ScannerEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import CellcomDetailCoordinator

# A client is shown as away only after this many polls in a row without it.
# One missed poll (router table refresh, DHCP renew, a sleeping phone) is
# not an absence.
MISSED_POLLS = 2


def _mac(h: dict) -> str | None:
    mac = h.get("macaddress") or h.get("macAddress")
    return str(mac).lower() if mac else None


def _active(h: dict) -> bool:
    return str(h.get("active")).lower() in ("true", "1")


def _name(h: dict) -> str | None:
    return (
        h.get("friendlyHostname")
        or h.get("friendlyname")
        or h.get("hostname")
        or h.get("ipaddress")
        or h.get("ipAddress")
        or None
    )


async def async_setup_entry(
    hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback
) -> None:
    main = entry.runtime_data
    details = main.details
    if details is None:
        return

    known: set[str] = set()

    @callback
    def _add_new() -> None:
        new: list[CellcomTracker] = []
        for h in (details.data or {}).get("hosts") or []:
            if not isinstance(h, dict):
                continue
            mac = _mac(h)
            if mac and mac not in known and _active(h):
                known.add(mac)
                new.append(CellcomTracker(main, details, mac, _name(h)))
        if new:
            async_add_entities(new)

    # clients created earlier come back right away, as away until seen
    registry = er.async_get(hass)
    prefix = f"{entry.unique_id or entry.entry_id}_tracker_"
    restored: list[CellcomTracker] = []
    for ent in er.async_entries_for_config_entry(registry, entry.entry_id):
        if ent.domain == "device_tracker" and ent.unique_id.startswith(prefix):
            mac = ent.unique_id[len(prefix):]
            if mac not in known:
                known.add(mac)
                restored.append(CellcomTracker(main, details, mac, ent.original_name))
    if restored:
        async_add_entities(restored)

    _add_new()
    entry.async_on_unload(details.async_add_listener(_add_new))


class CellcomTracker(CoordinatorEntity[CellcomDetailCoordinator], ScannerEntity):
    """A client of the router (Wi-Fi or cable), home while the router sees it."""

    _attr_has_entity_name = False

    def __init__(
        self,
        main,
        details: CellcomDetailCoordinator,
        mac: str,
        name: str | None,
    ) -> None:
        super().__init__(details)
        self._main = main
        self._mac = mac
        self._missed = 0
        self._attr_unique_id = (
            f"{main.config_entry.unique_id or main.config_entry.entry_id}_tracker_{mac}"
        )
        self._attr_name = name or mac
        self._host: dict[str, Any] | None = None
        self._refresh()

    def _refresh(self) -> None:
        host = None
        for h in (self.coordinator.data or {}).get("hosts") or []:
            if isinstance(h, dict) and _mac(h) == self._mac:
                host = h
                break
        if host is not None and _active(host):
            self._missed = 0
            self._host = host
            if _name(host):
                self._attr_name = _name(host)
        elif self.coordinator.last_update_success:
            self._missed += 1

    @callback
    def _handle_coordinator_update(self) -> None:
        self._refresh()
        super()._handle_coordinator_update()

    @property
    def entity_registry_enabled_default(self) -> bool:
        # ScannerEntity disables unknown MACs by default; presence is the point here
        return True

    @property
    def source_type(self) -> SourceType:
        return SourceType.ROUTER

    @property
    def is_connected(self) -> bool:
        return self._missed < MISSED_POLLS

    @property
    def available(self) -> bool:
        # keep the last state while the router is unreachable instead of
        # flipping everybody to away
        return True

    @property
    def _hide(self) -> bool:
        return bool(self._main.opts.get("hide_private"))

    @property
    def mac_address(self) -> str | None:
        return None if self._hide else self._mac

    @property
    def ip_address(self) -> str | None:
        if self._hide or not self._host:
            return None
        return self._host.get("ipaddress") or self._host.get("ipAddress")

    @property
    def hostname(self) -> str | None:
        return self._attr_name

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        h = self._host or {}
        eth = h.get("ethernet") if isinstance(h.get("ethernet"), dict) else {}
        attrs: dict[str, Any] = {}
        if h.get("link"):
            attrs["connection"] = h.get("link")
        if eth.get("port"):
            attrs["port"] = f"LAN{eth.get('port')}"
        return attrs
