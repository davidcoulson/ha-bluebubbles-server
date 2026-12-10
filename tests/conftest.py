"""Shared fixtures: a fake BlueBubbles server on aioclient_mock."""

from __future__ import annotations

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.bluebubbles_server.const import DOMAIN

URL = "http://10.0.0.5:1234"
PW = "pw-test"
INFO = {
    "computer_id": "house@Mac-mini.local",
    "os_version": "27.2.1",
    "server_version": "1.9.12",
    "private_api": False,
    "helper_connected": False,
    "detected_imessage": "house@example.com",
    "local_ipv4s": ["10.0.0.5"],
}
TOTALS = {"handles": 2, "messages": 13, "chats": 2, "attachments": 0}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Load custom_components/ in every test."""
    return


def serve(aioclient_mock, info=INFO, status=200, update=False):
    """Answer the three endpoints the integration polls."""
    aioclient_mock.clear_requests()
    for path, data in (
        ("server/info", info),
        ("server/statistics/totals", TOTALS),
        ("server/update/check", {"available": update}),
    ):
        aioclient_mock.get(
            f"{URL}/api/v1/{path}", status=status, json={"status": status, "data": data}
        )


@pytest.fixture
def entry():
    """A saved config entry for the fake server."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="BlueBubbles Mac-mini",
        unique_id=INFO["computer_id"],
        data={"url": URL, "password": PW},
    )
