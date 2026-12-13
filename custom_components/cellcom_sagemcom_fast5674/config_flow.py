"""Config flow for Sagemcom FAST5674."""

from __future__ import annotations

from typing import Any

import aiohttp
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_create_clientsession
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import CellcomApi, CellcomAuthError, CellcomError
from .const import (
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
    """Login and polling intervals."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        entry = self.config_entry
        errors: dict[str, str] = {}
        if user_input is not None:
            username = user_input.pop(CONF_USERNAME)
            password = user_input.pop(CONF_PASSWORD)
            if username != entry.data.get(CONF_USERNAME) or password != entry.data.get(
                CONF_PASSWORD
            ):
                session = async_create_clientsession(
                    self.hass, cookie_jar=aiohttp.DummyCookieJar()
                )
                api = CellcomApi(session, entry.data[CONF_HOST], username, password)
                try:
                    await api.test_login()
                except CellcomAuthError:
                    errors["base"] = "invalid_auth"
                except CellcomError:
                    errors["base"] = "cannot_connect"
                if not errors:
                    self.hass.config_entries.async_update_entry(
                        entry,
                        data={**entry.data, CONF_USERNAME: username, CONF_PASSWORD: password},
                    )
            if not errors:
                return self.async_create_entry(data=user_input)
            user_input[CONF_USERNAME] = username
            user_input[CONF_PASSWORD] = password

        values = user_input or {
            CONF_USERNAME: entry.data.get(CONF_USERNAME, ""),
            CONF_PASSWORD: entry.data.get(CONF_PASSWORD, ""),
            CONF_SCAN_INTERVAL: entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
            CONF_DETAIL_INTERVAL: entry.options.get(CONF_DETAIL_INTERVAL, DEFAULT_DETAIL_INTERVAL),
        }

        def _seconds(lo: int, hi: int, step: int) -> NumberSelector:
            return NumberSelector(
                NumberSelectorConfig(
                    min=lo, max=hi, step=step, unit_of_measurement="s",
                    mode=NumberSelectorMode.BOX,
                )
            )

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_USERNAME, default=values[CONF_USERNAME]): TextSelector(),
                    vol.Required(CONF_PASSWORD, default=values[CONF_PASSWORD]): TextSelector(
                        TextSelectorConfig(type=TextSelectorType.PASSWORD)
                    ),
                    vol.Required(CONF_SCAN_INTERVAL, default=values[CONF_SCAN_INTERVAL]): vol.All(
                        _seconds(MIN_SCAN_INTERVAL, MAX_SCAN_INTERVAL, 5), vol.Coerce(int)
                    ),
                    vol.Required(
                        CONF_DETAIL_INTERVAL, default=values[CONF_DETAIL_INTERVAL]
                    ): vol.All(_seconds(MIN_DETAIL_INTERVAL, MAX_DETAIL_INTERVAL, 30), vol.Coerce(int)),
                }
            ),
            errors=errors,
        )
