"""Binary sensors: server reachable, iMessage signed in, Private API, helper, update."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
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
class BlueBubblesBinaryDescription(BinarySensorEntityDescription):
    """How to read one binary sensor from a poll."""

    is_on: Callable[[BlueBubblesData], bool | None]


DESCRIPTIONS = (
    BlueBubblesBinaryDescription(
        key="imessage",
        translation_key="imessage",
        is_on=lambda d: bool(d.info.get("detected_imessage")),
    ),
    BlueBubblesBinaryDescription(
        key="private_api",
        translation_key="private_api",
        entity_category=EntityCategory.DIAGNOSTIC,
        is_on=lambda d: d.info.get("private_api"),
    ),
    BlueBubblesBinaryDescription(
        key="helper",
        translation_key="helper",
        entity_category=EntityCategory.DIAGNOSTIC,
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_registry_enabled_default=False,
        is_on=lambda d: d.info.get("helper_connected"),
    ),
    BlueBubblesBinaryDescription(
        key="update",
        translation_key="update",
        entity_category=EntityCategory.DIAGNOSTIC,
        device_class=BinarySensorDeviceClass.UPDATE,
        is_on=lambda d: d.update.get("available"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,  # noqa: ARG001
    entry: BlueBubblesConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the server's binary sensors."""
    coordinator = entry.runtime_data
    async_add_entities(
        [ServerBinarySensor(coordinator)]
        + [BlueBubblesBinarySensor(coordinator, d) for d in DESCRIPTIONS]
    )


class BlueBubblesBinarySensor(BlueBubblesEntity, BinarySensorEntity):
    """A value from the last poll."""

    entity_description: BlueBubblesBinaryDescription

    def __init__(
        self,
        coordinator: BlueBubblesCoordinator,
        description: BlueBubblesBinaryDescription,
    ) -> None:
        """Set up from a description."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        """Read the value from the last poll."""
        return self.entity_description.is_on(self.coordinator.data)


class ServerBinarySensor(BlueBubblesEntity, BinarySensorEntity):
    """
    On while the server answers.

    Off (not unavailable) when it does not, so alerts can trigger on it.
    """

    _attr_translation_key = "server"
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    def __init__(self, coordinator: BlueBubblesCoordinator) -> None:
        """One per server."""
        super().__init__(coordinator, "server")

    @property
    def available(self) -> bool:
        """Always available: being unreachable is the state it reports."""
        return True

    @property
    def is_on(self) -> bool:
        """Whether the last poll succeeded."""
        return self.coordinator.last_update_success
