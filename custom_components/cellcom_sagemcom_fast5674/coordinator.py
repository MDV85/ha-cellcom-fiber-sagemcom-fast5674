"""Polling coordinator: reads public status endpoints of the router."""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
import time
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.util import dt as dt_util
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import CellcomApi, CellcomAuthError, CellcomError
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

# A failed poll keeps the last values for this many polls in a row; only after
# that the entities become unavailable. A single missed answer of the router
# (busy, rebooting a service, login refused once) then does not blank the cards.
STALE_POLLS = 3


class _KeepLastMixin:
    """Return the previous data for a few failed polls instead of failing at once."""

    stale_since: datetime | None = None
    _failed_polls: int = 0

    def _poll_ok(self) -> None:
        if self.stale_since is not None:
            _LOGGER.info("Router answers again, values are fresh")
        self.stale_since = None
        self._failed_polls = 0

    def _poll_failed(self, message: str) -> dict[str, Any]:
        """Keep the last data, or raise UpdateFailed once the grace is used up."""
        self._failed_polls += 1
        if self.data and self._failed_polls <= STALE_POLLS:
            if self.stale_since is None:
                self.stale_since = dt_util.utcnow()
                _LOGGER.warning(
                    "%s. Keeping the last values; they become unavailable after %s more failed polls",
                    message,
                    STALE_POLLS - self._failed_polls + 1,
                )
            else:
                _LOGGER.debug("%s (failed poll %s, still showing the last values)", message, self._failed_polls)
            return self.data
        raise UpdateFailed(message)


class CellcomCoordinator(_KeepLastMixin, DataUpdateCoordinator[dict[str, Any]]):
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
        self.opts: dict[str, Any] = dict(entry.options)
        self.details: CellcomDetailCoordinator | None = None
        self.health: Any = None  # CellcomHealth, set in __init__.py
        self.en_names: dict[str, dict[str, str]] = {}
        # last speedtest result (filled by the speedtest button)
        self.speedtest: dict[str, Any] = {}
        # idle / ping / download / upload
        self.speedtest_state: str = "idle"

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
            return self._poll_failed("; ".join(errors) or "Router not reachable")
        self._poll_ok()
        return data


class CellcomDetailCoordinator(_KeepLastMixin, DataUpdateCoordinator[dict[str, Any]]):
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
        self._last_wan: tuple[float, float, float] | None = None  # time, rx, tx
        self._last_lan: dict[str, tuple[float, float, float]] = {}

    def _lan_rates(self, data: dict[str, Any]) -> None:
        """Average throughput (Mbit/s) of every LAN port since the previous poll.

        rx is what the port received from the device, tx what it sent to it.
        """
        data["lan_rate"] = {}
        now = time.monotonic()
        for port in data.get("lan_ports") or []:
            alias = port.get("alias")
            try:
                rx, tx = float(port.get("rx_bytes")), float(port.get("tx_bytes"))
            except (TypeError, ValueError):
                continue
            prev, self._last_lan[alias] = self._last_lan.get(alias), (now, rx, tx)
            if prev is None:
                continue
            dt = now - prev[0]
            if dt <= 0 or rx < prev[1] or tx < prev[2]:  # counter reset
                continue
            data["lan_rate"][alias] = {
                "rx": round((rx - prev[1]) * 8 / dt / 1_000_000, 2),
                "tx": round((tx - prev[2]) * 8 / dt / 1_000_000, 2),
            }

    def _rates(self, data: dict[str, Any]) -> None:
        """Average WAN throughput (Mbit/s) since the previous poll."""
        self._lan_rates(data)
        data["wan_rate"] = None
        stats = data.get("wan_stats") or {}

        def _b(direction: str) -> float | None:
            block = stats.get(direction)
            if isinstance(block, dict):
                block = block.get("bytes")
            try:
                return float(block)
            except (TypeError, ValueError):
                return None

        rx, tx = _b("rx"), _b("tx")
        if rx is None or tx is None:
            return
        now = time.monotonic()
        prev, self._last_wan = self._last_wan, (now, rx, tx)
        if prev is None:
            return
        dt = now - prev[0]
        if dt <= 0 or rx < prev[1] or tx < prev[2]:  # counter reset (reboot)
            return
        data["wan_rate"] = {
            "rx": round((rx - prev[1]) * 8 / dt / 1_000_000, 2),
            "tx": round((tx - prev[2]) * 8 / dt / 1_000_000, 2),
        }

    paused: bool = False

    async def _async_update_data(self) -> dict[str, Any]:
        if self.paused:
            # login polling paused in the options: keep the last values
            return self.data or {}
        try:
            data = await self.api.get_details()
            self._rates(data)
            self._poll_ok()
            return data
        except CellcomAuthError as err:
            # makes Home Assistant ask the user for the new password
            raise ConfigEntryAuthFailed("Router rejected the login") from err
        except CellcomError as err:
            return self._poll_failed(str(err))
