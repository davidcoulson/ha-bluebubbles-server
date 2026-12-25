"""BlueBubbles Server: is the iMessage bridge Mac up and signed in."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.const import CONF_PASSWORD, CONF_URL, Platform
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from . import hot_reload
from .api import BlueBubblesClient
from .coordinator import BlueBubblesCoordinator

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .data import BlueBubblesConfigEntry

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: BlueBubblesConfigEntry) -> bool:
    """Connect, poll once, then add the entities."""
    hot_reload.async_register(hass)
    client = BlueBubblesClient(
        entry.data[CONF_URL], entry.data[CONF_PASSWORD], async_get_clientsession(hass)
    )
    coordinator = BlueBubblesCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await hot_reload.async_setup_entry_done(hass)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: BlueBubblesConfigEntry
) -> bool:
    """Remove the entities."""
    if ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hot_reload.unload_entry_done(hass, entry)
    return ok
