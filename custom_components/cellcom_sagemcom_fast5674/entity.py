"""Base entity for the Sagemcom FAST5674 integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DEFAULT_MODEL, DOMAIN, MANUFACTURER
from .coordinator import CellcomCoordinator


class CellcomEntity(CoordinatorEntity[CellcomCoordinator]):
    """Common device info and naming."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator,
        key: str,
        platform: str,
        main: CellcomCoordinator | None = None,
    ) -> None:
        super().__init__(coordinator)
        self._main = main or coordinator
        entry = coordinator.config_entry
        self._key = key
        self._attr_unique_id = f"{entry.unique_id or entry.entry_id}_{key}"
        self._attr_translation_key = key
        self.entity_id = f"{platform}.{DOMAIN}_{key}"
        info = self._main.data.get("info", {}) if self._main.data else {}
        opn = self._main.data.get("open", {}) if self._main.data else {}
        host = entry.data.get("host")
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id or entry.entry_id)},
            name="Sagemcom F@st 5674",
            manufacturer=MANUFACTURER,
            model=info.get("productClass") or DEFAULT_MODEL,
            sw_version=info.get("softwareVersion") or opn.get("firmware"),
            hw_version=info.get("hardwareVersion"),
            serial_number=info.get("serialNumber") or opn.get("serial"),
            configuration_url=f"http://{host}" if host else None,
        )

    @property
    def _open(self) -> dict:
        return (self.coordinator.data or {}).get("open") or {}

    @property
    def _info(self) -> dict:
        return (self.coordinator.data or {}).get("info") or {}


class CellcomDetailEntity(CellcomEntity):
    """Entity fed by the slow (login) poll."""

    def __init__(
        self,
        main: CellcomCoordinator,
        key: str,
        platform: str,
        translation_key: str | None = None,
        placeholders: dict[str, str] | None = None,
    ) -> None:
        super().__init__(main.details, key, platform, main=main)
        if translation_key:
            self._attr_translation_key = translation_key
        if placeholders:
            self._attr_translation_placeholders = placeholders

    @property
    def _details(self) -> dict:
        return self.coordinator.data or {}
