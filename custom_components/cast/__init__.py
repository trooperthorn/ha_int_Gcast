# Derived from homeassistant/components/cast/__init__.py in Home Assistant Core
# release 2026.9.2 (https://github.com/home-assistant/core), licensed under the
# Apache License 2.0. This file was modified in this repository; see NOTICE.md.
"""Component to embed Google Cast."""

from dataclasses import dataclass, field
from typing import Protocol
from uuid import UUID

from homeassistant.components.media_player.browse_media import BrowseMedia
from homeassistant.components.media_player.const import MediaType
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv, device_registry as dr
from homeassistant.helpers.integration_platform import LazyIntegrationPlatforms
from homeassistant.helpers.typing import ConfigType
from pychromecast import Chromecast
from pychromecast.controllers.multizone import MultizoneManager
from pychromecast.discovery import CastBrowser

from . import home_assistant_cast
from .const import DOMAIN
from .coordinator import CastProbeCoordinator
from .discovery import async_stop_internal_discovery, config_entry_updated
from .health import DeliveryLedger
from .issues import RepairManager
from .services import async_setup_services
from .topology import TopologyTracker

PLATFORMS = [Platform.MEDIA_PLAYER, Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type CastConfigEntry = ConfigEntry[CastRuntimeData]


@dataclass
class CastRuntimeData:
    """Runtime data for the Cast integration."""

    cast_platforms: LazyIntegrationPlatforms[CastProtocol]
    unknown_models: dict[str | None, tuple[str | None, str | None]] = field(
        default_factory=dict
    )
    added_cast_devices: set[UUID] = field(default_factory=set)
    browser: CastBrowser | None = None
    multizone_manager: MultizoneManager | None = None
    ledger: DeliveryLedger | None = None
    coordinator: CastProbeCoordinator | None = None
    topology: TopologyTracker | None = None
    repairs: RepairManager | None = None
    added_health_devices: set[UUID] = field(default_factory=set)
    unsub_discovery_stop: CALLBACK_TYPE | None = None

    def get_ledger(self, hass: HomeAssistant, entry: CastConfigEntry) -> DeliveryLedger:
        """Return the delivery ledger, creating it on first use."""
        if self.ledger is None:
            self.ledger = DeliveryLedger(hass, entry)
        return self.ledger


@callback
def _process_cast_platform(
    hass: HomeAssistant, integration_domain: str, platform: CastProtocol
) -> CastProtocol:
    """Process a cast platform."""
    if (
        not hasattr(platform, "async_get_media_browser_root_object")
        or not hasattr(platform, "async_browse_media")
        or not hasattr(platform, "async_play_media")
    ):
        raise HomeAssistantError(f"Invalid cast platform {platform}")
    return platform


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the integration's actions."""
    async_setup_services(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: CastConfigEntry) -> bool:
    """Set up Cast from a config entry."""
    entry.runtime_data = CastRuntimeData(
        cast_platforms=LazyIntegrationPlatforms(hass, DOMAIN, _process_cast_platform)
    )
    ledger = entry.runtime_data.get_ledger(hass, entry)
    entry.runtime_data.topology = TopologyTracker(hass, entry)
    entry.runtime_data.repairs = RepairManager(hass, entry)
    await entry.runtime_data.repairs.async_load()
    entry.runtime_data.coordinator = CastProbeCoordinator(hass, entry, ledger)
    entry.async_on_unload(entry.add_update_listener(config_entry_updated))
    await home_assistant_cast.async_setup_ha_cast(hass, entry)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: CastConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        await async_stop_internal_discovery(hass, entry)
        if entry.runtime_data.coordinator is not None:
            entry.runtime_data.coordinator.async_shutdown_probes()
            await entry.runtime_data.coordinator.async_shutdown()
        if entry.runtime_data.repairs is not None:
            entry.runtime_data.repairs.async_shutdown()
            await entry.runtime_data.repairs.async_flush()
        if entry.runtime_data.ledger is not None:
            entry.runtime_data.ledger.async_shutdown()
    return unload_ok


class CastProtocol(Protocol):
    """Define the format of cast platforms."""

    async def async_get_media_browser_root_object(
        self, hass: HomeAssistant, cast_type: str
    ) -> list[BrowseMedia]:
        """Create a list of root objects for media browsing."""

    async def async_browse_media(
        self,
        hass: HomeAssistant,
        media_content_type: MediaType | str,
        media_content_id: str,
        cast_type: str,
    ) -> BrowseMedia | None:
        """Browse media.

        Return a BrowseMedia object or None if the media does not belong to
        this platform.
        """

    async def async_play_media(
        self,
        hass: HomeAssistant,
        cast_entity_id: str,
        chromecast: Chromecast,
        media_type: MediaType | str,
        media_id: str,
    ) -> bool:
        """Play media.

        Return True if the media is played by the platform, False if not.
        """


async def async_remove_entry(hass: HomeAssistant, entry: CastConfigEntry) -> None:
    """Remove Home Assistant Cast user."""
    await home_assistant_cast.async_remove_user(hass, entry)


async def async_remove_config_entry_device(
    hass: HomeAssistant, config_entry: CastConfigEntry, device_entry: dr.AnyDeviceEntry
) -> bool:
    """Remove cast config entry from a device.

    The actual cleanup is done in CastMediaPlayerEntity.async_will_remove_from_hass.
    """
    return True
