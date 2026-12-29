"""Diagnostics download (secrets removed)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant

from .const import CONF_DOWNLOAD_URL, CONF_PING_HOST, CONF_UPLOAD_URL

TO_REDACT = {
    CONF_PASSWORD,
    CONF_USERNAME,
    "host",
    "serial",
    "serialNumber",
    "serial_number",
    "publicIpv4Address",
    "wan_ipv4",
    "mac",
    "macaddress",
    "macAddress",
    # connected devices: names (often people's names) and LAN addresses
    "name",
    "friendlyname",
    "friendlyName",
    "friendlyHostname",
    "hostname",
    "hostName",
    "ip",
    "ipaddress",
    "ipAddress",
    "ip_address",
    "ipv4",
    "ipv4Address",
    "ipv6",
    "ipv6Address",
    "address",
    "lan_ipv4",
    "localIpv4Address",
    # addresses typed in the options
    CONF_PING_HOST,
    CONF_DOWNLOAD_URL,
    CONF_UPLOAD_URL,
    "ssid",
    "ssid_24",
    "ssid_5",
    "unique_id",
    "title",
}


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry) -> dict[str, Any]:
    coordinator = entry.runtime_data
    details = coordinator.details.data if coordinator.details else None
    return async_redact_data(
        {
            "entry": {"data": dict(entry.data), "options": dict(entry.options)},
            "status": coordinator.data,
            "details": details,
            "speedtest": {k: str(v) for k, v in coordinator.speedtest.items()},
        },
        TO_REDACT,
    )
