"""Sensors for the Sagemcom FAST5674 router."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    RestoreSensor,
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    UnitOfDataRate,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfInformation,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    EntityCategory,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from homeassistant.util import dt as dt_util

from .entity import CellcomDetailEntity, CellcomEntity


def _num(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _milli(value: Any, digits: int) -> float | None:
    v = _num(value)
    return None if v is None else round(v / 1000, digits)


def _gpon(info: dict) -> dict:
    return info.get("gpon") or {}


def _memory(info: dict, _opn: dict) -> float | None:
    total = _num(info.get("totalMemory"))
    free = _num(info.get("freeMemory")) or 0
    cached = _num(info.get("cachedMemory")) or 0
    if not total:
        return None
    return round((total - free - cached) / total * 100)


QUALITY_LEVELS = ["excellent", "good", "weak", "critical"]


def _rx_dbm(info: dict, opn: dict) -> float | None:
    return _milli(_gpon(info).get("opticalSignalLevel", opn.get("optical_rx")), 2)


def _quality(info: dict, opn: dict, th: tuple[float, float, float] = (-20.0, -24.0, -27.0)) -> str | None:
    excellent, good, weak = th
    status = _gpon(info).get("status")
    rx = _rx_dbm(info, opn)
    if rx is None:
        return None if status is None else ("critical" if status != "OPERATIONAL" else None)
    if status not in (None, "OPERATIONAL") or rx > -8 or rx < weak:
        return "critical"
    if rx >= excellent:
        return "excellent"
    if rx >= good:
        return "good"
    return "weak"


def _thresholds(opts: dict) -> tuple[float, float, float]:
    return (
        float(opts.get("quality_excellent", -20.0)),
        float(opts.get("quality_good", -24.0)),
        float(opts.get("quality_weak", -27.0)),
    )


def _public_ip(info: dict, opn: dict) -> str | None:
    ip = (info.get("publicIpv4Address") or opn.get("wan_ipv4") or "").strip()
    return ip or None


def _voice(_info: dict, opn: dict) -> str | None:
    lines = (opn.get("voice") or {}).get("lines") or []
    return lines[0].get("status") if lines else None


@dataclass(frozen=True, kw_only=True)
class CellcomSensorDescription(SensorEntityDescription):
    """Describes a router sensor."""

    value_fn: Callable[[dict, dict], Any]


SENSORS: tuple[CellcomSensorDescription, ...] = (
    CellcomSensorDescription(
        key="optical_status",
        icon="mdi:transit-connection-variant",
        value_fn=lambda i, o: _gpon(i).get("status"),
    ),
    CellcomSensorDescription(
        key="optical_rx_power",
        icon="mdi:signal",
        native_unit_of_measurement=SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda i, o: _milli(_gpon(i).get("opticalSignalLevel", o.get("optical_rx")), 2),
    ),
    CellcomSensorDescription(
        key="optical_tx_power",
        icon="mdi:signal",
        native_unit_of_measurement=SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda i, o: _milli(_gpon(i).get("transmitOpticalLevel", o.get("optical_tx")), 2),
    ),
    CellcomSensorDescription(
        key="optical_signal_quality",
        icon="mdi:signal-cellular-3",
        device_class=SensorDeviceClass.ENUM,
        options=QUALITY_LEVELS,
        value_fn=_quality,
    ),
    CellcomSensorDescription(
        key="optical_temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda i, o: _milli(o.get("optical_temp"), 1),
    ),
    CellcomSensorDescription(
        key="optical_last_change",
        icon="mdi:timer-sand",
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.HOURS,
        suggested_display_precision=1,
        device_class=SensorDeviceClass.DURATION,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda i, o: _num(_gpon(i).get("lastChange")),
    ),
    CellcomSensorDescription(
        key="wan_status",
        icon="mdi:wan",
        value_fn=lambda i, o: o.get("wan_status"),
    ),
    CellcomSensorDescription(
        key="public_ip",
        icon="mdi:ip-network",
        value_fn=_public_ip,
    ),
    CellcomSensorDescription(
        key="ipv4_status",
        icon="mdi:web",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda i, o: i.get("ipv4Status"),
    ),
    CellcomSensorDescription(
        key="online_duration",
        icon="mdi:timer-outline",
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.HOURS,
        suggested_display_precision=1,
        device_class=SensorDeviceClass.DURATION,
        value_fn=lambda i, o: _num(i.get("onlineDuration")),
    ),
    CellcomSensorDescription(
        key="router_uptime",
        icon="mdi:clock-outline",
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.HOURS,
        suggested_display_precision=1,
        device_class=SensorDeviceClass.DURATION,
        value_fn=lambda i, o: _num(i.get("uptimeSystem", o.get("uptime"))),
    ),
    CellcomSensorDescription(
        key="cpu_load",
        icon="mdi:cpu-64-bit",
        suggested_display_precision=0,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda i, o: _num(i.get("cpuLoad")),
    ),
    CellcomSensorDescription(
        key="memory_usage",
        icon="mdi:memory",
        suggested_display_precision=0,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_memory,
    ),
    CellcomSensorDescription(
        key="nat_connections",
        icon="mdi:lan-connect",
        suggested_display_precision=0,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda i, o: _num(i.get("natUsedEnteries")),
    ),
    CellcomSensorDescription(
        key="voice_line",
        icon="mdi:phone-classic",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=_voice,
    ),
)


def _hosts_active(details: dict) -> list[dict] | None:
    hosts = details.get("hosts")
    if hosts is None:
        return None
    return [h for h in hosts if isinstance(h, dict) and str(h.get("active")).lower() in ("true", "1")]


def _is_wired(h: dict) -> bool:
    return str(h.get("link", "")).lower().startswith("eth")


def _is_guest(h: dict) -> bool:
    """Guest Wi-Fi client: the router marks it on the L3 interface / type."""
    for key in ("interface_l3", "interfaceType", "type", "ssid", "network"):
        if "guest" in str(h.get(key, "")).lower():
            return True
    wifi = h.get("wireless") if isinstance(h.get("wireless"), dict) else {}
    return "guest" in str(wifi.get("ssid", "")).lower() or bool(h.get("guest"))


def _count(kind: str) -> Callable[[dict], int | None]:
    def _fn(details: dict) -> int | None:
        act = _hosts_active(details)
        if act is None:
            return None
        if kind == "wired":
            return sum(1 for h in act if _is_wired(h))
        if kind == "guest":
            return sum(1 for h in act if not _is_wired(h) and _is_guest(h))
        return sum(1 for h in act if not _is_wired(h) and not _is_guest(h))

    return _fn


def _connected(details: dict) -> int | None:
    act = _hosts_active(details)
    return None if act is None else len(act)


def _host_entry(h: dict) -> dict[str, Any]:
    eth = h.get("ethernet") if isinstance(h.get("ethernet"), dict) else {}
    wifi = h.get("wireless") if isinstance(h.get("wireless"), dict) else {}
    name = (
        h.get("friendlyHostname")
        or h.get("friendlyname")
        or h.get("hostname")
        or h.get("ipaddress")
        or h.get("ipAddress")
    )
    entry: dict[str, Any] = {
        "name": name,
        "ip": h.get("ipaddress") or h.get("ipAddress"),
        "mac": h.get("macaddress") or h.get("macAddress"),
        "connection": h.get("link"),
    }
    if eth.get("port"):
        entry["port"] = f"LAN{eth.get('port')}"
    if eth.get("speed"):
        entry["speed_mbps"] = eth.get("speed")
    band = h.get("band") or wifi.get("band")
    if band:
        entry["band"] = band
    return entry


def _connected_attrs(details: dict, hide: bool = False) -> dict[str, Any]:
    act = _hosts_active(details) or []
    wired = sum(1 for h in act if _is_wired(h))
    return {
        "wired": wired,
        "wireless": len(act) - wired,
        "devices": [
            {k: v for k, v in _host_entry(h).items() if not (hide and k in ("ip", "mac"))}
            for h in act
        ],
    }


def _whole_if_100(value: float | None) -> float | int | None:
    """100 without a decimal part: "100 %" instead of "100,00 %"."""
    return 100 if value is not None and value >= 100 else value


def _wan_bytes(direction: str) -> Callable[[dict], float | None]:
    def _fn(details: dict) -> float | None:
        stats = details.get("wan_stats") or {}
        block = stats.get(direction)
        if isinstance(block, dict):
            block = block.get("bytes", block.get("Bytes"))
        return _num(block)

    return _fn


def _wan_rate(direction: str) -> Callable[[dict], float | None]:
    def _fn(details: dict) -> float | None:
        rate = details.get("wan_rate") or {}
        return rate.get(direction)

    return _fn


CONNECTION_TYPES = {
    "PPP": "PPPoE",
    "PPPOE": "PPPoE",
    "IPCP": "PPPoE",
    "DHCP": "Dynamic IP",
    "DYNAMIC": "Dynamic IP",
    "STATIC": "Static IP",
}


def _conn_type(details: dict) -> str | None:
    wan = details.get("wan_ipv4") or {}
    raw = str(wan.get("addressing_type") or "").strip()
    if not raw:
        return None
    return CONNECTION_TYPES.get(raw.upper(), raw)


def _conn_attrs(details: dict) -> dict[str, Any]:
    wan = details.get("wan_ipv4") or {}
    return {"vlan": wan.get("vlan"), "mtu": wan.get("mtu")}


def _lan_ip(details: dict) -> str | None:
    return (details.get("lan_ipv4") or {}).get("address")


def _lan_attrs(details: dict) -> dict[str, Any]:
    return {"subnet_mask": (details.get("lan_ipv4") or {}).get("subnet")}


@dataclass(frozen=True, kw_only=True)
class CellcomDetailSensorDescription(SensorEntityDescription):
    """Sensor fed by the login poll."""

    value_fn: Callable[[dict], Any]
    attrs_fn: Callable[[dict], dict[str, Any]] | None = None


DETAIL_SENSORS: tuple[CellcomDetailSensorDescription, ...] = (
    CellcomDetailSensorDescription(
        key="connected_devices",
        icon="mdi:devices",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_connected,
        attrs_fn=_connected_attrs,
    ),
    CellcomDetailSensorDescription(
        key="wan_download",
        icon="mdi:download-network",
        native_unit_of_measurement=UnitOfInformation.BYTES,
        suggested_unit_of_measurement=UnitOfInformation.GIGABYTES,
        suggested_display_precision=2,
        device_class=SensorDeviceClass.DATA_SIZE,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_wan_bytes("rx"),
    ),
    CellcomDetailSensorDescription(
        key="wan_upload",
        icon="mdi:upload-network",
        native_unit_of_measurement=UnitOfInformation.BYTES,
        suggested_unit_of_measurement=UnitOfInformation.GIGABYTES,
        suggested_display_precision=2,
        device_class=SensorDeviceClass.DATA_SIZE,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_wan_bytes("tx"),
    ),
    CellcomDetailSensorDescription(
        key="wan_download_rate",
        icon="mdi:download",
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        device_class=SensorDeviceClass.DATA_RATE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=_wan_rate("rx"),
    ),
    CellcomDetailSensorDescription(
        key="wan_upload_rate",
        icon="mdi:upload",
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        device_class=SensorDeviceClass.DATA_RATE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=_wan_rate("tx"),
    ),
)

DETAIL_SENSORS = DETAIL_SENSORS + (
    CellcomDetailSensorDescription(
        key="wired_clients",
        icon="mdi:ethernet",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_count("wired"),
    ),
    CellcomDetailSensorDescription(
        key="main_wifi_clients",
        icon="mdi:wifi",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_count("main"),
    ),
    CellcomDetailSensorDescription(
        key="guest_wifi_clients",
        icon="mdi:wifi-star",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_count("guest"),
    ),
    CellcomDetailSensorDescription(
        key="connection_type",
        icon="mdi:wan",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_conn_type,
        attrs_fn=_conn_attrs,
    ),
    CellcomDetailSensorDescription(
        key="lan_ipv4",
        icon="mdi:ip-network-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_lan_ip,
        attrs_fn=_lan_attrs,
    ),
)

def _gpon_val(key: str, div: float, digits: int) -> Callable[[dict], float | None]:
    def _fn(details: dict) -> float | None:
        v = _num((details.get("gpon") or {}).get(key))
        return None if v is None else round(v / div, digits)

    return _fn


DETAIL_SENSORS = DETAIL_SENSORS + (
    CellcomDetailSensorDescription(
        key="optical_voltage",
        icon="mdi:flash-triangle-outline",
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_gpon_val("voltage", 1_000_000, 3),
    ),
    CellcomDetailSensorDescription(
        key="optical_bias_current",
        icon="mdi:current-dc",
        native_unit_of_measurement=UnitOfElectricCurrent.MILLIAMPERE,
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_gpon_val("bias_current", 1000, 3),
    ),
    CellcomDetailSensorDescription(
        key="optical_vendor",
        icon="mdi:factory",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: ((d.get("gpon") or {}).get("vendor") or None),
    ),
)

RATE_KEYS = {"wan_download_rate": "wan_download", "wan_upload_rate": "wan_upload"}

SPEED_SENSORS: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(
        key="speedtest_download",
        icon="mdi:speedometer",
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        device_class=SensorDeviceClass.DATA_RATE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
    ),
    SensorEntityDescription(
        key="speedtest_upload",
        icon="mdi:speedometer",
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        device_class=SensorDeviceClass.DATA_RATE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
    ),
    SensorEntityDescription(
        key="speedtest_ping",
        icon="mdi:timer-outline",
        native_unit_of_measurement=UnitOfTime.MILLISECONDS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
    ),
    SensorEntityDescription(
        key="speedtest_last_run",
        icon="mdi:clock-check-outline",
        device_class=SensorDeviceClass.TIMESTAMP,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    entities: list[SensorEntity] = [CellcomSensor(coordinator, d) for d in SENSORS]
    entities += [CellcomSpeedSensor(coordinator, d) for d in SPEED_SENSORS]
    entities.append(CellcomSpeedtestStatus(coordinator))
    entities += [CellcomHealthSensor(coordinator, d) for d in HEALTH_SENSORS]
    entities += [CellcomDurationText(coordinator, d) for d in SENSORS if d.key in TEXT_SOURCES]
    details = (coordinator.details.data or {}) if coordinator.details else {}
    by_key = {d.key: d for d in DETAIL_SENSORS}
    for d in DETAIL_SENSORS:
        # connected devices always; the rest only when the router offers them
        probe = by_key[RATE_KEYS[d.key]] if d.key in RATE_KEYS else d
        if d.key == "connected_devices" or probe.value_fn(details) is not None:
            entities.append(CellcomDetailSensor(coordinator, d))
    for port in details.get("lan_ports") or []:
        if port.get("alias"):
            entities.append(CellcomLanSpeed(coordinator, port["alias"]))
            if port.get("rx_bytes") is not None:
                for direction in ("tx", "rx"):
                    entities.append(CellcomLanTraffic(coordinator, port["alias"], direction, False))
                    entities.append(CellcomLanTraffic(coordinator, port["alias"], direction, True))
    async_add_entities(entities)


class CellcomDetailSensor(CellcomDetailEntity, SensorEntity):
    """Sensor from the login poll."""

    entity_description: CellcomDetailSensorDescription

    def __init__(self, main, description: CellcomDetailSensorDescription) -> None:
        super().__init__(main, description.key, "sensor")
        self.entity_description = description

    @property
    def available(self) -> bool:
        if not super().available:
            return False
        key = self.entity_description.key
        if key in RATE_KEYS:
            # a rate needs two readings: until the second one it is "unknown",
            # not "unavailable", as long as the router gives the counters
            counter = next(d for d in DETAIL_SENSORS if d.key == RATE_KEYS[key])
            return counter.value_fn(self._details) is not None
        return self.native_value is not None

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self._details)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        fn = self.entity_description.attrs_fn
        if fn is None:
            return None
        if fn is _connected_attrs:
            return fn(self._details, bool(self._main.opts.get("hide_private")))
        return fn(self._details)


class CellcomLanSpeed(CellcomDetailEntity, SensorEntity):
    """Link speed of a LAN port (0 when nothing is plugged in)."""

    _attr_icon = "mdi:ethernet"
    _attr_native_unit_of_measurement = UnitOfDataRate.MEGABITS_PER_SECOND
    _attr_device_class = SensorDeviceClass.DATA_RATE
    _attr_suggested_display_precision = 0

    def __init__(self, main, alias: str) -> None:
        super().__init__(
            main, f"{alias.lower()}_speed", "sensor", "lan_speed", {"port": alias}
        )
        self._alias = alias

    def _port(self) -> dict | None:
        return next(
            (p for p in self._details.get("lan_ports") or [] if p.get("alias") == self._alias),
            None,
        )

    @property
    def available(self) -> bool:
        return super().available and self._port() is not None

    @property
    def native_value(self) -> float | None:
        port = self._port() or {}
        if str(port.get("status", "")).upper() != "UP":
            return 0
        return _num(port.get("speed"))


class CellcomSpeedtestStatus(CellcomEntity, SensorEntity):
    """What the speed test is doing right now."""

    _attr_icon = "mdi:speedometer"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["idle", "ping", "download", "upload"]

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "speedtest_status", "sensor")

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> str:
        return self.coordinator.speedtest_state


class CellcomSpeedSensor(CellcomEntity, RestoreSensor):
    """Result of the router's own speedtest (kept across restarts)."""

    def __init__(self, coordinator, description: SensorEntityDescription) -> None:
        super().__init__(coordinator, description.key, "sensor")
        self.entity_description = description
        self._field = description.key.removeprefix("speedtest_")

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if self._field in self.coordinator.speedtest:
            return
        last = await self.async_get_last_sensor_data()
        if last is not None and last.native_value is not None:
            value = last.native_value
            if self._field == "last_run" and isinstance(value, str):
                value = dt_util.parse_datetime(value)
            self.coordinator.speedtest.setdefault(self._field, value)

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> Any:
        return self.coordinator.speedtest.get(self._field)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        st = self.coordinator.speedtest
        if self._field in ("download", "upload"):
            ok = st.get(f"{self._field}_ok")
            # False: the last test failed in this direction, the value is from an older one
            return None if ok is None else {"last_test_ok": ok}
        if self._field != "ping":
            return None
        return {
            "host": "8.8.8.8",
            "min_ms": st.get("ping_min"),
            "max_ms": st.get("ping_max"),
            "packet_loss_percent": st.get("ping_loss"),
        }


class CellcomSensor(CellcomEntity, SensorEntity):
    """A router sensor."""

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self.entity_description.key != "optical_signal_quality":
            return None
        ex, gd, wk = _thresholds(self.coordinator.opts)
        return {
            "rx_power_dbm": _rx_dbm(self._info, self._open),
            "excellent": f"-8 … {ex:g} dBm",
            "good": f"{ex:g} … {gd:g} dBm",
            "weak": f"{gd:g} … {wk:g} dBm",
            "critical": f"below {wk:g} dBm, above -8 dBm or no signal",
        }

    entity_description: CellcomSensorDescription

    def __init__(self, coordinator, description: CellcomSensorDescription) -> None:
        super().__init__(coordinator, description.key, "sensor")
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        if self.entity_description.key == "optical_signal_quality":
            return _quality(self._info, self._open, _thresholds(self.coordinator.opts))
        return self.entity_description.value_fn(self._info, self._open)


@dataclass(frozen=True, kw_only=True)
class CellcomHealthDescription(SensorEntityDescription):
    """History-based sensor fed by CellcomHealth."""

    value_fn: Callable[[Any], Any]
    attrs_fn: Callable[[Any], dict[str, Any]] | None = None


HEALTH_SENSORS: tuple[CellcomHealthDescription, ...] = (
    CellcomHealthDescription(
        key="last_outage",
        icon="mdi:wifi-off",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        suggested_display_precision=0,
        value_fn=lambda h: h.last_outage()[0],
        attrs_fn=lambda h: h.last_outage()[1],
    ),
    CellcomHealthDescription(
        key="outages_24h",
        icon="mdi:counter",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda h: h.outages_24h()[0],
        attrs_fn=lambda h: {"total_minutes": h.outages_24h()[1]},
    ),
    CellcomHealthDescription(
        key="internet_availability_30d",
        icon="mdi:percent-outline",
        native_unit_of_measurement=PERCENTAGE,
        # no fixed precision: exactly 100 shows as "100 %", otherwise 99,97 / 99,9
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda h: _whole_if_100(h.availability_30d()),
    ),
    CellcomHealthDescription(
        key="optical_rx_change_24h",
        icon="mdi:chart-line-variant",
        native_unit_of_measurement="dB",
        suggested_display_precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda h: h.rx_change_24h(),
    ),
    CellcomHealthDescription(
        key="speedtest_download_avg_7d",
        icon="mdi:download-multiple",
        device_class=SensorDeviceClass.DATA_RATE,
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        suggested_display_precision=0,
        value_fn=lambda h: h.speed_avg_7d(1),
    ),
    CellcomHealthDescription(
        key="speedtest_upload_avg_7d",
        icon="mdi:upload-multiple",
        device_class=SensorDeviceClass.DATA_RATE,
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        suggested_display_precision=0,
        value_fn=lambda h: h.speed_avg_7d(2),
    ),
)


class CellcomHealthSensor(CellcomEntity, SensorEntity):
    """Outage log, optical trend and speed averages."""

    entity_description: CellcomHealthDescription

    def __init__(self, coordinator, description: CellcomHealthDescription) -> None:
        super().__init__(coordinator, description.key, "sensor")
        self.entity_description = description

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self.coordinator.health)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        fn = self.entity_description.attrs_fn
        return fn(self.coordinator.health) if fn else None


class CellcomLanTraffic(CellcomDetailEntity, SensorEntity):
    """Traffic of one LAN port, from the device's point of view.

    to_device: what the router sent out of the port (the device downloads);
    from_device: what the port received (the device uploads).
    """

    def __init__(self, main, alias: str, direction: str, rate: bool) -> None:
        name = ("received" if direction == "tx" else "sent") + ("_rate" if rate else "")
        super().__init__(
            main, f"{alias.lower()}_{name}", "sensor", f"lan_{name}", {"port": alias}
        )
        self._alias, self._dir, self._rate = alias, direction, rate
        if rate:
            self._attr_icon = "mdi:download-network" if direction == "tx" else "mdi:upload-network"
            self._attr_native_unit_of_measurement = UnitOfDataRate.MEGABITS_PER_SECOND
            self._attr_device_class = SensorDeviceClass.DATA_RATE
            self._attr_state_class = SensorStateClass.MEASUREMENT
            self._attr_suggested_display_precision = 1
        else:
            self._attr_icon = "mdi:download" if direction == "tx" else "mdi:upload"
            self._attr_native_unit_of_measurement = UnitOfInformation.BYTES
            self._attr_suggested_unit_of_measurement = UnitOfInformation.GIGABYTES
            self._attr_device_class = SensorDeviceClass.DATA_SIZE
            self._attr_state_class = SensorStateClass.TOTAL_INCREASING
            self._attr_suggested_display_precision = 2

    def _port(self) -> dict | None:
        return next(
            (p for p in self._details.get("lan_ports") or [] if p.get("alias") == self._alias),
            None,
        )

    @property
    def available(self) -> bool:
        return super().available and self._port() is not None

    @property
    def native_value(self) -> float | None:
        if self._rate:
            return ((self._details.get("lan_rate") or {}).get(self._alias) or {}).get(self._dir)
        return _num((self._port() or {}).get(f"{self._dir}_bytes"))


TEXT_SOURCES = ("router_uptime", "online_duration", "optical_last_change")


def _duration_text(seconds: float, ru: bool) -> str:
    """4 д. 5 ч. / 5 ч. 12 мин. / 7 мин. (4 d 5 h / 5 h 12 min / 7 min)."""
    d_, h_, m_ = ("д.", "ч.", "мин.") if ru else ("d", "h", "min")
    days, rest = divmod(int(seconds // 60), 1440)
    hours, minutes = divmod(rest, 60)
    if days:
        return f"{days} {d_} {hours} {h_}"
    if hours:
        return f"{hours} {h_} {minutes} {m_}"
    return f"{minutes} {m_}"


class CellcomDurationText(CellcomEntity, SensorEntity):
    """The same duration as a router sensor, written out in days and hours.

    Home Assistant shows duration sensors as "101 h 5 min" and cannot do days.
    """

    def __init__(self, coordinator, source: CellcomSensorDescription) -> None:
        super().__init__(coordinator, f"{source.key}_text", "sensor")
        self._source = source
        self._attr_icon = source.icon
        self._attr_entity_category = source.entity_category

    @property
    def _seconds(self) -> float | None:
        return self._source.value_fn(self._info, self._open)

    @property
    def available(self) -> bool:
        return super().available and self._seconds is not None

    @property
    def native_value(self) -> str | None:
        seconds = self._seconds
        if seconds is None:
            return None
        # the value follows the system language, like Home Assistant's own
        # "102 ч 17 мин"; the names setting changes only the names
        return _duration_text(seconds, str(self.hass.config.language).startswith("ru"))
