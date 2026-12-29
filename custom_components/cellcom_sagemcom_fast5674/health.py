"""History and automation that live next to the router data.

Internet outages, optical trend, speed test history and schedule,
new-device detection, the internet watchdog and timed guest Wi-Fi.
State that must survive a restart is kept in a small Store file.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from functools import partial
import logging
import time
from typing import Any

from homeassistant.components import persistent_notification
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later, async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .api import CellcomAuthError, CellcomError
from .binary_sensor import _internet_ok, _optical_ok
from .const import (
    CONF_SPEEDTEST_EVERY,
    CONF_WATCHDOG,
    DOMAIN,
    WATCHDOG_COOLDOWN,
    WIFI_BANDS,
)
from .sensor import _host_entry, _quality, _rx_dbm, _thresholds

_LOGGER = logging.getLogger(__name__)

DAY = 86400
OUTAGE_KEEP = 35 * DAY
MIN_OUTAGE = 20  # shorter blips are polling noise
RX_STEP = 600
RX_KEEP = 36 * 3600
RX_DROP_DB = 3.0  # drop over 24 h that raises a repair
SPEED_KEEP = 30 * DAY

# band of the action -> band of the router API
GUEST_BANDS = {"2.4": WIFI_BANDS["guest_2_4ghz"][1], "5": WIFI_BANDS["guest_5ghz"][1]}
WIFI_SETTLE = 5  # the radios need a few seconds before /open reports the new state


def _mac(h: dict) -> str | None:
    mac = h.get("macaddress") or h.get("macAddress")
    return str(mac).lower() if mac else None


def _active(h: dict) -> bool:
    return str(h.get("active")).lower() in ("true", "1")


class CellcomHealth:
    """Outage log, optical trend, speed history, watchdog, timers."""

    def __init__(self, hass: HomeAssistant, entry, main) -> None:
        self.hass = hass
        self.entry = entry
        self.main = main
        self._store: Store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.health")
        self.since: float = time.time()
        self.outages: list[dict[str, float]] = []
        self.outage_start: float | None = None  # not saved: HA downtime is not an outage
        self.rx: list[list[float]] = []
        self.speed: list[list[float | None]] = []
        self.known: set[str] | None = None
        self.guest: dict[str, float] = {}
        self.last_auto_reboot: float = 0.0
        self.speedtest_running = False
        self._rebooting = False
        self._issues: dict[str, Any] = {}
        self._new_device_cbs: list[Callable[[dict[str, Any]], None]] = []
        self._guest_unsub: dict[str, Callable[[], None]] = {}
        self._refresh_unsub: Callable[[], None] | None = None
        self._unsubs: list[Callable[[], None]] = []

    # ---------- storage ----------

    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        self.since = float(data.get("since") or self.since)
        self.outages = list(data.get("outages") or [])
        self.rx = list(data.get("rx") or [])
        self.speed = list(data.get("speed") or [])
        known = data.get("known")
        self.known = set(known) if known is not None else None
        self.guest = {k: float(v) for k, v in (data.get("guest") or {}).items()}
        self.last_auto_reboot = float(data.get("last_auto_reboot") or 0.0)

    def _as_dict(self) -> dict[str, Any]:
        return {
            "since": self.since,
            "outages": self.outages,
            "rx": self.rx,
            "speed": self.speed,
            "known": sorted(self.known) if self.known is not None else None,
            "guest": self.guest,
            "last_auto_reboot": self.last_auto_reboot,
        }

    def _save(self) -> None:
        self._store.async_delay_save(self._as_dict, 30)

    # ---------- life cycle ----------

    @callback
    def async_start(self) -> None:
        """Listen to the coordinators. Call before the platforms are set up,
        so the history is updated before the sensors read it."""
        self._unsubs.append(self.main.async_add_listener(self._on_main))
        if self.main.details is not None:
            self._unsubs.append(self.main.details.async_add_listener(self._on_details))
        hours = int(self.main.opts.get(CONF_SPEEDTEST_EVERY, 0) or 0)
        if hours > 0:
            self._unsubs.append(
                async_track_time_interval(
                    self.hass, self._scheduled_speedtest, timedelta(hours=hours)
                )
            )
        for key, end in list(self.guest.items()):
            self._arm_guest(key, end)
        self._on_main()
        self._on_details()
        self.entry.async_on_unload(self.async_stop)

    @callback
    def async_stop(self) -> None:
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
        for unsub in self._guest_unsub.values():
            unsub()
        self._guest_unsub.clear()
        if self._refresh_unsub is not None:
            self._refresh_unsub()
            self._refresh_unsub = None
        self._store.async_delay_save(self._as_dict, 0)

    # ---------- the router data ----------

    @callback
    def _on_main(self) -> None:
        if not self.main.last_update_success or not self.main.data:
            return  # the router itself is unreachable: not an internet outage
        now = time.time()
        info = self.main.data.get("info") or {}
        opn = self.main.data.get("open") or {}
        self._track_internet(_internet_ok(info, opn), _optical_ok(info, opn), now)
        self._track_optics(info, opn, now)

    def _track_internet(self, ok: bool | None, optical: bool | None, now: float) -> None:
        if ok is None:
            return
        if ok is False and self.outage_start is None:
            self.outage_start = now
        elif ok is True and self.outage_start is not None:
            seconds = now - self.outage_start
            if seconds >= MIN_OUTAGE:
                self.outages.append(
                    {"start": self.outage_start, "end": now, "seconds": round(seconds)}
                )
            self.outage_start = None
            self.outages = [o for o in self.outages if o["end"] >= now - OUTAGE_KEEP]
            self._save()
        # watchdog
        minutes = int(self.main.opts.get(CONF_WATCHDOG, 0) or 0)
        if (
            minutes > 0
            and ok is False
            and optical is not False  # a cut fibre is not fixed by a reboot
            and self.outage_start is not None
            and now - self.outage_start >= minutes * 60
            and now - self.last_auto_reboot >= WATCHDOG_COOLDOWN
            and not self._rebooting
        ):
            self.hass.async_create_task(self._watchdog_reboot(minutes))

    async def _watchdog_reboot(self, minutes: int) -> None:
        self._rebooting = True
        try:
            await self.main.api.reboot()
        except CellcomError as err:
            _LOGGER.warning("Watchdog could not reboot the router: %s", err)
            self.last_auto_reboot = time.time() - WATCHDOG_COOLDOWN + 900  # retry in 15 min
        else:
            self.last_auto_reboot = time.time()
            ru = str(self.hass.config.language).startswith("ru")
            persistent_notification.async_create(
                self.hass,
                (
                    f"Интернета нет дольше {minutes} мин., роутер перезагружен автоматически."
                    if ru
                    else f"No internet for over {minutes} min, the router was restarted automatically."
                ),
                title="Sagemcom F@st 5674",
                notification_id=f"{DOMAIN}_watchdog",
            )
        finally:
            self._rebooting = False
            self._save()

    def _track_optics(self, info: dict, opn: dict, now: float) -> None:
        rx = _rx_dbm(info, opn)
        if rx is not None and (not self.rx or now - self.rx[-1][0] >= RX_STEP):
            self.rx.append([now, rx])
            self.rx = [s for s in self.rx if s[0] >= now - RX_KEEP]
            self._save()
        quality = _quality(info, opn, _thresholds(self.main.opts))
        change = self.rx_change_24h()
        self._issue("optical_weak", quality in ("weak", "critical"), quality,
                    ir.IssueSeverity.ERROR if quality == "critical" else ir.IssueSeverity.WARNING,
                    {"rx": "?" if rx is None else f"{rx:g}", "quality": str(quality)})
        self._issue("optical_drop", change is not None and change <= -RX_DROP_DB,
                    None if change is None else round(change, 1), ir.IssueSeverity.WARNING,
                    {"delta": "?" if change is None else f"{abs(change):.1f}",
                     "rx": "?" if rx is None else f"{rx:g}"})

    def _issue(self, key: str, active: bool, state: Any, severity, placeholders: dict) -> None:
        issue_id = f"{key}_{self.entry.entry_id}"
        marker = (active, state if active else None)
        if self._issues.get(key) == marker:
            return
        self._issues[key] = marker
        if active:
            ir.async_create_issue(
                self.hass, DOMAIN, issue_id, is_fixable=False, severity=severity,
                translation_key=key, translation_placeholders=placeholders,
            )
        else:
            ir.async_delete_issue(self.hass, DOMAIN, issue_id)

    # ---------- new devices ----------

    @callback
    def async_add_new_device_listener(self, cb: Callable[[dict[str, Any]], None]) -> Callable[[], None]:
        self._new_device_cbs.append(cb)
        return lambda: self._new_device_cbs.remove(cb)

    @callback
    def _on_details(self) -> None:
        hosts = ((self.main.details.data if self.main.details else None) or {}).get("hosts")
        if hosts is None:
            return
        hosts = [h for h in hosts if isinstance(h, dict)]
        if self.known is None:  # first run: everything present now is "known"
            self.known = {m for h in hosts if (m := _mac(h))}
            self._save()
            return
        hide = bool(self.main.opts.get("hide_private"))
        for h in hosts:
            mac = _mac(h)
            if mac and _active(h) and mac not in self.known:
                self.known.add(mac)
                self._save()
                entry = _host_entry(h)
                if hide:
                    entry = {k: v for k, v in entry.items() if k not in ("ip", "mac")}
                for cb in list(self._new_device_cbs):
                    cb(entry)

    # ---------- numbers for the sensors ----------

    def outages_24h(self) -> tuple[int, int]:
        """(count, total minutes) of outages in the last 24 h, ongoing one included."""
        now = time.time()
        cut = now - DAY
        count, secs = 0, 0.0
        for o in self.outages:
            if o["end"] >= cut:
                count += 1
                secs += o["end"] - max(o["start"], cut)
        if self.outage_start is not None:
            count += 1
            secs += now - max(self.outage_start, cut)
        return count, round(secs / 60)

    def availability_30d(self) -> float | None:
        now = time.time()
        window = min(30 * DAY, now - self.since)
        if window < 600:
            return None
        cut = now - window
        down = sum(o["end"] - max(o["start"], cut) for o in self.outages if o["end"] > cut)
        if self.outage_start is not None:
            down += now - max(self.outage_start, cut)
        return round(max(0.0, 100 * (1 - down / window)), 2)

    def last_outage(self) -> tuple[float | None, dict[str, Any]]:
        """(minutes, attributes) of the current or the last outage."""
        history = [
            {
                "started": dt_util.utc_from_timestamp(o["start"]).isoformat(),
                "ended": dt_util.utc_from_timestamp(o["end"]).isoformat(),
                "minutes": round(o["seconds"] / 60, 1),
            }
            for o in reversed(self.outages[-10:])
        ]
        attrs: dict[str, Any] = {"history": history}
        if self.last_auto_reboot:
            attrs["last_auto_reboot"] = dt_util.utc_from_timestamp(self.last_auto_reboot).isoformat()
        if self.outage_start is not None:
            attrs["ongoing"] = True
            attrs["started"] = dt_util.utc_from_timestamp(self.outage_start).isoformat()
            return round((time.time() - self.outage_start) / 60, 1), attrs
        attrs["ongoing"] = False
        if not self.outages:
            return None, attrs
        last = self.outages[-1]
        attrs["started"] = history[0]["started"]
        attrs["ended"] = history[0]["ended"]
        return round(last["seconds"] / 60, 1), attrs

    def rx_change_24h(self) -> float | None:
        """Change of the RX power against the sample nearest to 24 h ago (needs 12 h+)."""
        if not self.rx:
            return None
        now = time.time()
        cand = [s for s in self.rx if 12 * 3600 <= now - s[0] <= 36 * 3600]
        if not cand:
            return None
        ref = min(cand, key=lambda s: abs((now - s[0]) - DAY))
        return round(self.rx[-1][1] - ref[1], 2)

    def speed_avg_7d(self, index: int) -> float | None:
        cut = time.time() - 7 * DAY
        vals = [s[index] for s in self.speed if s[0] >= cut and s[index] is not None]
        return round(sum(vals) / len(vals), 1) if vals else None

    # ---------- speed test ----------

    async def async_run_speedtest(self) -> dict[str, float | None]:
        """Run the router speed test; a failed direction keeps its last good value."""
        if self.speedtest_running:
            raise HomeAssistantError("Speedtest is already running")
        main = self.main
        self.speedtest_running = True

        def _progress(stage: str) -> None:
            main.speedtest_state = stage
            main.async_update_listeners()

        try:
            result = await main.api.run_speedtest(_progress)
        finally:
            self.speedtest_running = False
            main.speedtest_state = "idle"
            main.async_update_listeners()
        for key, value in result.items():
            if value is not None:
                main.speedtest[key] = value
        main.speedtest["last_run"] = dt_util.utcnow()
        main.speedtest["download_ok"] = result.get("download") is not None
        main.speedtest["upload_ok"] = result.get("upload") is not None or main.api.skip_upload
        now = time.time()
        self.speed.append([now, result.get("download"), result.get("upload"), result.get("ping")])
        self.speed = [s for s in self.speed if s[0] >= now - SPEED_KEEP]
        self._save()
        main.async_update_listeners()
        return result

    async def _scheduled_speedtest(self, _now) -> None:
        if self.speedtest_running:
            return
        d = self.main.data or {}
        if _internet_ok(d.get("info") or {}, d.get("open") or {}) is False:
            return
        try:
            await self.async_run_speedtest()
        except (CellcomError, HomeAssistantError) as err:
            _LOGGER.warning("Scheduled speed test failed: %s", err)

    # ---------- timed guest Wi-Fi ----------

    async def async_guest_timer(self, band: str, minutes: int) -> None:
        keys = list(GUEST_BANDS) if band == "both" else [band]
        end = time.time() + minutes * 60
        for key in keys:
            await self._guest_switch(key, True)
            self.guest[key] = end
            self._arm_guest(key, end)
            self._save()

    async def _guest_switch(self, key: str, on: bool) -> None:
        """Switch the guest network of this router directly (no entity involved)."""
        try:
            await self.main.api.set_wifi(GUEST_BANDS[key], on)
        except CellcomAuthError as err:
            self.entry.async_start_reauth(self.hass)
            raise HomeAssistantError(
                "Router rejected the login. Check username/password in the integration settings."
            ) from err
        except CellcomError as err:
            raise HomeAssistantError(f"Router error: {err}") from err
        if self._refresh_unsub is not None:
            self._refresh_unsub()
        self._refresh_unsub = async_call_later(self.hass, WIFI_SETTLE, self._refresh_main)

    async def _refresh_main(self, _now) -> None:
        self._refresh_unsub = None
        await self.main.async_request_refresh()

    def _arm_guest(self, key: str, end: float) -> None:
        if (old := self._guest_unsub.pop(key, None)) is not None:
            old()
        # an overdue timer (HA was down) waits 30 s so the setup can finish
        delay = max(end - time.time(), 30.0 if end <= time.time() else 0.0)
        self._guest_unsub[key] = async_call_later(self.hass, delay, partial(self._guest_expired, key))

    async def _guest_expired(self, key: str, _now) -> None:
        self._guest_unsub.pop(key, None)
        self.guest.pop(key, None)
        self._save()
        try:
            await self._guest_switch(key, False)
        except HomeAssistantError as err:
            _LOGGER.warning("Could not turn guest Wi-Fi %s off: %s", key, err)
