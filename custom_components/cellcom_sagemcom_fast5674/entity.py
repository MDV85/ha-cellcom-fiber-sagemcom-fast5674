"""Base entity for the Sagemcom FAST5674 integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

import json
from pathlib import Path

from .const import CONF_NAMES_LANGUAGE, DEFAULT_MODEL, DOMAIN, MANUFACTURER
from .coordinator import CellcomCoordinator


def load_english_names() -> dict[str, dict[str, str]]:
    """Original English entity names, platform -> translation key -> name.

    Blocking file read: call it in an executor.
    """
    path = Path(__file__).parent / "translations" / "en.json"
    items = json.loads(path.read_text(encoding="utf-8")).get("entity", {})
    return {
        plat: {key: val["name"] for key, val in ents.items() if "name" in val}
        for plat, ents in items.items()
    }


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
        self._platform = platform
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
        self._apply_english()

    def _apply_english(self) -> None:
        """Names in English when the settings ask for it, whatever the system language."""
        if self._main.opts.get(CONF_NAMES_LANGUAGE) != "english":
            return
        names = getattr(self._main, "en_names", None) or {}
        name = names.get(self._platform, {}).get(self._attr_translation_key)
        if not name:
            return
        placeholders = getattr(self, "_attr_translation_placeholders", None) or {}
        self._attr_name = name.format(**placeholders) if placeholders else name

    def __init_subclass__(cls, **kwargs) -> None:
        """Add the 'stale' marker to attributes that a subclass defines itself."""
        super().__init_subclass__(**kwargs)
        prop = cls.__dict__.get("extra_state_attributes")
        if isinstance(prop, property) and prop.fget is not None:
            fget = prop.fget

            def merged(self, _fget=fget):
                attrs = _fget(self)
                stale = self._stale_attrs()
                return {**(attrs or {}), **stale} if stale else attrs

            cls.extra_state_attributes = property(merged)

    def _stale_attrs(self) -> dict:
        since = getattr(self.coordinator, "stale_since", None)
        return {"data_stale_since": since.isoformat()} if since else {}

    @property
    def extra_state_attributes(self) -> dict | None:
        return self._stale_attrs() or None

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
        self._apply_english()

    @property
    def _details(self) -> dict:
        return self.coordinator.data or {}
