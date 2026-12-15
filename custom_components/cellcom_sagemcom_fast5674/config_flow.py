"""Config flow for Sagemcom FAST5674."""

from __future__ import annotations

from typing import Any

import aiohttp
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_create_clientsession
from homeassistant.data_entry_flow import section
from homeassistant.helpers.selector import (
    BooleanSelector,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import CellcomApi, CellcomAuthError, CellcomError
from .const import (
    CONF_HIDE_PRIVATE,
    CONF_NAMES_LANGUAGE,
    CONF_PAUSE_LOGIN,
    CONF_PING_HOST,
    CONF_Q_EXCELLENT,
    CONF_Q_GOOD,
    CONF_Q_WEAK,
    CONF_SKIP_UPLOAD,
    CONF_UPLOAD_ATTEMPTS,
    CONF_DOWNLOAD_URL,
    CONF_UPLOAD_URL,
    DEFAULT_UPLOAD_ATTEMPTS,
    CONF_SPEEDTEST_EVERY,
    CONF_UPLOAD_SIZE,
    CONF_WATCHDOG,
    DEFAULT_PING_HOST,
    DEFAULT_Q_EXCELLENT,
    DEFAULT_Q_GOOD,
    DEFAULT_Q_WEAK,
    DEFAULT_UPLOAD_SIZE,
    UPLOAD_SIZES,
    CONF_DETAIL_INTERVAL,
    CONF_SCAN_INTERVAL,
    DEFAULT_DETAIL_INTERVAL,
    MAX_DETAIL_INTERVAL,
    MIN_DETAIL_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)


def _schema(defaults: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            # empty for a new router; prefilled only when reconfiguring
            vol.Required(
                CONF_HOST, description={"suggested_value": defaults.get(CONF_HOST)}
            ): str,
            vol.Required(
                CONF_USERNAME, description={"suggested_value": defaults.get(CONF_USERNAME)}
            ): str,
            vol.Required(CONF_PASSWORD, default=defaults.get(CONF_PASSWORD, "")): TextSelector(
                TextSelectorConfig(type=TextSelectorType.PASSWORD)
            ),
        }
    )


class CellcomConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow."""

    VERSION = 1

    async def _validate(self, data: dict[str, Any]) -> tuple[str | None, dict[str, str]]:
        session = async_create_clientsession(self.hass, cookie_jar=aiohttp.DummyCookieJar())
        api = CellcomApi(session, data[CONF_HOST], data[CONF_USERNAME], data[CONF_PASSWORD])
        try:
            opn = await api.get_open()
        except CellcomError:
            return None, {"base": "cannot_connect"}
        try:
            await api.test_login()
        except CellcomAuthError:
            return None, {"base": "invalid_auth"}
        except CellcomError:
            return None, {"base": "cannot_connect"}
        return (opn.get("serial") or opn.get("serial_number") or data[CONF_HOST]), {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            unique, errors = await self._validate(user_input)
            if not errors:
                await self.async_set_unique_id(unique)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title="Sagemcom F@st 5674", data=user_input)
        return self.async_show_form(
            step_id="user", data_schema=_schema(user_input or {}), errors=errors
        )

    async def async_step_reauth(self, entry_data: dict[str, Any]) -> ConfigFlowResult:
        """The router rejected the saved password."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            data = {**entry.data, CONF_PASSWORD: user_input[CONF_PASSWORD]}
            _, errors = await self._validate(data)
            if not errors:
                return self.async_update_reload_and_abort(entry, data=data)
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_PASSWORD): TextSelector(
                        TextSelectorConfig(type=TextSelectorType.PASSWORD)
                    )
                }
            ),
            description_placeholders={"host": entry.data.get(CONF_HOST, "")},
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            _, errors = await self._validate(user_input)
            if not errors:
                return self.async_update_reload_and_abort(entry, data=user_input)
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=_schema(user_input or dict(entry.data)),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry) -> OptionsFlow:
        return CellcomOptionsFlow()


class CellcomOptionsFlow(OptionsFlow):
    """Connection, polling, speed test, privacy and optics settings."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        entry = self.config_entry
        errors: dict[str, str] = {}
        if user_input is not None:
            flat: dict[str, Any] = {}
            for part in user_input.values():
                flat.update(part)
            conn = {k: flat.pop(k) for k in (CONF_HOST, CONF_USERNAME, CONF_PASSWORD)}
            conn[CONF_HOST] = str(conn[CONF_HOST]).strip()
            flat[CONF_PING_HOST] = str(flat.get(CONF_PING_HOST) or DEFAULT_PING_HOST).strip()
            for key in (CONF_DOWNLOAD_URL, CONF_UPLOAD_URL):
                flat[key] = str(flat.get(key) or "").strip()
            if flat.pop("quality_reset", False):
                flat[CONF_Q_EXCELLENT] = DEFAULT_Q_EXCELLENT
                flat[CONF_Q_GOOD] = DEFAULT_Q_GOOD
                flat[CONF_Q_WEAK] = DEFAULT_Q_WEAK
            if not (flat[CONF_Q_EXCELLENT] > flat[CONF_Q_GOOD] > flat[CONF_Q_WEAK]):
                errors["base"] = "thresholds_order"
            if not errors and any(conn[k] != entry.data.get(k) for k in conn):
                session = async_create_clientsession(
                    self.hass, cookie_jar=aiohttp.DummyCookieJar()
                )
                api = CellcomApi(session, conn[CONF_HOST], conn[CONF_USERNAME], conn[CONF_PASSWORD])
                try:
                    await api.get_open()
                    await api.test_login()
                except CellcomAuthError:
                    errors["base"] = "invalid_auth"
                except CellcomError:
                    errors["base"] = "cannot_connect"
            if not errors:
                if any(conn[k] != entry.data.get(k) for k in conn):
                    # one update for login and options, so the entry reloads once
                    self.hass.config_entries.async_update_entry(
                        entry, data={**entry.data, **conn}, options=flat
                    )
                return self.async_create_entry(data=flat)
            values = {**flat, **conn}
        else:
            o = entry.options
            values = {
                CONF_HOST: entry.data.get(CONF_HOST, ""),
                CONF_USERNAME: entry.data.get(CONF_USERNAME, ""),
                CONF_PASSWORD: entry.data.get(CONF_PASSWORD, ""),
                CONF_SCAN_INTERVAL: o.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                CONF_DETAIL_INTERVAL: o.get(CONF_DETAIL_INTERVAL, DEFAULT_DETAIL_INTERVAL),
                CONF_PAUSE_LOGIN: o.get(CONF_PAUSE_LOGIN, False),
                CONF_PING_HOST: o.get(CONF_PING_HOST, DEFAULT_PING_HOST),
                CONF_UPLOAD_SIZE: o.get(CONF_UPLOAD_SIZE, DEFAULT_UPLOAD_SIZE),
                CONF_SKIP_UPLOAD: o.get(CONF_SKIP_UPLOAD, False),
                CONF_UPLOAD_ATTEMPTS: o.get(CONF_UPLOAD_ATTEMPTS, DEFAULT_UPLOAD_ATTEMPTS),
                CONF_DOWNLOAD_URL: o.get(CONF_DOWNLOAD_URL, ""),
                CONF_UPLOAD_URL: o.get(CONF_UPLOAD_URL, ""),
                CONF_HIDE_PRIVATE: o.get(CONF_HIDE_PRIVATE, False),
                CONF_NAMES_LANGUAGE: o.get(CONF_NAMES_LANGUAGE, "system"),
                CONF_SPEEDTEST_EVERY: o.get(CONF_SPEEDTEST_EVERY, 0),
                CONF_WATCHDOG: o.get(CONF_WATCHDOG, 0),
                CONF_Q_EXCELLENT: o.get(CONF_Q_EXCELLENT, DEFAULT_Q_EXCELLENT),
                CONF_Q_GOOD: o.get(CONF_Q_GOOD, DEFAULT_Q_GOOD),
                CONF_Q_WEAK: o.get(CONF_Q_WEAK, DEFAULT_Q_WEAK),
            }

        ru = str(self.hass.config.language).startswith("ru")
        units = {"s": "с.", "min": "мин.", "h": "ч."} if ru else {}

        def _num(lo: float, hi: float, step: float, unit: str) -> NumberSelector:
            unit = units.get(unit, unit)
            return NumberSelector(
                NumberSelectorConfig(
                    min=lo, max=hi, step=step, unit_of_measurement=unit,
                    mode=NumberSelectorMode.BOX,
                )
            )

        def _int(sel):
            return vol.All(sel, vol.Coerce(int))

        v = values
        schema = vol.Schema(
            {
                vol.Required("connection"): section(
                    vol.Schema(
                        {
                            vol.Required(CONF_HOST, default=v[CONF_HOST]): TextSelector(),
                            vol.Required(CONF_USERNAME, default=v[CONF_USERNAME]): TextSelector(),
                            vol.Required(CONF_PASSWORD, default=v[CONF_PASSWORD]): TextSelector(
                                TextSelectorConfig(type=TextSelectorType.PASSWORD)
                            ),
                        }
                    ),
                    {"collapsed": False},
                ),
                vol.Required("polling"): section(
                    vol.Schema(
                        {
                            vol.Required(CONF_SCAN_INTERVAL, default=v[CONF_SCAN_INTERVAL]): _int(
                                _num(MIN_SCAN_INTERVAL, MAX_SCAN_INTERVAL, 5, "s")
                            ),
                            vol.Required(CONF_DETAIL_INTERVAL, default=v[CONF_DETAIL_INTERVAL]): _int(
                                _num(MIN_DETAIL_INTERVAL, MAX_DETAIL_INTERVAL, 30, "s")
                            ),
                            vol.Required(CONF_PAUSE_LOGIN, default=v[CONF_PAUSE_LOGIN]): BooleanSelector(),
                        }
                    ),
                    {"collapsed": False},
                ),
                vol.Required("speedtest"): section(
                    vol.Schema(
                        {
                            vol.Required(CONF_PING_HOST, default=v[CONF_PING_HOST]): TextSelector(),
                            vol.Required(CONF_UPLOAD_SIZE, default=v[CONF_UPLOAD_SIZE]): SelectSelector(
                                SelectSelectorConfig(
                                    options=UPLOAD_SIZES,
                                    mode=SelectSelectorMode.LIST,
                                    translation_key="upload_size",
                                )
                            ),
                            vol.Required(CONF_SKIP_UPLOAD, default=v[CONF_SKIP_UPLOAD]): BooleanSelector(),
                            # optional: an empty required text field makes the form say
                            # "not all required fields are filled"
                            vol.Optional(
                                CONF_DOWNLOAD_URL,
                                description={"suggested_value": v[CONF_DOWNLOAD_URL]},
                            ): TextSelector(),
                            vol.Optional(
                                CONF_UPLOAD_URL,
                                description={"suggested_value": v[CONF_UPLOAD_URL]},
                            ): TextSelector(),
                            vol.Required(CONF_UPLOAD_ATTEMPTS, default=v[CONF_UPLOAD_ATTEMPTS]): _int(
                                _num(1, 8, 1, "")
                            ),
                        }
                    ),
                    {"collapsed": True},
                ),
                vol.Required("automation"): section(
                    vol.Schema(
                        {
                            vol.Required(CONF_SPEEDTEST_EVERY, default=v[CONF_SPEEDTEST_EVERY]): _int(
                                _num(0, 168, 1, "h")
                            ),
                            vol.Required(CONF_WATCHDOG, default=v[CONF_WATCHDOG]): _int(
                                _num(0, 240, 5, "min")
                            ),
                        }
                    ),
                    {"collapsed": True},
                ),
                vol.Required("interface"): section(
                    vol.Schema(
                        {
                            vol.Required(CONF_NAMES_LANGUAGE, default=v[CONF_NAMES_LANGUAGE]): SelectSelector(
                                SelectSelectorConfig(
                                    options=["system", "english"],
                                    mode=SelectSelectorMode.LIST,
                                    translation_key="names_language",
                                )
                            ),
                        }
                    ),
                    {"collapsed": True},
                ),
                vol.Required("privacy"): section(
                    vol.Schema(
                        {vol.Required(CONF_HIDE_PRIVATE, default=v[CONF_HIDE_PRIVATE]): BooleanSelector()}
                    ),
                    {"collapsed": True},
                ),
                vol.Required("optics"): section(
                    vol.Schema(
                        {
                            vol.Required(CONF_Q_EXCELLENT, default=v[CONF_Q_EXCELLENT]): _num(-25, -8, 0.5, "dBm"),
                            vol.Required(CONF_Q_GOOD, default=v[CONF_Q_GOOD]): _num(-28, -12, 0.5, "dBm"),
                            vol.Required(CONF_Q_WEAK, default=v[CONF_Q_WEAK]): _num(-32, -15, 0.5, "dBm"),
                            vol.Optional("quality_reset", default=False): BooleanSelector(),
                        }
                    ),
                    {"collapsed": True},
                ),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
