"""Sensors: iMessage account and message counts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import EntityCategory

from .entity import BlueBubblesEntity

if TYPE_CHECKING:
    from collections.abc import Callable

    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

    from .coordinator import BlueBubblesCoordinator, BlueBubblesData
    from .data import BlueBubblesConfigEntry

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class BlueBubblesSensorDescription(SensorEntityDescription):
    """How to read one sensor from a poll."""

    value: Callable[[BlueBubblesData], Any]


DESCRIPTIONS = (
    BlueBubblesSensorDescription(
        key="imessage_account",
        translation_key="imessage_account",
        entity_category=EntityCategory.DIAGNOSTIC,
        value=lambda d: d.info.get("detected_imessage"),
    ),
    BlueBubblesSensorDescription(
        key="messages",
        translation_key="messages",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value=lambda d: d.totals.get("messages"),
    ),
    BlueBubblesSensorDescription(
        key="chats",
        translation_key="chats",
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value=lambda d: d.totals.get("chats"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,  # noqa: ARG001
    entry: BlueBubblesConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the server's sensors."""
    async_add_entities(BlueBubblesSensor(entry.runtime_data, d) for d in DESCRIPTIONS)


class BlueBubblesSensor(BlueBubblesEntity, SensorEntity):
    """A value from the last poll."""

    entity_description: BlueBubblesSensorDescription

    def __init__(
        self,
        coordinator: BlueBubblesCoordinator,
        description: BlueBubblesSensorDescription,
    ) -> None:
        """Set up from a description."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        """Read the value from the last poll."""
        return self.entity_description.value(self.coordinator.data)
