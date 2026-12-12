"""Polling coordinator: reads public status endpoints of the router."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import CellcomApi, CellcomAuthError, CellcomError
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class CellcomCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Fetches /api/v1/open and /api/v1/ui/SimpleDeviceInfo."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        api: CellcomApi,
        interval: int,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=interval),
        )
        self.api = api
        self.details: CellcomDetailCoordinator | None = None
        # last speedtest result (filled by the speedtest button)
        self.speedtest: dict[str, Any] = {}

    async def _async_update_data(self) -> dict[str, Any]:
        data: dict[str, Any] = {"open": {}, "info": {}}
        errors: list[str] = []
        try:
            data["open"] = await self.api.get_open()
        except CellcomError as err:
            errors.append(str(err))
        try:
            data["info"] = await self.api.get_device_info()
        except CellcomError as err:
            errors.append(str(err))
        if not data["open"] and not data["info"]:
            raise UpdateFailed("; ".join(errors) or "Router not reachable")
        return data


class CellcomDetailCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Slow poll of pages that need a login (devices, LED, VPN, bridge mode).

    One login + logout per poll, so it runs much less often than the
    public status poll.
    """

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        api: CellcomApi,
        interval: int,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_details",
            update_interval=timedelta(seconds=interval),
        )
        self.api = api

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            return await self.api.get_details()
        except CellcomAuthError as err:
            raise UpdateFailed(f"Router rejected the login: {err}") from err
        except CellcomError as err:
            raise UpdateFailed(str(err)) from err
