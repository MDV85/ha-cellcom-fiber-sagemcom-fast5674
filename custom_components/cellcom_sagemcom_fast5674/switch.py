"""Wi-Fi switches for the Sagemcom FAST5674 router."""

from __future__ import annotations

import asyncio
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import CellcomAuthError, CellcomError
from homeassistant.const import EntityCategory

from .const import VPN_TYPES, WIFI_BANDS
from .entity import CellcomDetailEntity, CellcomEntity

ICONS = {
    "wifi_2_4ghz": "mdi:wifi",
    "wifi_5ghz": "mdi:wifi",
    "guest_2_4ghz": "mdi:wifi-star",
    "guest_5ghz": "mdi:wifi-star",
}


async def async_setup_entry(
    hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    entities: list[SwitchEntity] = [CellcomWifiSwitch(coordinator, key) for key in WIFI_BANDS]
    details = (coordinator.details.data or {}) if coordinator.details else {}
    if details.get("dark_mode") is not None:
        entities.append(CellcomDarkModeSwitch(coordinator))
    if details.get("vpn") is not None:
        entities += [CellcomVpnSwitch(coordinator, key) for key in VPN_TYPES]
    async_add_entities(entities)


async def _call(coro) -> None:
    try:
        await coro
    except CellcomAuthError as err:
        raise HomeAssistantError(
            "Router rejected the login. Check username/password in the integration settings."
        ) from err
    except CellcomError as err:
        raise HomeAssistantError(f"Router error: {err}") from err


class CellcomWifiSwitch(CellcomEntity, SwitchEntity):
    """Turns a Wi-Fi network of the Cellcom router on or off."""

    def __init__(self, coordinator, key: str) -> None:
        super().__init__(coordinator, key, "switch")
        self._open_key, self._band = WIFI_BANDS[key]
        self._attr_icon = ICONS[key]
        self._pending: bool | None = None

    @property
    def _wifi(self) -> dict:
        return self._open.get(self._open_key) or {}

    @property
    def available(self) -> bool:
        return super().available and bool(self._wifi)

    @property
    def is_on(self) -> bool | None:
        if self._pending is not None:
            return self._pending
        status = self._wifi.get("status")
        return None if status is None else status == "Up"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        wifi = self._wifi
        ssid = next((v for k, v in wifi.items() if k.startswith("ssid")), None)
        return {"ssid": ssid}

    async def _set(self, enable: bool) -> None:
        try:
            await self.coordinator.api.set_wifi(self._band, enable)
        except CellcomAuthError as err:
            self.coordinator.config_entry.async_start_reauth(self.hass)
            raise HomeAssistantError(
                "Router rejected the login. Check username/password in the integration settings."
            ) from err
        except CellcomError as err:
            raise HomeAssistantError(f"Router error: {err}") from err
        self._pending = enable
        self.async_write_ha_state()
        # Wi-Fi radios need a few seconds before /open reports the new state
        await asyncio.sleep(5)
        await self.coordinator.async_request_refresh()
        self._pending = None
        self.async_write_ha_state()

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


class _DetailSwitch(CellcomDetailEntity, SwitchEntity):
    """Switch whose state comes from the login poll."""

    def __init__(self, main, key: str) -> None:
        super().__init__(main, key, "switch")
        self._pending: bool | None = None

    def _state(self) -> bool | None:
        raise NotImplementedError

    async def _send(self, enable: bool) -> None:
        raise NotImplementedError

    @property
    def available(self) -> bool:
        return super().available and self._state() is not None

    @property
    def is_on(self) -> bool | None:
        return self._pending if self._pending is not None else self._state()

    async def _set(self, enable: bool) -> None:
        await _call(self._send(enable))
        self._pending = enable
        self.async_write_ha_state()
        await asyncio.sleep(3)
        await self.coordinator.async_refresh()
        self._pending = None
        self.async_write_ha_state()

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


class CellcomDarkModeSwitch(_DetailSwitch):
    """LED dark mode (all router lights off)."""

    _attr_icon = "mdi:led-off"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, main) -> None:
        super().__init__(main, "led_dark_mode")

    def _state(self) -> bool | None:
        return self._details.get("dark_mode")

    async def _send(self, enable: bool) -> None:
        await self.coordinator.api.set_dark_mode(enable)


class CellcomVpnSwitch(_DetailSwitch):
    """Router VPN server. The router runs one type at a time,
    so turning one on switches the other off."""

    _attr_icon = "mdi:vpn"

    def __init__(self, main, key: str) -> None:
        super().__init__(main, key)
        self._type = VPN_TYPES[key]

    def _state(self) -> bool | None:
        vpn = self._details.get("vpn")
        if vpn is None:
            return None
        return bool(vpn.get("enabled")) and vpn.get("type") == self._type

    async def _send(self, enable: bool) -> None:
        await self.coordinator.api.set_vpn(self._type, enable)
