"""Base entity: every entity belongs to the one server device."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import BlueBubblesCoordinator


class BlueBubblesEntity(CoordinatorEntity[BlueBubblesCoordinator]):
    """Shared device info and unique ID prefix."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: BlueBubblesCoordinator, key: str) -> None:
        """Key is the entity description key."""
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.unique_id}_{key}"
        info = coordinator.data.info
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id)},
            name=entry.title,
            manufacturer="BlueBubbles",
            model="BlueBubbles Server",
            sw_version=info.get("server_version"),
            hw_version=f"macOS {info['os_version']}"
            if info.get("os_version")
            else None,
            configuration_url=entry.data["url"],
        )
