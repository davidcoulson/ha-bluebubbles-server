"""Diagnostics with the password, account and addresses removed."""

from __future__ import annotations

from dataclasses import asdict
from typing import TYPE_CHECKING, Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_PASSWORD

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .data import BlueBubblesConfigEntry

TO_REDACT = {
    CONF_PASSWORD,
    "detected_imessage",
    "detected_icloud",
    "computer_id",
    "local_ipv4s",
    "local_ipv6s",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant,  # noqa: ARG001
    entry: BlueBubblesConfigEntry,
) -> dict[str, Any]:
    """Entry data and the last poll."""
    return async_redact_data(
        {"entry": dict(entry.data), "data": asdict(entry.runtime_data.data)}, TO_REDACT
    )
