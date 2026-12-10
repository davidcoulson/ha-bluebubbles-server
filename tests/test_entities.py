"""Entities follow the server; Server goes off, not unavailable, when it is down."""

from __future__ import annotations

import aiohttp
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import entity_registry as er

from custom_components.bluebubbles_server.diagnostics import (
    async_get_config_entry_diagnostics,
)

from .conftest import URL, serve


def _id(hass, key):
    return er.async_get(hass).async_get_entity_id(
        "binary_sensor"
        if key in ("server", "imessage", "update", "private_api")
        else "sensor",
        "bluebubbles_server",
        f"house@Mac-mini.local_{key}",
    )


async def test_states_and_outage(hass, aioclient_mock, entry):
    serve(aioclient_mock)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(_id(hass, "server")).state == "on"
    assert hass.states.get(_id(hass, "imessage")).state == "on"
    assert hass.states.get(_id(hass, "update")).state == "off"
    assert hass.states.get(_id(hass, "messages")).state == "13"
    assert hass.states.get(_id(hass, "imessage_account")).state == "house@example.com"

    # Messages signed out: server still up, iMessage off
    serve(
        aioclient_mock,
        info={"computer_id": "house@Mac-mini.local", "detected_imessage": None},
    )
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get(_id(hass, "imessage")).state == "off"

    # server gone: Server off, the rest unavailable
    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{URL}/api/v1/server/info", exc=aiohttp.ClientError)
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get(_id(hass, "server")).state == "off"
    assert hass.states.get(_id(hass, "imessage")).state == "unavailable"

    diag = await async_get_config_entry_diagnostics(hass, entry)
    assert diag["entry"]["password"] == "**REDACTED**"

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_bad_password_starts_reauth(hass, aioclient_mock, entry):
    serve(aioclient_mock, status=401)
    entry.add_to_hass(hass)
    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_ERROR
    assert any(
        f["context"]["source"] == "reauth"
        for f in hass.config_entries.flow.async_progress()
    )


async def test_not_ready_when_down(hass, aioclient_mock, entry):
    aioclient_mock.get(f"{URL}/api/v1/server/info", status=500)
    entry.add_to_hass(hass)
    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY
