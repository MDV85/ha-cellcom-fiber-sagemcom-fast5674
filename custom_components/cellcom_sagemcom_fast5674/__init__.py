"""Cellcom Fiber for Sagemcom FAST5674 integration."""

from __future__ import annotations

import aiohttp
import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
)
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_create_clientsession
from homeassistant.helpers.typing import ConfigType

from .api import CellcomApi, CellcomError
from .const import (
    DOMAIN,
    CONF_PAUSE_LOGIN,
    CONF_PING_HOST,
    CONF_SKIP_UPLOAD,
    CONF_UPLOAD_ATTEMPTS,
    CONF_DOWNLOAD_URL,
    CONF_UPLOAD_URL,
    DEFAULT_UPLOAD_ATTEMPTS,
    CONF_UPLOAD_SIZE,
    DEFAULT_PING_HOST,
    DEFAULT_UPLOAD_SIZE,
    CONF_DETAIL_INTERVAL,
    CONF_SCAN_INTERVAL,
    DEFAULT_DETAIL_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
)
from .coordinator import CellcomCoordinator, CellcomDetailCoordinator
from .entity import load_english_names
from .health import CellcomHealth

PLATFORMS = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
    Platform.BUTTON,
    Platform.SELECT,
    Platform.DEVICE_TRACKER,
    Platform.EVENT,
]

type CellcomConfigEntry = ConfigEntry[CellcomCoordinator]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

PING_SCHEMA = vol.Schema(
    {
        vol.Required("host"): cv.string,
        vol.Optional("count", default=4): vol.All(vol.Coerce(int), vol.Range(min=1, max=10)),
        vol.Optional("config_entry_id"): cv.string,
    }
)

GUEST_SCHEMA = vol.Schema(
    {
        vol.Required("band", default="both"): vol.In(["2.4", "5", "both"]),
        vol.Required("minutes", default=120): vol.All(vol.Coerce(int), vol.Range(min=1, max=1440)),
        vol.Optional("config_entry_id"): cv.string,
    }
)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the ping action."""

    async def _ping(call: ServiceCall) -> ServiceResponse:
        entries = [
            e for e in hass.config_entries.async_loaded_entries(DOMAIN)
        ]
        wanted = call.data.get("config_entry_id")
        if wanted:
            entries = [e for e in entries if e.entry_id == wanted]
        if not entries:
            raise ServiceValidationError("No loaded Cellcom router found")
        api = entries[0].runtime_data.api
        try:
            res = await api.ping(call.data["host"], call.data["count"])
        except CellcomError as err:
            raise HomeAssistantError(f"Router error: {err}") from err
        return {
            "host": call.data["host"],
            "average_ms": res.get("ping"),
            "min_ms": res.get("ping_min"),
            "max_ms": res.get("ping_max"),
            "packet_loss_percent": res.get("ping_loss"),
        }

    async def _guest_timer(call: ServiceCall) -> None:
        entries = list(hass.config_entries.async_loaded_entries(DOMAIN))
        wanted = call.data.get("config_entry_id")
        if wanted:
            entries = [e for e in entries if e.entry_id == wanted]
        if not entries:
            raise ServiceValidationError("No loaded Cellcom router found")
        await entries[0].runtime_data.health.async_guest_timer(
            call.data["band"], call.data["minutes"]
        )

    hass.services.async_register(DOMAIN, "guest_wifi_timer", _guest_timer, schema=GUEST_SCHEMA)
    hass.services.async_register(
        DOMAIN, "ping", _ping, schema=PING_SCHEMA, supports_response=SupportsResponse.ONLY
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: CellcomConfigEntry) -> bool:
    if entry.title in (
        "Cellcom FAST5674",
        "Cellcom Fiber for Sagemcom FAST5674",
        "Sagemcom FAST5674",
        "Sagemcom F@ST5674",
    ):
        hass.config_entries.async_update_entry(entry, title="Sagemcom F@st 5674")
    session = async_create_clientsession(hass, cookie_jar=aiohttp.DummyCookieJar())
    api = CellcomApi(
        session,
        entry.data[CONF_HOST],
        entry.data[CONF_USERNAME],
        entry.data[CONF_PASSWORD],
    )
    opts = entry.options
    api.ping_host = opts.get(CONF_PING_HOST) or DEFAULT_PING_HOST
    api.upload_bytes = int(opts.get(CONF_UPLOAD_SIZE, DEFAULT_UPLOAD_SIZE)) * 1024 * 1024
    api.skip_upload = bool(opts.get(CONF_SKIP_UPLOAD, False))
    api.download_url = str(opts.get(CONF_DOWNLOAD_URL, "") or "").strip()
    api.upload_url = str(opts.get(CONF_UPLOAD_URL, "") or "").strip()
    api.upload_attempts = int(opts.get(CONF_UPLOAD_ATTEMPTS, DEFAULT_UPLOAD_ATTEMPTS))
    interval = entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
    coordinator = CellcomCoordinator(hass, entry, api, interval)
    await coordinator.async_config_entry_first_refresh()
    details = CellcomDetailCoordinator(
        hass,
        entry,
        api,
        entry.options.get(CONF_DETAIL_INTERVAL, DEFAULT_DETAIL_INTERVAL),
    )
    details.paused = bool(opts.get(CONF_PAUSE_LOGIN, False))
    # a failure here must not block the main sensors
    await details.async_refresh()
    coordinator.details = details
    entry.runtime_data = coordinator
    health = CellcomHealth(hass, entry, coordinator)
    await health.async_load()
    coordinator.health = health
    coordinator.en_names = await hass.async_add_executor_job(load_english_names)
    health.async_start()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    _release_empty_devices(hass, entry)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: CellcomConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: CellcomConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


def _release_empty_devices(hass: HomeAssistant, entry: CellcomConfigEntry) -> None:
    """Drop this entry from devices it no longer has any entity on.

    Older versions attached the trackers to devices made by other integrations
    (matched by MAC). Those devices would stay listed as empty.
    """
    devices = dr.async_get(hass)
    entities = er.async_get(hass)
    for dev in dr.async_entries_for_config_entry(devices, entry.entry_id):
        if any(ident[0] == DOMAIN for ident in dev.identifiers):
            continue
        if any(e.config_entry_id == entry.entry_id for e in er.async_entries_for_device(entities, dev.id)):
            continue
        devices.async_update_device(dev.id, remove_config_entry_id=entry.entry_id)


async def async_remove_config_entry_device(
    hass: HomeAssistant, entry: CellcomConfigEntry, device_entry: dr.DeviceEntry
) -> bool:
    """Allow deleting any device of the router except the router itself."""
    router_id = (DOMAIN, entry.unique_id or entry.entry_id)
    return router_id not in device_entry.identifiers
