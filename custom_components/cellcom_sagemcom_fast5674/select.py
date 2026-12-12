"""LED brightness select for the Sagemcom FAST5674 router."""

from __future__ import annotations

import asyncio

from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import CellcomAuthError, CellcomError
from .entity import CellcomDetailEntity


def _levels(led: dict | None) -> list[str] | None:
    """Brightness levels the router offers, as strings of percent."""
    if not isinstance(led, dict) or "brightness" not in led:
        return None
    possible = led.get("brightness_possible")
    if isinstance(possible, list) and possible:
        return [f"{int(float(v))}%" for v in possible]
    try:
        count = int(possible)
    except (TypeError, ValueError):
        return None
    if count == 2:
        return ["0%", "100%"]
    if count > 2:
        step = 100 / (count - 1)
        return [f"{round(i * step)}%" for i in range(count)]
    return None


async def async_setup_entry(
    hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    details = (coordinator.details.data or {}) if coordinator.details else {}
    if _levels(details.get("led")):
        async_add_entities([CellcomLedBrightness(coordinator)])


class CellcomLedBrightness(CellcomDetailEntity, SelectEntity):
    """Brightness of the router lights."""

    _attr_icon = "mdi:brightness-6"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, main) -> None:
        super().__init__(main, "led_brightness", "select")
        self._pending: str | None = None

    @property
    def options(self) -> list[str]:
        return _levels(self._details.get("led")) or ["0%", "100%"]

    @property
    def available(self) -> bool:
        return super().available and _levels(self._details.get("led")) is not None

    @property
    def current_option(self) -> str | None:
        if self._pending is not None:
            return self._pending
        led = self._details.get("led") or {}
        try:
            value = f"{int(float(led.get('brightness')))}%"
        except (TypeError, ValueError):
            return None
        return value if value in self.options else None

    async def async_select_option(self, option: str) -> None:
        try:
            await self.coordinator.api.set_led_brightness(int(option.rstrip("%")))
        except CellcomAuthError as err:
            raise HomeAssistantError(
                "Router rejected the login. Check username/password in the integration settings."
            ) from err
        except CellcomError as err:
            raise HomeAssistantError(f"Router error: {err}") from err
        self._pending = option
        self.async_write_ha_state()
        await asyncio.sleep(2)
        await self.coordinator.async_refresh()
        self._pending = None
        self.async_write_ha_state()
