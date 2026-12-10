"""Polls the BlueBubbles server once a minute."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import BlueBubblesAuthError, BlueBubblesClient, BlueBubblesError
from .const import DOMAIN, LOGGER, SCAN_INTERVAL

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .data import BlueBubblesConfigEntry


@dataclass
class BlueBubblesData:
    """One poll's worth of server state."""

    info: dict[str, Any]
    totals: dict[str, Any]
    update: dict[str, Any]


class BlueBubblesCoordinator(DataUpdateCoordinator[BlueBubblesData]):
    """Fetches server info, totals and the update check together."""

    config_entry: BlueBubblesConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: BlueBubblesConfigEntry,
        client: BlueBubblesClient,
    ) -> None:
        """Poll every SCAN_INTERVAL."""
        super().__init__(
            hass, LOGGER, config_entry=entry, name=DOMAIN, update_interval=SCAN_INTERVAL
        )
        self.client = client

    async def _async_update_data(self) -> BlueBubblesData:
        try:
            info, totals, update = await asyncio.gather(
                self.client.server_info(),
                self.client.totals(),
                self.client.update_check(),
            )
        except BlueBubblesAuthError as err:
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN, translation_key="auth_failed"
            ) from err
        except BlueBubblesError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="cannot_connect",
                translation_placeholders={"error": str(err)},
            ) from err
        return BlueBubblesData(info, totals, update)
