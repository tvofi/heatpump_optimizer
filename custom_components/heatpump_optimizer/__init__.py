"""Heat Pump Cost Optimizer integration for Home Assistant.

This integration optimizes heat pump operation to minimize electricity costs
using Model Predictive Control (MPC). It reads electricity prices from Tibber
or a price entity, and forecasts from Home Assistant weather entities.

The optimization accounts for:
- Thermal mass of slab floor heating (slow response)
- Weather-dependent heat loss
- COP variation with outdoor temperature
- Pre-heating before expensive periods
- Temperature setback during expensive periods
"""
from __future__ import annotations

import importlib
import logging
from collections.abc import Mapping
from types import ModuleType
from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er
from homeassistant.loader import async_get_integration
from homeassistant.util import dt as dt_util

from .const import (
    CONF_COMFORT_WEIGHT_OLD_SCALE,
    CONFIG_ENTRY_MINOR_VERSION,
    CONFIG_ENTRY_VERSION,
    DEFAULT_COMFORT_WEIGHT,
    DOMAIN,
)
from .emitters import unknown_kinds
from .entry_config import (
    EntryConfig, placed, repaired, stored_repairs, warn_refused_zone_groups,
)

# Bound here, not loaded lazily. Home Assistant 2026 evaluates
# ``async_setup_entry``'s annotations with ``get_type_hints``, which looks
# this name up on the package during setup. A lazy ``import_module``
# of a relative name (never a ``sys.modules`` key) made that lookup a
# blocking call on the event loop and silenced the #588 probe by
# de-duplicating at ``(integration, file, lineno)``.
#
# Two bindings, one per reader (#953, R4-D10-03). The type checker takes
# the ``TYPE_CHECKING`` branch and sees the alias parametrised over the
# coordinator, so ``entry.runtime_data`` in the three entry points below is
# the coordinator to ``mypy --strict`` rather than ``Any`` behind the PEP
# 696 default a bare ``ConfigEntry`` carries. Home Assistant takes the
# ``else`` binding: a parametrised runtime alias would put a forward
# reference inside the very name ``get_type_hints`` resolves, and the
# lookup the comment above documents would raise ``NameError`` at setup
# (measured in round 4). The coordinator import stays inside
# ``TYPE_CHECKING``, so importing the package still executes none of the
# coordinator graph the closure note below forbids.
if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerCoordinator

    HeatPumpOptimizerConfigEntry = ConfigEntry[HeatPumpOptimizerCoordinator]
else:
    HeatPumpOptimizerConfigEntry = ConfigEntry

# Importing this package must not execute the coordinator's module graph.
# ``coordinator`` and ``services`` between them pull in nearly every other
# module of the integration -- the count moves whenever a module joins or
# leaves that graph, so it is not written here; the walk that measures it
# is: import the two siblings with PYTHONPATH=tests/hastub, then count the
# ``heatpump_optimizer.`` keys of ``sys.modules`` (59 at the 2026-10-05
# re-derivation, against the 45 this note carried from PR #1252). A plain
# ``from .coordinator import ...`` here would put every one of them inside
# the MEASURED closure of anything that imports the package -- including
# ``tests/stress.py``, whose only production entry points are the solver
# and the models under it. That made a change to the coordinator, the
# frontend or the narrative select a forty-minute stress run the change
# could not affect. Home Assistant reaches everything below through
# ``async_setup``/``async_setup_entry``, which run long after import.


async def _async_lazy(hass: HomeAssistant, module: str) -> ModuleType:
    """``import_module`` off the event loop (#525).

    The job target is ``import_module`` itself. Passing a wrapper made
    Home Assistant's import executor treat the callable as ordinary work
    and run it on the loop -- the A14 report at the wrapper's
    ``import_module`` line, which then de-duplicated the #588 probe on
    2025.2.0.
    """
    return await hass.async_add_import_executor_job(
        importlib.import_module, f".{module}", __package__
    )


_LOGGER = logging.getLogger(__name__)

# Configured through the UI only (``config_flow: true``): YAML under this
# domain is refused with a repair issue rather than silently ignored.
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

PLATFORM_LIST = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.CLIMATE,
    Platform.SWITCH,
    Platform.DATETIME,
]
# Diagnostics is deliberately NOT here. Home Assistant has no
# ``Platform.DIAGNOSTICS``: the diagnostics component discovers
# ``diagnostics.py`` by name when the user asks for a download, and this list
# is only for platforms that set entities up. Naming it here raised
# ``AttributeError: type object 'Platform' has no attribute 'DIAGNOSTICS'``
# at import time, which failed the whole integration's setup (v6.3.1-v6.3.2).


# hass.data key of the one object that legitimately outlives an entry's
# runtime data: the last published plan, carried across ONE reload. Written
# by ``async_unload_entry`` -- after which Home Assistant discards the entry's
# ``runtime_data`` -- and popped by the ``async_setup_entry`` that follows.
# The payload stays the stash so identity pins keep holding; its stamp lives
# under ``_PLAN_HANDOVER_STAMP_KEY``. A record older than one update interval
# is dropped on pop. Never persisted. Everything else an entry needs while
# it is loaded lives on ``entry.runtime_data`` (runtime-data, Bronze).
_PLAN_HANDOVER_KEY = f"{DOMAIN}_plan_handover"
_PLAN_HANDOVER_STAMP_KEY = f"{DOMAIN}_plan_handover_stamped_at"


def _plan_handovers(hass: HomeAssistant) -> dict[str, Any]:
    """The reload handovers by entry id, created on first use."""
    handovers: dict[str, Any] = hass.data.setdefault(_PLAN_HANDOVER_KEY, {})
    return handovers


def _handover_stamps(hass: HomeAssistant) -> dict[str, Any]:
    """When each reload handover was stashed, by entry id."""
    stamps: dict[str, Any] = hass.data.setdefault(_PLAN_HANDOVER_STAMP_KEY, {})
    return stamps


def _handover_interval_minutes(config: Mapping[str, Any]) -> float:
    """The entry's update interval, from the same config the coordinator takes.

    The entry's merged data and options, passed explicitly (#1739): the
    freshness decision below compares an age against the interval the
    coordinator was built with, which is this same mapping, parsed by the
    same declaration (#1745).
    """
    return EntryConfig.from_mapping(config).optimization_interval


def _take_fresh_handover(
    hass: HomeAssistant, entry_id: str, interval_minutes: float
) -> Any | None:
    """Pop the stashed plan if it was stamped inside one update interval."""
    payload = _plan_handovers(hass).pop(entry_id, None)
    stamped_at = _handover_stamps(hass).pop(entry_id, None)
    if payload is None or stamped_at is None:
        return None
    try:
        # #1299: both stamps carry the process-wide ZoneInfo, which CPython
        # subtracts as wall clocks across a DST transition — UTC instants.
        span = dt_util.as_utc(dt_util.now()) - dt_util.as_utc(stamped_at)
        age_min = span.total_seconds() / 60.0
    except (AttributeError, TypeError):
        return None
    if age_min > interval_minutes:
        return None
    return payload


async def async_migrate_entry(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> bool:
    """Migrate a config entry created by an older version of the integration.

    Every option the integration reads is looked up with a default, so older
    entries need only their version stamped forward and their keys placed (7.2).
    An option stored with the wrong type is repaired on the way
    (``entry_config.stored_repairs``): numeric text is stored as its number,
    None is dropped and anything else is stored as its default. Without this
    handler Home Assistant refuses to load entries created before the current
    ``ConfigFlow.VERSION`` and the integration appears broken after an upgrade.
    """
    if entry.version > CONFIG_ENTRY_VERSION:
        # Downgrade: the entry was written by a newer release than this one.
        _LOGGER.error(
            "Config entry version %s is newer than the supported version %s; "
            "downgrade is not supported",
            entry.version,
            CONFIG_ENTRY_VERSION,
        )
        return False

    minor = getattr(entry, "minor_version", 1)
    if entry.version < CONFIG_ENTRY_VERSION or minor < CONFIG_ENTRY_MINOR_VERSION:
        _LOGGER.info(
            "Migrating Heat Pump Optimizer config entry from version %s.%s to %s.%s",
            entry.version,
            minor,
            CONFIG_ENTRY_VERSION,
            CONFIG_ENTRY_MINOR_VERSION,
        )
        effective = {**entry.data, **entry.options}
        repairs = stored_repairs(effective)
        if repairs:
            _LOGGER.warning(
                "Stored options of the wrong type: %s; numeric text is stored as its number, "
                "None is dropped and anything else is stored as its default",
                ", ".join(sorted(repairs)),
            )
        # 7.2+ stores each key in its one place. Placing only moves keys, and
        # on a key in both sides keeps the options value, the one in force,
        # so the effective mapping every reader takes is unchanged.
        effective = repaired(effective, repairs)
        if minor < 4:
            effective = (await _async_lazy(hass, "thermal_model")).store_as_two_tanks(effective)
        if minor < 5 and EntryConfig.from_mapping(effective).comfort_weight != DEFAULT_COMFORT_WEIGHT:
            effective[CONF_COMFORT_WEIGHT_OLD_SCALE] = True
        data, options = placed(effective)
        hass.config_entries.async_update_entry(
            entry,
            data=data,
            options=options,
            version=CONFIG_ENTRY_VERSION,
            minor_version=CONFIG_ENTRY_MINOR_VERSION,
        )

    return True


# Unique-id suffixes of entities removed by later releases, per platform.
# v5.0.0: the "Solar Radiation (Optimizer)" sensor was merged into "Solar
# Irradiance" — both published the same coordinator value, and the irradiance
# sensor is the one the dashboard card, the docs and the tests point at.
RETIRED_ENTITIES: tuple[tuple[str, str], ...] = (
    ("sensor", "solar_radiation"),
)


def _async_remove_retired_entities(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
    """Drop registry entries for entities this release no longer creates.

    Without this the retired unique_ids linger as permanently-unavailable
    "restored" entities on the device. The survivor of a merge keeps its own
    unique_id, entity_id and recorded history untouched; only the retired
    duplicate's registry entry is removed.
    """
    registry = er.async_get(hass)
    retired = {
        (domain, f"{entry.entry_id}_{suffix}") for domain, suffix in RETIRED_ENTITIES
    }
    for reg_entry in list(er.async_entries_for_config_entry(registry, entry.entry_id)):
        if (reg_entry.domain, reg_entry.unique_id) in retired:
            _LOGGER.info(
                "Removing retired entity %s (unique_id %s)",
                reg_entry.entity_id,
                reg_entry.unique_id,
            )
            registry.async_remove(reg_entry.entity_id)


async def async_setup(hass: HomeAssistant, config: dict[str, Any]) -> bool:
    """Register the domain's services, once, before any entry (action-setup).

    Home Assistant calls this when the integration loads, whether or not a
    config entry exists yet, so the services are known -- and an
    automation naming one validates -- while every entry is unloaded. The
    handlers resolve the entry or entries they act on when a call arrives
    (``_loaded_entries``) and refuse a call that finds none loaded. Nothing
    is registered per entry and nothing is removed at unload: the services
    belong to the domain for the life of the process.
    """
    await _async_register_services(hass)
    return True


async def async_setup_entry(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry
) -> bool:
    """Set up Heat Pump Optimizer from a config entry."""
    # Clean up entities retired by this release before the platforms register
    # their current rosters. Idempotent and cheap, so it runs on every setup
    # rather than only inside a config-entry version bump — registry state is
    # not versioned by the config entry.
    _async_remove_retired_entities(hass, entry)

    # The two setup-time writes the coordinator takes at construction (#1739):
    # the first refresh must not run the full MPC solve -- it executes inside
    # ``async_setup_entry``, and on modest hardware the sensor reads, the
    # network fetches and a Python-heavy cold solve add up to minutes during
    # which the whole instance is unresponsive (the solve holds the GIL even
    # from the executor thread) -- and, if this setup is the second half of an
    # in-process reload, the plan the unload handler stashed. Always popped --
    # a stale payload must never outlive the one reload it was made for -- and
    # dropped when the stamp is older than one update interval. Otherwise the
    # first refresh republishes it instantly.
    config = {**entry.data, **entry.options}
    handover = _take_fresh_handover(
        hass, entry.entry_id, _handover_interval_minutes(config)
    )
    await (await _async_lazy(hass, "entry_tasks")).settled(entry)
    notices = await _async_lazy(hass, "issues")
    notices.adopt(hass)  # before the coordinator, whose loads judge what it is given
    notices.release(hass, entry.entry_id)  # what a write still running at the unload said is the load before's too
    coordinator_module = await _async_lazy(hass, "coordinator")
    coordinator = coordinator_module.HeatPumpOptimizerCoordinator(
        hass,
        entry,
        skip_first_solve=True,
        reload_handover=handover,
    )
    # The solve worker is a process global, so its reap belongs to the
    # instance rather than to this entry; the listener is dropped with the
    # entry all the same, so a reload does not stack them up (#525).
    coordinator_module.async_register_worker_shutdown(hass, entry)
    try:
        integration = await async_get_integration(hass, DOMAIN)
        coordinator.integration_version = str(integration.version)
    except Exception:  # noqa: BLE001 - version is cosmetic, never block setup
        _LOGGER.debug("Could not resolve integration version", exc_info=True)

    await coordinator_module.async_begin(coordinator)
    await coordinator.async_config_entry_first_refresh()

    # The coordinator is the entry's runtime data (runtime-data, Bronze):
    # every platform reads it from here, the options listener compares a
    # save against the config it was built from, and Home Assistant drops it
    # with the entry at unload. Assigned once the first refresh has
    # succeeded, so a ``ConfigEntryNotReady`` leaves nothing half-built behind.
    entry.runtime_data = coordinator
    # An unload's grace ends here (owner ruling "B", #3529): what this config commands
    # stays held for the first plan to retake, the rest is given back now.
    await (await _async_lazy(hass, "off_restore")).async_setup(hass, entry, coordinator.effective_config)
    (await _async_lazy(hass, "circulation")).async_setup(hass, entry, coordinator.effective_config)

    # The documented events (docs/automations.md) are fired by a listener on
    # the coordinator's updates, so the coordinator itself knows nothing of them.
    await (await _async_lazy(hass, "notifier")).async_setup_notifier(
        hass, entry, coordinator
    )
    # The debug collector listens the same way; before the platforms, which
    # create its finalize button only while it collects.
    await (await _async_lazy(hass, "debugger")).async_setup_debugger(
        hass, entry, coordinator
    )

    warn_refused_zone_groups(config)
    unknown = unknown_kinds(config)
    (await _async_lazy(hass, "issues")).set_issue(
        hass, "emitter_kind_unknown", bool(unknown), placeholders={"kinds": ", ".join(unknown)}, entry_id=entry.entry_id)
    issues_mod, rules = await _async_lazy(hass, "issues"), await _async_lazy(hass, "setting_rules")
    issues_mod.sync_setting_faults(hass, entry.entry_id, rules.standing(config))
    # The pump's fault record (R11-OWNER-FAULT-TEXT): its own listener and store.
    await (await _async_lazy(hass, "fault_log")).async_setup(
        hass, entry, EntryConfig.from_mapping(config), coordinator.tasks.spawn)

    # Serve and register the Lovelace dashboard card (idempotent; runs once).
    await (await _async_lazy(hass, "frontend")).async_register_frontend(
        hass, coordinator.integration_version
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORM_LIST)

    entry.async_on_unload(entry.add_update_listener(async_update_options))

    # The real first solve, deferred out of setup (see the skip-solve flag
    # above). Platforms are set up by now, so entities exist and publish the
    # light payload — the handover plan after a reload, live sensor readings
    # on a fresh start — while the cold solve runs here in the background and
    # replaces it within the first update cycle. An entry background task is
    # cancelled at unload by Home Assistant itself.
    entry.async_create_background_task(
        hass,
        coordinator.async_request_refresh(),
        name="heatpump_optimizer_first_solve",
    )
    (await _async_lazy(hass, "scenario_offer")).schedule_offer_discovery(hass, entry, coordinator.tasks.spawn)
    (await _async_lazy(hass, "setup_history")).schedule(hass, entry)

    return True


async def _async_register_services(hass: HomeAssistant) -> None:
    """Register the domain's services (the handlers live in ``services``).

    Thin seam since #222: schemas, the handlers and the
    ``hass.services.async_register`` calls are ``services.py``'s; this only
    forwards, so ``async_setup`` keeps one registration path and nothing is
    captured per entry.
    """
    (await _async_lazy(hass, "services")).async_register_services(hass)


async def async_update_options(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry
) -> None:
    """Handle options update.

    Reload only when the save actually changed something. The options flow
    persists every page it leaves — ``_save`` merges the page's fields into
    the options dict — so backing out of an untouched form still fires this
    listener. Reloading on those no-op saves tore the whole integration down
    for nothing, which is exactly the freeze the skip-solve flag exists to
    soften; here it is avoided entirely.

    The comparison is against the config the loaded coordinator was built
    from: after a reload the new coordinator carries the new config, so the
    same save repeated is a no-op again. With no coordinator on the entry
    there is nothing to compare against, and the reload goes ahead.
    """
    new_config = {**entry.data, **entry.options}
    coordinator = getattr(entry, "runtime_data", None)
    if coordinator is not None and coordinator.effective_config == new_config:
        _LOGGER.debug(
            "Options saved without changes for %s; skipping reload",
            entry.entry_id,
        )
        return
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry
) -> bool:
    """Unload a config entry.

    The services are the domain's, not this entry's (``async_setup``), so
    nothing is removed here; a call arriving while no entry is loaded is
    refused by the handler itself.
    """
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORM_LIST)

    if unload_ok:
        coordinator = entry.runtime_data
        # Keep the last published payload for the setup that follows a
        # reload: it republishes the previous plan instantly instead of
        # holding Home Assistant hostage to a cold solve. In-process only —
        # never written to disk — and setup always pops it. It cannot ride
        # on the entry: Home Assistant deletes ``runtime_data`` right after
        # this returns.
        if coordinator.data is not None:
            _plan_handovers(hass)[entry.entry_id] = coordinator.data
            _handover_stamps(hass)[entry.entry_id] = dt_util.now()
        await (await _async_lazy(hass, "debugger")).async_unload_debugger(coordinator)
        # The off rule's unload half (tvofi, 2026-11-07): what the optimizer
        # wrote is restored as it lets go. A Home Assistant stop runs no
        # unload; off_restore's own stop hook hands back the power switch. The
        # pump's row waits out the unload grace for a reload's setup (owner
        # ruling "B", #3529); a disable is final and hands it back now.
        final = entry.disabled_by is not None
        restore = (await _async_lazy(hass, "off_restore")).async_unload
        await coordinator.async_shutdown(lambda: restore(hass, entry, coordinator.effective_config, final=final))
        for record in ("room_record", "day_record"):
            await (await _async_lazy(hass, record)).async_flush(coordinator)
        await (await _async_lazy(hass, "boost")).persist_room_source(
            coordinator, coordinator.effective_config, throttle=False,
        )
        await coordinator.slab_keep.async_flush()
        await (await _async_lazy(hass, "fault_log")).async_close(entry)
        if final:
            (await _async_lazy(hass, "issues")).put_down(hass, entry)

    return unload_ok


async def async_remove_entry(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
    """Drop a leftover reload handover, the off-restore and day records and the entry's repairs, when the entry is deleted.

    What the optimizer still holds is given back first (its restore failed, waits out
    the unload's grace, or the entry was not loaded): a removal is final.
    """
    _plan_handovers(hass).pop(entry.entry_id, None)
    _handover_stamps(hass).pop(entry.entry_id, None)
    for writer in ("pump_arbiter", "number_restore", "heat_curve", "circulation"):
        await _async_lazy(hass, writer)  # its import registers how its holds are given back, where no setup has
    restore_mod = await _async_lazy(hass, "off_restore")
    await restore_mod.async_let_go(hass, entry, {**entry.data, **entry.options}, "remove")
    await restore_mod.async_forget(hass, entry.entry_id)
    await (await _async_lazy(hass, "day_record")).async_forget(hass, entry)
    (await _async_lazy(hass, "setup_history")).forget(hass, entry.entry_id)
    faultless = (await _async_lazy(hass, "setting_rules")).standing({})
    issues_mod = await _async_lazy(hass, "issues")
    issues_mod.sync_setting_faults(hass, entry.entry_id, faultless)
    issues_mod.withdraw(hass, entry.entry_id)
