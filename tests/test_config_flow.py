"""Config flow: setup, errors, duplicates, reauth."""

from __future__ import annotations

import aiohttp
from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResultType

from custom_components.bluebubbles_server.const import DOMAIN

from .conftest import INFO, PW, URL, serve


async def _start(hass):
    return await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )


async def test_user_creates_entry(hass, aioclient_mock):
    serve(aioclient_mock)
    result = await _start(hass)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"url": URL + "/", "password": PW}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "BlueBubbles Mac-mini"
    assert result["data"] == {"url": URL, "password": PW}
    assert result["result"].unique_id == INFO["computer_id"]


async def test_user_errors_then_duplicate(hass, aioclient_mock, entry):
    serve(aioclient_mock, status=401)
    result = await _start(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"url": URL, "password": "bad"}
    )
    assert result["errors"] == {"base": "invalid_auth"}

    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{URL}/api/v1/server/info", exc=aiohttp.ClientError)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"url": URL, "password": PW}
    )
    assert result["errors"] == {"base": "cannot_connect"}

    entry.add_to_hass(hass)
    serve(aioclient_mock)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"url": URL, "password": PW}
    )
    assert (
        result["type"] is FlowResultType.ABORT
        and result["reason"] == "already_configured"
    )


async def test_reauth(hass, aioclient_mock, entry):
    entry.add_to_hass(hass)
    serve(aioclient_mock)
    result = await entry.start_reauth_flow(hass)
    assert result["step_id"] == "reauth_confirm"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"password": "new"}
    )
    assert (
        result["type"] is FlowResultType.ABORT
        and result["reason"] == "reauth_successful"
    )
    assert entry.data["password"] == "new"
    await hass.async_block_till_done()  # the reload after reauth
    assert await hass.config_entries.async_unload(entry.entry_id)
