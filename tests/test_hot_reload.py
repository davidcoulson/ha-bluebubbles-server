"""reload_code is registered and reloads a loaded entry (the helper has its own tests upstream)."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntryState

from custom_components.bluebubbles_server.const import DOMAIN

from .conftest import serve


async def test_reload_code(hass, aioclient_mock, entry):
    serve(aioclient_mock)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.services.has_service(DOMAIN, "reload_code")

    await hass.services.async_call(DOMAIN, "reload_code", {}, blocking=True)
    await hass.async_block_till_done()

    assert entry.state is ConfigEntryState.LOADED
