"""Set up a BlueBubbles server from the UI: URL and password, checked before saving."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_PASSWORD, CONF_URL
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import BlueBubblesAuthError, BlueBubblesClient, BlueBubblesConnectionError
from .const import DEFAULT_PORT, DOMAIN, LOGGER

if TYPE_CHECKING:
    from collections.abc import Mapping

PASSWORD_SELECTOR = selector.TextSelector(
    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
)


class BlueBubblesConfigFlow(ConfigFlow, domain=DOMAIN):
    """Config flow for BlueBubbles Server."""

    VERSION = 1

    async def _check(
        self, url: str, password: str
    ) -> tuple[dict[str, Any], dict[str, str]]:
        """Return (server info, errors)."""
        client = BlueBubblesClient(url, password, async_get_clientsession(self.hass))
        try:
            return await client.server_info(), {}
        except BlueBubblesAuthError:
            return {}, {"base": "invalid_auth"}
        except BlueBubblesConnectionError:
            return {}, {"base": "cannot_connect"}
        except Exception:  # noqa: BLE001
            LOGGER.exception("Unexpected error checking the BlueBubbles server")
            return {}, {"base": "unknown"}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the server URL and password."""
        errors: dict[str, str] = {}
        if user_input is not None:
            url = user_input[CONF_URL].strip().rstrip("/")
            info, errors = await self._check(url, user_input[CONF_PASSWORD])
            if not errors:
                # computer_id is user@host of the Mac; it survives an IP change
                await self.async_set_unique_id(info.get("computer_id") or url)
                self._abort_if_unique_id_configured(updates={CONF_URL: url})
                title = (
                    (info.get("computer_id") or url)
                    .split("@")[-1]
                    .removesuffix(".local")
                )
                return self.async_create_entry(
                    title=f"BlueBubbles {title}",
                    data={CONF_URL: url, CONF_PASSWORD: user_input[CONF_PASSWORD]},
                )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Required(CONF_URL): selector.TextSelector(
                            selector.TextSelectorConfig(
                                type=selector.TextSelectorType.URL
                            )
                        ),
                        vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR,
                    }
                ),
                {CONF_URL: f"http://:{DEFAULT_PORT}", **(user_input or {})},
            ),
            errors=errors,
        )

    async def async_step_reauth(
        self,
        entry_data: Mapping[str, Any],  # noqa: ARG002
    ) -> ConfigFlowResult:
        """Start reauth when the saved password stops working."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the new password."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            _, errors = await self._check(
                entry.data[CONF_URL], user_input[CONF_PASSWORD]
            )
            if not errors:
                return self.async_update_reload_and_abort(
                    entry, data_updates={CONF_PASSWORD: user_input[CONF_PASSWORD]}
                )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR}),
            description_placeholders={"url": entry.data[CONF_URL]},
            errors=errors,
        )
