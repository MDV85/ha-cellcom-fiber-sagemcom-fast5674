"""Buttons for the Sagemcom FAST5674 router: reboot and speedtest."""

from __future__ import annotations

from homeassistant.components.button import ButtonDeviceClass, ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import CellcomAuthError, CellcomError
from .entity import CellcomEntity


async def async_setup_entry(
    hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    async_add_entities([CellcomRebootButton(coordinator), CellcomSpeedtestButton(coordinator)])


def _wrap(err: Exception) -> HomeAssistantError:
    if isinstance(err, CellcomAuthError):
        return HomeAssistantError(
            "Router rejected the login. Check username/password in the integration settings."
        )
    return HomeAssistantError(f"Router error: {err}")


class CellcomRebootButton(CellcomEntity, ButtonEntity):
    """Restart the router (internet is down for about 2-3 minutes)."""

    _attr_device_class = ButtonDeviceClass.RESTART
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "reboot", "button")

    async def async_press(self) -> None:
        try:
            await self.coordinator.api.reboot()
        except CellcomError as err:
            if isinstance(err, CellcomAuthError):
                self.coordinator.config_entry.async_start_reauth(self.hass)
            raise _wrap(err) from err


class CellcomSpeedtestButton(CellcomEntity, ButtonEntity):
    """Run the tests built into the router: ping, download, upload."""

    _attr_icon = "mdi:speedometer"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "speedtest", "button")

    async def async_press(self) -> None:
        try:
            await self.coordinator.health.async_run_speedtest()
        except CellcomError as err:
            if isinstance(err, CellcomAuthError):
                self.coordinator.config_entry.async_start_reauth(self.hass)
            raise _wrap(err) from err
