"""Small async client for the Sagemcom FAST5674 (Cellcom) REST web interface."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from datetime import datetime
import json
import logging
import random
from typing import Any
from urllib.parse import parse_qsl, unquote, urlencode, urlsplit, urlunsplit

import aiohttp

from .auth import make_auth_key, make_cnonce

_LOGGER = logging.getLogger(__name__)

TIMEOUT = aiohttp.ClientTimeout(total=15)
SPEEDTEST_TIMEOUT = 120  # seconds per direction
# TR-143 TestFileLength is in bytes; without it the router returns garbage
UPLOAD_TEST_BYTES = 100 * 1024 * 1024
MIN_TRUSTED_BYTES = 1024 * 1024  # smaller transfers say nothing about speed
PING_HOST = "8.8.8.8"
PING_COUNT = 4
PING_TIMEOUT = 60


def _bool(value: Any) -> bool | None:
    if isinstance(value, bool):
        return value
    if value is None:
        return None
    text = str(value).strip().lower()
    if text in ("1", "true", "on", "enabled", "up", "yes"):
        return True
    if text in ("0", "false", "off", "disabled", "down", "no", ""):
        return False
    return None


def _num0(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _parse_time(value: Any) -> datetime | None:
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None


def _fresh_url(url: str) -> str:
    """Give the speedtest server a new cache-buster, like the router web page does.

    The router keeps one ?x=<random> value in its config. The test server can
    refuse a repeated value (ERROR_PASSWORDREQUESTFAILED), so every run sends a
    new one.
    """
    parts = urlsplit(url)
    query = parse_qsl(parts.query, keep_blank_values=True)
    if not any(k == "x" for k, _ in query):
        return url
    query = [(k, repr(random.random()) if k == "x" else v) for k, v in query]
    return urlunsplit(parts._replace(query=urlencode(query)))


def parse_speed(diag: dict[str, Any], bytes_key: str) -> float | None:
    """Return Mbit/s from a speedtest diagnostics block, or None if invalid.

    Some firmware returns garbage (1970 dates, rate 0) when a direction fails,
    so the result is only trusted when the timestamps are sane.
    """
    if str(diag.get("diagnostics_state", "")).upper() != "COMPLETED":
        return None
    bom = _parse_time(diag.get("bom_time"))
    eom = _parse_time(diag.get("eom_time"))
    if bom is None or eom is None or bom.year < 2000 or eom <= bom:
        return None
    try:
        rate = float(diag.get("total_rate") or 0)
    except (TypeError, ValueError):
        rate = 0.0
    if rate <= 0:
        try:
            size = float(diag.get(bytes_key) or 0)
        except (TypeError, ValueError):
            size = 0.0
        seconds = (eom - bom).total_seconds()
        if size <= 0 or seconds <= 0:
            return None
        rate = size * 8 / seconds / 1_000_000
    try:
        moved = float(diag.get(bytes_key) or 0)
    except (TypeError, ValueError):
        moved = 0.0
    if moved < MIN_TRUSTED_BYTES:
        return None
    if rate > 100_000:  # more than 100 Gbit/s is not real
        return None
    return round(rate, 1)


class CellcomError(Exception):
    """Generic communication error."""


class CellcomAuthError(CellcomError):
    """Wrong username or password."""


class CellcomApi:
    """Talks to the router.

    Read-only status comes from public endpoints (no login needed):
      /api/v1/open, /api/v1/ui/SimpleDeviceInfo
    Changes (Wi-Fi on/off) need a login session.
    Cookies are handled manually because the router uses characters
    in its salt cookie that standard cookie jars would re-quote.
    """

    def __init__(
        self,
        session: aiohttp.ClientSession,
        host: str,
        username: str,
        password: str,
    ) -> None:
        self._session = session
        self._base = f"http://{host}"
        self._username = username
        self._password = password
        self._cookies: dict[str, str] = {}
        self._lock = asyncio.Lock()
        # speed test settings (from the integration options)
        self.ping_host = PING_HOST
        self.upload_bytes = UPLOAD_TEST_BYTES
        self.skip_upload = False
        self.upload_attempts = 4
        self.download_url = ""
        self.upload_url = ""

    # ---------- helpers ----------

    def _cookie_header(self) -> str:
        return "; ".join(f"{k}={v}" for k, v in self._cookies.items())

    def _store_cookies(self, resp: aiohttp.ClientResponse) -> None:
        for raw in resp.headers.getall("Set-Cookie", []):
            pair = raw.split(";", 1)[0]
            if "=" in pair:
                name, value = pair.split("=", 1)
                self._cookies[name.strip()] = value.strip()

    async def _request(
        self,
        method: str,
        path: str,
        data: dict[str, str] | None = None,
        use_cookies: bool = True,
    ) -> tuple[int, str]:
        headers = {
            "Accept": "application/json, text/plain, */*",
            "Origin": self._base,
            "Referer": f"{self._base}/",
        }
        if use_cookies and self._cookies:
            headers["Cookie"] = self._cookie_header()
        try:
            async with self._session.request(
                method,
                f"{self._base}{path}",
                data=data,
                headers=headers,
                timeout=TIMEOUT,
            ) as resp:
                if use_cookies:
                    self._store_cookies(resp)
                text = await resp.text()
                return resp.status, text
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise CellcomError(f"{method} {path} failed: {err}") from err

    @staticmethod
    def _first(text: str) -> dict[str, Any]:
        try:
            data = json.loads(text)
        except ValueError as err:
            raise CellcomError(f"Invalid JSON from router: {err}") from err
        if isinstance(data, list):
            data = data[0] if data else {}
        return data if isinstance(data, dict) else {}

    async def _get_public(self, path: str) -> dict[str, Any]:
        status, text = await self._request("GET", path, use_cookies=False)
        if status != 200:
            raise CellcomError(f"GET {path} -> HTTP {status}")
        return self._first(text)

    # ---------- public (no login) ----------

    async def get_open(self) -> dict[str, Any]:
        """Quick status: WAN, optics, Wi-Fi states."""
        return await self._get_public("/api/v1/open")

    async def get_device_info(self) -> dict[str, Any]:
        """Detailed info: GPON, IPv4, CPU, memory, uptime."""
        return await self._get_public("/api/v1/ui/SimpleDeviceInfo")

    # ---------- login session ----------

    async def _login(self) -> None:
        self._cookies = {"nonce": "0", "salt": "0"}
        status, _ = await self._request(
            "POST", "/api/v1/login-params", data={"login": self._username}
        )
        if status not in (200, 204):
            raise CellcomError(f"login-params -> HTTP {status}")
        salt = unquote(self._cookies.get("salt", ""))
        nonce = unquote(self._cookies.get("nonce", ""))
        if not salt or salt == "0":
            raise CellcomError("Router did not provide a login salt")
        cnonce = make_cnonce()
        auth_key = await asyncio.get_running_loop().run_in_executor(
            None, make_auth_key, self._username, self._password, nonce, salt, cnonce
        )
        status, _ = await self._request(
            "POST",
            "/api/v1/login",
            data={"login": self._username, "auth_key": auth_key, "cnonce": cnonce},
        )
        if status in (401, 403):
            raise CellcomAuthError("Wrong username or password")
        if status not in (200, 204):
            raise CellcomError(f"login -> HTTP {status}")

    async def _logout(self) -> None:
        try:
            await self._request("POST", "/api/v1/logout", data={})
        except CellcomError:
            pass
        self._cookies = {}

    async def test_login(self) -> None:
        """Used by the config flow to validate credentials."""
        async with self._lock:
            try:
                await self._login()
            finally:
                await self._logout()

    @asynccontextmanager
    async def _session_ctx(self):
        """Lock + login, always logout afterwards."""
        async with self._lock:
            try:
                await self._login()
                yield
            finally:
                await self._logout()

    async def _auth_get(self, path: str) -> dict[str, Any] | None:
        """GET inside a session. None when the router does not offer it."""
        status, text = await self._request("GET", path)
        if status in (401, 403):
            raise CellcomAuthError("Session rejected by router")
        if status != 200:
            return None
        try:
            return self._first(text)
        except CellcomError:
            return None

    async def _auth_put(self, path: str, data: dict[str, str]) -> None:
        status, _ = await self._request("PUT", path, data=data)
        if status in (401, 403):
            raise CellcomAuthError("Session rejected by router")
        if status not in (200, 204):
            raise CellcomError(f"PUT {path} -> HTTP {status}")

    # ---------- details (login, slow poll) ----------

    async def get_details(self) -> dict[str, Any]:
        """Read everything that needs a login in one session.

        Every block is None when the router does not offer that page,
        so the integration only creates entities the router supports.
        """
        out: dict[str, Any] = {}
        async with self._session_ctx():
            hosts = await self._auth_get("/api/v1/hosts")
            lst = ((hosts or {}).get("hosts") or {}).get("list")
            out["hosts"] = lst if isinstance(lst, list) else None

            led = await self._auth_get("/api/v1/led")
            out["led"] = (led or {}).get("leds_brightness") if led else None

            dark = await self._auth_get("/api/v1/led_darkmode")
            out["dark_mode"] = _bool(dark.get("darkmode")) if dark and "darkmode" in dark else None

            bridge = await self._auth_get("/api/v1/bridge-mode")
            out["bridge_mode"] = (
                _bool(bridge.get("BridgeModeFlag"))
                if bridge and "BridgeModeFlag" in bridge
                else None
            )

            vpn = await self._auth_get("/api/v1/vpn")
            vpn = (vpn or {}).get("VPN")
            if isinstance(vpn, dict) and "vpn_status" in vpn:
                out["vpn"] = {
                    "enabled": bool(_bool(vpn.get("vpn_status"))),
                    "type": str(vpn.get("vpn_type") or "NONE").upper(),
                }
            else:
                out["vpn"] = None
            out["vpn_client"] = None
            if out["vpn"] and out["vpn"]["enabled"] and out["vpn"]["type"] == "WIREGUARD":
                wg = await self._auth_get("/api/v1/vpn/wireguard")
                wg = (wg or {}).get("wireguard")
                if isinstance(wg, dict) and "connected" in wg:
                    out["vpn_client"] = bool(_bool(wg.get("connected")))

            lan = await self._auth_get("/api/v1/lan/stats")
            ifaces = ((lan or {}).get("lan") or {}).get("interfaces")
            out["lan_ports"] = (
                [
                    {
                        "alias": str(i.get("alias") or i.get("name") or ""),
                        "status": str(i.get("status") or ""),
                        "speed": i.get("curbitrate"),
                        "enabled": _bool(i.get("enable")),
                        "rx_bytes": (i.get("rx") or {}).get("bytes"),
                        "tx_bytes": (i.get("tx") or {}).get("bytes"),
                    }
                    for i in ifaces
                    if isinstance(i, dict) and str(i.get("role", "LAN")).upper() == "LAN"
                ]
                if isinstance(ifaces, list)
                else None
            )

            wan4 = await self._auth_get("/api/v1/wan/ipv4")
            wan4 = ((wan4 or {}).get("wan") or {}).get("ipv4")
            # only non-secret fields are kept (no PPP username / password)
            out["wan_ipv4"] = (
                {
                    "addressing_type": wan4.get("addressing_type"),
                    "vlan": wan4.get("vlanId"),
                    "mtu": wan4.get("mtu"),
                }
                if isinstance(wan4, dict)
                else None
            )

            dev = await self._auth_get("/api/v1/deviceInfo")
            out["lan_ipv4"] = (
                {"address": dev.get("localIpv4Address"), "subnet": dev.get("localSubnetMask")}
                if isinstance(dev, dict) and dev.get("localIpv4Address")
                else None
            )

            gpon = await self._auth_get("/api/v1/wan/gpon")
            gpon = ((gpon or {}).get("wan") or {}).get("gpon")
            # serial numbers and passwords on this page are not kept
            out["gpon"] = (
                {
                    "voltage": gpon.get("voltage"),
                    "bias_current": gpon.get("bias_current"),
                    "vendor": gpon.get("vendor_name"),
                }
                if isinstance(gpon, dict)
                else None
            )

            stats = await self._auth_get("/api/v1/wan/ip/stats")
            stats = (((stats or {}).get("wan") or {}).get("ip") or {}).get("stats")
            out["wan_stats"] = stats if isinstance(stats, dict) else None
        return out

    # ---------- actions ----------

    async def reboot(self) -> None:
        async with self._session_ctx():
            status, _ = await self._request("POST", "/api/v1/device/reboot", data={})
            if status in (401, 403):
                raise CellcomAuthError("Session rejected by router")
            if status not in (200, 202, 204):
                raise CellcomError(f"reboot -> HTTP {status}")

    async def ping(self, host: str, count: int = PING_COUNT) -> dict[str, Any]:
        """Ping any host from the router over WAN (own session)."""
        async with self._session_ctx():
            return await self._ping(host, count)

    async def _ping(self, host: str = PING_HOST, count: int = PING_COUNT) -> dict[str, Any]:
        """Ping from the router over WAN. Returns avg/min/max ms and loss %."""
        await self._auth_put(
            "/api/v1/internet_utilities/ping_config",
            {"host": host, "numberOfRepetitions": str(count), "interface": "WAN"},
        )
        await self._auth_put("/api/v1/internet_utilities/ping", {"requested": "true"})
        loop = asyncio.get_running_loop()
        end = loop.time() + PING_TIMEOUT
        while loop.time() < end:
            await asyncio.sleep(1)
            res = await self._auth_get("/api/v1/internet_utilities/ping") or {}
            state = str(res.get("diagnosticsState", "")).upper()
            if state in ("", "REQUESTED", "NONE", "IN_PROGRESS"):
                continue
            ok = int(_num0(res.get("successCount")))
            bad = int(_num0(res.get("failureCount")))
            total = ok + bad
            return {
                "ping": _num0(res.get("averageResponseTime")) if ok else None,
                "ping_min": _num0(res.get("minimumResponseTime")) if ok else None,
                "ping_max": _num0(res.get("maximumResponseTime")) if ok else None,
                "ping_loss": round(bad / total * 100) if total else None,
            }
        raise CellcomError("ping timed out")

    async def _speed_direction(self, direction: str) -> dict[str, Any]:
        path = f"/api/v1/internet_utilities/speedtest/{direction}"
        key = f"{direction}_diagnostics"
        cfg = await self._auth_get(f"{path}_config")
        cfg = (cfg or {}).get(f"{direction}_config") or {}
        custom = (self.upload_url if direction == "upload" else self.download_url).strip()
        if custom:
            cfg = {**cfg, "url": custom}
        if not cfg.get("url"):
            raise CellcomError(f"Router has no {direction} speedtest server")
        # remember the previous result: right after a new request some firmware
        # still reports the old one as COMPLETED for a moment
        prev = ((await self._auth_get(path)) or {}).get(key) or {}
        prev_sig = (prev.get("eom_time"), prev.get("bom_time"), str(prev.get("total_rate")))
        body = {
            "requested": "true",
            "url": _fresh_url(str(cfg["url"])) if direction == "upload" else str(cfg["url"]),
            "dscp": str(cfg.get("dscp", 0)),
            "ethernet_priority": str(cfg.get("ethernet_priority", 0)),
        }
        if direction == "upload":
            body["test_file_length"] = str(self.upload_bytes)
        await self._auth_put(path, body)
        loop = asyncio.get_running_loop()
        start = loop.time()
        end = start + SPEEDTEST_TIMEOUT
        seen_running = False
        while loop.time() < end:
            await asyncio.sleep(1)
            diag = ((await self._auth_get(path)) or {}).get(key) or {}
            state = str(diag.get("diagnostics_state", "")).upper()
            if not state or state in ("REQUESTED", "NONE", "IN_PROGRESS"):
                seen_running = True
                continue
            sig = (diag.get("eom_time"), diag.get("bom_time"), str(diag.get("total_rate")))
            if not seen_running and sig == prev_sig and loop.time() - start < 20:
                continue  # still the old result
            _LOGGER.debug("%s speedtest result: %s", direction, diag)
            return diag
        raise CellcomError(f"{direction} speedtest timed out")

    async def run_speedtest(self, progress=None) -> dict[str, float | None]:
        """Run ping, download and upload test on the router itself.

        progress: optional callable(stage) with stage ping / download / upload.
        """

        def _stage(name: str) -> None:
            if progress:
                progress(name)

        async with self._session_ctx():
            _stage("ping")
            try:
                result: dict[str, Any] = await self._ping(self.ping_host)
            except CellcomError as err:
                _LOGGER.warning("Ping failed: %s", err)
                result = {"ping": None, "ping_min": None, "ping_max": None, "ping_loss": None}
            _stage("download")
            down = await self._speed_direction("download")
            up: dict[str, Any] = {}
            if not self.skip_upload:
                _stage("upload")
                # The Cellcom test server refuses about two uploads in three
                # (ERROR_PASSWORDREQUESTFAILED), at random, whatever the request.
                # Trying again is what works.
                attempts = max(1, int(self.upload_attempts))
                for attempt in range(1, attempts + 1):
                    try:
                        up = await self._speed_direction("upload")
                    except CellcomError as err:
                        _LOGGER.warning("Upload speedtest failed: %s", err)
                        break
                    state = str(up.get("diagnostics_state", "")).upper()
                    if not state.startswith("ERROR") or attempt == attempts:
                        break
                    _LOGGER.debug(
                        "Upload test returned %s (attempt %s of %s), trying again",
                        state, attempt, attempts,
                    )
                    await asyncio.sleep(2)
        result["download"] = parse_speed(down, "total_bytes_received")
        result["upload"] = parse_speed(up, "total_bytes_sent")
        if result["upload"] is None and not self.skip_upload:
            _LOGGER.warning(
                "Router upload test gave no usable result: state=%s, bytes=%s, "
                "rate=%s, bom=%s, eom=%s",
                up.get("diagnostics_state"),
                up.get("total_bytes_sent"),
                up.get("total_rate"),
                up.get("bom_time"),
                up.get("eom_time"),
            )
        return result

    async def set_led_brightness(self, value: int) -> None:
        async with self._session_ctx():
            await self._auth_put("/api/v1/led", {"brightness": str(value)})

    async def set_dark_mode(self, enable: bool) -> None:
        async with self._session_ctx():
            await self._auth_put("/api/v1/led_darkmode", {"enable": "true" if enable else "false"})

    async def set_vpn(self, vpn_type: str, enable: bool) -> None:
        """vpn_type: WIREGUARD or IPSEC. The router runs one VPN type at a time."""
        async with self._session_ctx():
            await self._auth_put(
                "/api/v1/vpn",
                {"vpn_type": vpn_type, "vpn_enable": "true" if enable else "false"},
            )

    async def set_wifi(self, band: str, enable: bool) -> None:
        """Turn a Wi-Fi interface on/off. band: 24, 5, guest24, guest5."""
        async with self._lock:
            try:
                await self._login()
                status, text = await self._request("GET", f"/api/v2/wireless/{band}")
                if status in (401, 403):
                    raise CellcomAuthError("Session rejected by router")
                if status != 200:
                    raise CellcomError(f"GET wireless/{band} -> HTTP {status}")
                info = self._first(text)
                ssid = ((info.get("wireless") or {}).get("ssid") or {}).get("id")
                if not ssid:
                    raise CellcomError(f"SSID for {band} not found in router reply")
                status, _ = await self._request(
                    "PUT",
                    f"/api/v2/wireless/{band}",
                    data={"enable": "1" if enable else "0", "ssid": ssid},
                )
                if status in (401, 403):
                    raise CellcomAuthError("Session rejected by router")
                if status not in (200, 204):
                    raise CellcomError(f"PUT wireless/{band} -> HTTP {status}")
                _LOGGER.debug("Wi-Fi %s set to %s", band, enable)
            finally:
                await self._logout()
