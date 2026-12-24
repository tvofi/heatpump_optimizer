"""The domain's eighteen services: schemas, handlers and registration.

Moved verbatim from ``__init__.py`` (#222, the decomposition program's
opener; the block used to be ``_async_register_services`` and the module
constants above it). The handlers were nested closures over ``hass``; as
module functions they take it explicitly -- the one signature change of the
move, bodies byte-identical. ``async_register_services`` binds each handler
to the registering ``hass`` with ``functools.partial``: the registry calls a
handler with one argument (the ``ServiceCall``), as it did when the same
functions were closures. Registration happens once, from ``async_setup``
(through ``__init__._async_register_services``), and nothing is removed at
unload: the services belong to the domain for the life of the process.
"""
from __future__ import annotations

import json
import logging
from collections.abc import Mapping
from datetime import timedelta
from functools import partial
from pathlib import Path
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.data_entry_flow import AbortFlow
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.service import async_register_admin_service
from homeassistant.util import dt as dt_util

from . import assistant, assistant_flow, process_plant
from . import away as away_mode
from . import boost
from . import comfort_band
from . import debugger
from . import mixing_valve
from . import quiet_windows
from . import settings_index
from . import setup_slots
from . import topology, valve_store
from .accuracy import REFIT_SETTLED_DAYS
from .drift import utc_shift
from .const import (
    DOMAIN,
    CONF_COMFORT_TEMP_DAY,
    CONF_COMFORT_TEMP_NIGHT,
    CONF_COMFORT_WEIGHT,
    CONF_DAY_END_HOUR,
    CONF_DAY_START_HOUR,
    CONF_DHW_ENABLED,
    CONF_DHW_MIN_TEMP,
    CONF_DHW_SETPOINT,
    CONF_DHW_TANK_VOLUME,
    CONF_TARGET_TEMP,
    CONF_DHW_WINDOWS,
    CONF_MIXING_VALVE_TARGET,
    CONF_MIXING_VALVE_TARGET_ENTITY,
    CONF_QUIET_OFF_WINDOWS,
    CONF_QUIET_SILENT_WINDOWS,
    CONF_SILENT_MODE_FRACTION,
    CONF_WOOD_FURNACE_ENABLED,
    DEFAULT_DHW_TANK_VOLUME,
    MANUAL_PLAN_WINDOW_HOURS,
    CONF_MAX_TEMP,
    CONF_MIN_TEMP,
    DHW_MIN_TEMP_SETPOINT_MARGIN,
    FACTORY_RESET_SCOPES,
    HEAT_LOSS_LEARNERS,
    CONF_TOPOLOGY_LAYOUT,
    CONF_TOPOLOGY_POSITIONS,
    SERVICE_APPLY_SCHEDULE,
    SERVICE_APPLY_TOPOLOGY,
    SERVICE_ASSIGN_ENTITY,
    SERVICE_APPLY_MANUAL_PLAN,
    SERVICE_CLEAR_MANUAL_PLAN,
    SERVICE_DEBUG_COLLECT,
    SERVICE_DIAGNOSE_INTERVAL,
    SERVICE_EXPORT_TUNING_BRIEF,
    SERVICE_FACTORY_RESET,
    SERVICE_RESET_HEAT_LOSS,
    SERVICE_RESTORE_SNAPSHOT,
    SERVICE_RUN_OPTIMIZATION,
    SERVICE_SET_AWAY,
    SERVICE_SET_BOOST,
    SERVICE_SET_MODE,
    SERVICE_SET_THERMAL_PARAMS,
    SERVICE_SIMULATE_PLAN,
    SERVICE_SUGGEST_SETTINGS,
    WOOD_PACKINGS,
    WOOD_TYPES,
    OPERATION_MODES,
    POSITIVE_PARAM_FLOOR,
    topology_layout_valid,
)
from .entry_config import EntryConfig
from .config_flow import assistant_runtime, identity_update, option_range
from .entity import has_hot_water
from .coordinator import (
    HeatPumpOptimizerConfigEntry,
    HeatPumpOptimizerCoordinator,
    ProcessWorkerUnavailable,
    async_adopt_heat_loss_refit,
    async_factory_reset,
)
from .solve_gate import async_optimize_now
from .dhw_schedule import (
    DHWWindowError,
    format_weekly_windows,
    format_windows,
    parse_weekly_windows,
    parse_windows,
)
from .manual_plan import ManualPlanError, build_override
from .wood_fuel import WOOD_SLOT_ERRORS
from .thermal_model import (
    SINGLE_ZONE_HOUSE_FIELDS,
    TWO_ZONE_FIELDS,
    ThermalParameters,
    dhw_enabled_from_config,
    two_zone_from_config,
)

_LOGGER = logging.getLogger(__name__)

SERVICE_SCHEMA_RUN_OPTIMIZATION = vol.Schema({})


def _float_range(minimum: float, maximum: float) -> vol.All:
    return vol.All(vol.Coerce(float), vol.Range(min=minimum, max=maximum))


# One validator per setting, shared by the service that saves it and the
# what-if that prices it, so a what-if prices exactly what its save would
# store. The card saves its what-if draft through apply_schedule; a field
# only the options flow writes takes that flow's own selector range.
_COMFORT_TEMP_C = _float_range(5, 30)
_DHW_SETPOINT_C = _float_range(30, 75)
# The coarse range matches the options flow; apply_schedule checks the real
# ceiling, which depends on the entry's own ``dhw_setpoint``, per entry.
_DHW_MIN_TEMP_C = _float_range(35, 55)
_DAY_START_HOUR = vol.All(vol.Coerce(int), vol.Range(min=0, max=23))
_DAY_END_HOUR = vol.All(vol.Coerce(int), vol.Range(min=0, max=24))
_UNIT_FRACTION = _float_range(0.0, 1.0)

# What-if simulator (item 21). Every field is optional: the card sends only the
# one the user is dragging, and anything absent keeps its configured value.
SERVICE_SCHEMA_SIMULATE_PLAN = vol.Schema(
    {
        vol.Optional("target_temp"): _COMFORT_TEMP_C,
        vol.Optional("min_temp"): _float_range(*option_range(CONF_MIN_TEMP)),
        vol.Optional("max_temp"): _float_range(*option_range(CONF_MAX_TEMP)),
        vol.Optional("comfort_temp_day"): _COMFORT_TEMP_C,
        vol.Optional("comfort_temp_night"): _float_range(
            *option_range(CONF_COMFORT_TEMP_NIGHT)
        ),
        vol.Optional("comfort_weight"): _float_range(*option_range(CONF_COMFORT_WEIGHT)),
        # The heating schedule: which hours get the day comfort temperature.
        vol.Optional("day_start_hour"): _DAY_START_HOUR,
        vol.Optional("day_end_hour"): _DAY_END_HOUR,
        vol.Optional("dhw_setpoint"): _DHW_SETPOINT_C,
        vol.Optional("dhw_min_temperature"): _DHW_MIN_TEMP_C,
        # An empty string is meaningful here: it simulates having no demand
        # windows at all, so it must survive the "drop empty values" filter in
        # the handler below.
        vol.Optional("dhw_windows"): cv.string,
        # #1910 (SW-1): the quiet windows price into the what-if too, with
        # the same empty-string-is-a-value rule (it simulates removing the
        # rows), and the fraction a silent row keeps.
        vol.Optional("quiet_silent_windows"): cv.string,
        vol.Optional("quiet_off_windows"): cv.string,
        vol.Optional("silent_mode_power_fraction"): _UNIT_FRACTION,
        vol.Optional("wood_slots"): [dict],
        vol.Optional("wood_type"): vol.In(WOOD_TYPES),
        vol.Optional("wood_packing"): vol.In(WOOD_PACKINGS),
        vol.Optional("wood_price_sek_m3"): vol.Coerce(float),
        vol.Optional("wood_furnace_efficiency"): vol.Coerce(float),
    }
)

SERVICE_SCHEMA_SET_MODE = vol.Schema(
    {
        vol.Required("mode"): vol.In(
            list(OPERATION_MODES)
        ),
    }
)

def _set_away_requires_a_field(data: dict[str, Any]) -> dict[str, Any]:
    if "active" not in data and "return_time" not in data:
        raise vol.Invalid("at least one of active or return_time is required")
    return data


SERVICE_SCHEMA_SET_AWAY = vol.All(
    vol.Schema(
        {
            vol.Optional("active"): cv.boolean,
            vol.Optional("return_time"): vol.Any(None, cv.string),
        }
    ),
    _set_away_requires_a_field,
)

# The card's boost row: one channel of one entry, started for ``duration``
# minutes, extended by ``extend`` minutes, or cancelled with ``active: false``.
# Neither length given starts the switch's two hours; both is refused here.
# The range is judged in the handler, so its refusal is translated.
# ``block: true`` blocks instead: the card's block panel sends channel
# ``all`` (every channel the entry has) with a length; a single channel's
# block is its switch's two-hour press, no length.
SERVICE_SCHEMA_SET_BOOST = vol.Schema(
    {
        vol.Required("channel"): vol.In((*boost.CHANNELS, boost.CHANNEL_ALL)),
        vol.Optional("entry_id"): cv.string,
        vol.Optional("active", default=True): cv.boolean,
        vol.Optional("block", default=False): cv.boolean,
        vol.Exclusive("duration", "length"): vol.Coerce(float),
        vol.Exclusive("extend", "length"): vol.Coerce(float),
    }
)

# Assign one optional sensor from the card's setup diagram (item 32).
#
# One of two services that write to the config entry, and deliberately the
# narrower: one key, one entity, both checked against the same slot table the
# diagram is drawn from. ``entity_id`` may be an empty string, which clears
# the slot -- unassigning has to be possible from the same place assigning is,
# or the diagram becomes a one-way door.
SERVICE_SCHEMA_ASSIGN_ENTITY = vol.Schema(
    {
        vol.Required("key"): vol.In(sorted(setup_slots.ASSIGNABLE_KEYS)),
        vol.Required("entity_id"): cv.string,
        vol.Optional("entry_id"): cv.string,
        # Indoor °C the valve holds when no target entity is assigned.
        # Same range as the config-flow field. Ignored on any other slot.
        vol.Optional("manual_setpoint"): _float_range(0, 30),
    }
)

# Store the layout the card's editor snapped to (v3.16.0). The schema only
# admits selectable catalog keys — an unmodelled layout (slab_shunt) is
# impossible by construction, not by handler vigilance. Positions are
# cosmetic box coordinates, {place: [x, y]}, keyed by the places the diagram
# can draw a box for — `topology.POSITION_PLACES`, derived from the slot
# table, because keying them off a label map is what made a dragged Outside
# box unsaveable (#546). Free-form edges are never accepted anywhere, which
# is the whole design.
_PLUMBING_ANSWERS = {**valve_store.PLUMBING_ANSWERS, **process_plant.DHW_ANSWERS}
_PLUMBING_FIELDS: dict[Any, Any] = {vol.Optional(k): vol.In(v) for k, v in _PLUMBING_ANSWERS.items()}
SERVICE_SCHEMA_APPLY_TOPOLOGY = vol.Schema(
    {
        # Omitted keeps the stored choice, as the card's tank bar does (#4453).
        vol.Optional("layout"): vol.In(
            sorted(k for k, v in topology.LAYOUTS.items() if v.selectable)
        ),
        vol.Optional("positions"): vol.Schema(
            {
                vol.In(sorted(topology.POSITION_PLACES)): vol.All(
                    [vol.Coerce(float)], vol.Length(min=2, max=2)
                ),
            }
        ),
        vol.Optional("entry_id"): cv.string,
        vol.Optional("dhw"): cv.boolean,
        vol.Optional("wood"): cv.boolean,
        **_PLUMBING_FIELDS,
    }
)

# Persist a schedule the user arrived at in the what-if simulator.
#
# Deliberately narrow: it accepts the fields the card can edit and nothing
# else. Ranges are enforced here rather than in the handler so a bad call is
# rejected before it can touch stored configuration.
SERVICE_SCHEMA_APPLY_SCHEDULE = vol.Schema(
    {
        vol.Optional("day_start_hour"): _DAY_START_HOUR,
        vol.Optional("day_end_hour"): _DAY_END_HOUR,
        # An empty string is meaningful: it means "no guaranteed hot water
        # windows at all", so it must not be filtered out as a blank.
        vol.Optional("dhw_windows"): cv.string,
        # #1910 (SW-1): the quiet windows, one spec per action, and the
        # fraction a silent row keeps. Same empty-string rule as above: ""
        # removes the rows.
        vol.Optional("quiet_silent_windows"): cv.string,
        vol.Optional("quiet_off_windows"): cv.string,
        vol.Optional("silent_mode_power_fraction"): _UNIT_FRACTION,
        vol.Optional("comfort_temp_day"): _COMFORT_TEMP_C,
        # The inbox Apply and the what-if save. Both are options keys, so a
        # reload keeps them; set_thermal_parameters writes the same keys but
        # the card's Apply goes through this service.
        vol.Optional(CONF_DHW_SETPOINT): _DHW_SETPOINT_C,
        vol.Optional(CONF_TARGET_TEMP): _COMFORT_TEMP_C,
        vol.Optional("dhw_min_temperature"): _DHW_MIN_TEMP_C,
        # Restrict the write to one config entry. Omitted means every entry,
        # which matches how simulate_plan behaves and is what the card wants
        # on a single-heat-pump install.
        vol.Optional("entry_id"): cv.string,
    }
)

# A slot is one contiguous run the user pinned; the deep validation (parseable
# datetimes, end > start, no overlap) lives in ``manual_plan`` so it stays
# unit-testable, and the schema only guarantees the coarse shape. ``vol.Any``
# with ``None`` keeps the "omitted / null means automatic" distinction the
# handler relies on — an explicit empty list still arrives as ``[]``.
_MANUAL_SLOT_LIST = vol.Any(None, [dict])

SERVICE_SCHEMA_APPLY_MANUAL_PLAN = vol.Schema(
    {
        vol.Optional("dhw_slots"): _MANUAL_SLOT_LIST,
        vol.Optional("space_slots"): _MANUAL_SLOT_LIST,
        vol.Optional("expires_at"): cv.string,
        vol.Optional("entry_id"): cv.string,
    }
)

def _entry_id_schema() -> vol.Schema:
    """Return a service schema accepting an optional entry_id."""
    return vol.Schema({vol.Optional("entry_id"): cv.string})


SERVICE_SCHEMA_CLEAR_MANUAL_PLAN = _entry_id_schema()

# Same shape, own name: reusing the clear-manual-plan constant for the
# snapshot restore read as if the two services were related.
SERVICE_SCHEMA_RESTORE_SNAPSHOT = vol.Schema(
    {
        vol.Optional("entry_id"): cv.string,
        # #1936: the drift advisor's two restart points.
        vol.Optional("source", default="snapshot"): vol.In(("snapshot", "refit")),
    }
)

SERVICE_SCHEMA_RESET_HEAT_LOSS = vol.Schema(
    {
        vol.Optional("entry_id"): cv.string,
        # Empty or absent: both learners.
        vol.Optional("learners", default=list): [vol.In(HEAT_LOSS_LEARNERS)],
    }
)

# Required: a reset of every loaded entry at once is never what a call means.
SERVICE_SCHEMA_FACTORY_RESET = vol.Schema(
    {
        vol.Required("entry_id"): cv.string,
        vol.Required("scope"): vol.In(FACTORY_RESET_SCOPES),
    }
)

SERVICE_SCHEMA_DIAGNOSE_INTERVAL = _entry_id_schema()

SERVICE_SCHEMA_DEBUG_COLLECT = vol.Schema(
    {
        vol.Required("action"): vol.In(debugger.DEBUG_ACTIONS),
        vol.Optional("entry_id"): cv.string,
    }
)

SERVICE_SCHEMA_EXPORT_TUNING_BRIEF = _entry_id_schema()

SERVICE_SCHEMA_SUGGEST_SETTINGS = vol.Schema(
    {
        vol.Optional("entry_id"): cv.string,
        vol.Optional("answer"): cv.string,
        vol.Optional("ai_task_entity"): cv.entity_id,
        vol.Optional("stage", default=False): cv.boolean,
    }
)

# Ranges guard the physics, not just the UI: services.yaml selectors only
# constrain the Developer Tools form, and an automation calling with a zero
# thermal mass or a power fraction above 1 would otherwise flow straight into
# the model as a division by zero or a heat flow with the wrong sign. The
# floor is POSITIVE_PARAM_FLOOR (D6-03, #274), shared with config_flow.py's
# NumberSelector minimums and ThermalParameters.clamp() so the same "not
# zero" line holds on every path a value can arrive by.
def _positive(upper: float) -> vol.All:
    return _float_range(POSITIVE_PARAM_FLOOR, upper)


# #1910 (SW-1): one canonicalisation and one cross-spec rule for the quiet
# windows, shared by every service that accepts them, so a what-if, a saved
# schedule and a parameter write cannot disagree about what a quiet row may
# look like. The plan's section 2.1 rules live in ``quiet_windows`` itself;
# this is only the plumbing that refuses a call before anything is stored.
def _canonical_quiet_spec(raw: str) -> str:
    """A quiet spec round-tripped into the grammar's canonical form.

    Weekly specs keep their day selectors through their own round trip; the
    flat formatter would silently drop them -- the same reason the hot-water
    canonicalisation above branches the way it does.
    """
    weekly = parse_weekly_windows(raw)
    if weekly is not None:
        return format_weekly_windows(weekly)
    return format_windows(parse_windows(raw))


def _canonical_quiet_updates(data: dict[str, Any]) -> dict[str, str]:
    """The quiet spec fields of ``data``, canonicalised; may raise."""
    out: dict[str, str] = {}
    for key in (CONF_QUIET_SILENT_WINDOWS, CONF_QUIET_OFF_WINDOWS):
        raw = data.get(key)
        if raw is None:
            continue
        out[key] = _canonical_quiet_spec(raw)
    return out


def _quiet_schedule_fields(data: dict[str, Any]) -> dict[str, Any]:
    """The call's quiet fields as canonical updates (#1910).

    Both specs round-tripped through the grammar — an empty string removes
    the rows, and is a real value — plus the silent power fraction as
    given. Refuses an unparseable spec with the apply-schedule error key.
    """
    out: dict[str, Any] = _refuse_quiet(data, "", "", "")
    # A fraction the call names is stored as named, the default included:
    # an explicit 1.0 resets a stored lower fraction (carry 56724b85), and
    # only an absent field leaves the stored one alone.
    if CONF_SILENT_MODE_FRACTION in data:
        out = {**out, CONF_SILENT_MODE_FRACTION: data[CONF_SILENT_MODE_FRACTION]}
    return out


def _refuse_quiet_conflicts(
    updates: dict[str, Any], targets: list[Any]
) -> None:
    """Refuse quiet/hot-water overlaps against every entry's stored specs.

    The call's quiet rows over each entry's stored ones, and the hot-water
    spec the call may itself be changing — checked on every target before
    any write, like the deadband rule, so a refused call leaves every
    entry untouched.
    """
    if not any(
        k in updates for k in (CONF_QUIET_SILENT_WINDOWS, CONF_QUIET_OFF_WINDOWS)
    ):
        return
    for entry in targets:
        stored = EntryConfig.from_mapping({**entry.data, **entry.options})
        _refuse_quiet(
            updates,
            stored.quiet_silent_windows,
            stored.quiet_off_windows,
            str(stored.get(CONF_DHW_WINDOWS) or ""),
            dhw_override=updates.get(CONF_DHW_WINDOWS),
        )


#: The English exception catalogue Home Assistant itself translates from,
#: read once at import (outside the event loop): the untranslated fallback of
#: a refusal whose key is chosen at run time is its catalogue message.
_ENGLISH_EXCEPTIONS: dict[str, dict[str, str]] = json.loads(
    (Path(__file__).parent / "translations" / "en.json").read_text(encoding="utf-8")
)["exceptions"]


def _english(key: str, placeholders: Mapping[str, str]) -> str:
    """The catalogue's English for ``key``, filled from ``placeholders`` (#3798).

    A refusal's fallback states what its translation states, filled with the
    caller's own values, never an exception's English. A key or placeholder
    the catalogue does not hold leaves the key itself.
    """
    try:
        return _ENGLISH_EXCEPTIONS[key]["message"].format(**placeholders)
    except (KeyError, IndexError, ValueError):
        return key


def _windows_refused(reason: str, token: str) -> ServiceValidationError:
    """The refusal of a window spec, in the user's language (#3798).

    One translation key per rule the text broke (``DHWWindowError.reason``),
    filled with the part of the user's own text that broke it.
    """
    return ServiceValidationError(
        _english(f"windows_{reason}", {"token": token}),
        translation_domain=DOMAIN,
        translation_key=f"windows_{reason}",
        translation_placeholders={"token": token},
    )


def _simulate_refused(entry_ids: str, answer: dict[str, Any]) -> HomeAssistantError:
    """The refusal of a what-if whose first failing entry answered ``answer``.

    Every error code is a translation key of its own (#3798). It is filled
    with the entry ids or, for a window spec, the part of the user's text that
    broke it. A solve's failure, whose English the coordinator has logged, is
    ``simulate_plan_failed``.
    """
    error = answer["error"]
    if error.startswith("invalid_windows:"):
        return _windows_refused(answer["error_reason"], answer["error_token"])
    if error == "no_plan":
        return HomeAssistantError(
            f"The what-if simulation could not run for {entry_ids}: "
            "no plan exists yet, so there is nothing to compare "
            "against; wait for the first optimization to complete",
            translation_domain=DOMAIN,
            translation_key="simulate_plan_no_plan",
            translation_placeholders={"entry_ids": entry_ids},
        )
    if error == "no_prices":
        return HomeAssistantError(
            f"The what-if simulation could not run for {entry_ids}: "
            "fewer than four electricity price steps were available",
            translation_domain=DOMAIN,
            translation_key="simulate_plan_no_prices",
            translation_placeholders={"entry_ids": entry_ids},
        )
    return HomeAssistantError(
        f"The what-if simulation could not run for {entry_ids}",
        translation_domain=DOMAIN,
        translation_key=(
            f"simulate_plan_{error}" if error in WOOD_SLOT_ERRORS else "simulate_plan_failed"
        ),
        translation_placeholders={"entry_ids": entry_ids},
    )


def _refuse_quiet(
    data: dict[str, Any],
    stored_silent: str,
    stored_off: str,
    stored_dhw: str,
    dhw_override: str | None = None,
) -> dict[str, str]:
    """Canonical quiet updates, refusing an unparseable or overlapping spec.

    The overlap is judged against the EFFECTIVE specs (call over stored,
    hot-water override included), because a call may update one half of a
    conflicting pair -- the same effective-value rule the comfort band
    check applies for the same reason.
    """
    try:
        updates = _canonical_quiet_updates(data)
    except DHWWindowError as err:
        raise _windows_refused(err.reason, err.token) from err
    effective = {
        CONF_QUIET_SILENT_WINDOWS: str(
            updates.get(CONF_QUIET_SILENT_WINDOWS, stored_silent) or ""
        ),
        CONF_QUIET_OFF_WINDOWS: str(
            updates.get(CONF_QUIET_OFF_WINDOWS, stored_off) or ""
        ),
        CONF_DHW_WINDOWS: str(
            dhw_override if dhw_override is not None else stored_dhw or ""
        ),
    }
    overlap = quiet_windows.overlap_problem(
        effective[CONF_QUIET_SILENT_WINDOWS],
        effective[CONF_QUIET_OFF_WINDOWS],
        effective[CONF_DHW_WINDOWS],
    )
    if overlap is not None:
        raise ServiceValidationError(
            f"Overlapping quiet windows: {overlap}",
            translation_domain=DOMAIN,
            translation_key=f"quiet_windows_overlap_{overlap.kind}",
            translation_placeholders={
                "window": overlap.window, "other": overlap.other, "day": overlap.day,
            },
        )
    return updates


SERVICE_SCHEMA_SET_THERMAL_PARAMS = vol.Schema(
    {
        vol.Optional("house_thermal_mass"): _positive(200),
        vol.Optional("house_heat_loss_coefficient"): _positive(10),
        vol.Optional("slab_thermal_mass"): _positive(200),
        vol.Optional("slab_heat_transfer"): _positive(50),
        vol.Optional("heat_pump_cop_nominal"): _float_range(1.0, 8.0),
        vol.Optional("upper_floor_thermal_mass"): _positive(200),
        vol.Optional("lower_floor_thermal_mass"): _positive(200),
        vol.Optional("inter_zone_heat_transfer"): _positive(50),
        vol.Optional("radiator_power_fraction"): _UNIT_FRACTION,
        vol.Optional("window_area"): _positive(500),
        vol.Optional("solar_heat_gain_coefficient"): _UNIT_FRACTION,
        # DHW parameters
        vol.Optional("dhw_tank_volume"): _positive(2000),
        vol.Optional("dhw_setpoint"): _DHW_SETPOINT_C,
        vol.Optional("dhw_min_temperature"): _float_range(10, 70),
        vol.Optional("dhw_daily_consumption"): _positive(2000),
        vol.Optional("dhw_cooling_rate"): _positive(5),
        vol.Optional("buffer_cooling_rate"): _positive(50),
        vol.Optional("dhw_schedule_enabled"): cv.boolean,
        vol.Optional("dhw_windows"): cv.string,
        # #1910 (SW-1): the quiet windows and the silent fraction, writable
        # here so an automation can schedule them without the card.
        vol.Optional("quiet_silent_windows"): cv.string,
        vol.Optional("quiet_off_windows"): cv.string,
        vol.Optional("silent_mode_power_fraction"): _UNIT_FRACTION,
        vol.Optional("dhw_idle_min_temperature"): _float_range(5, 60),
        vol.Optional("dhw_legionella_enabled"): cv.boolean,
        # Tops out at the 70 °C hard maximum every cycle is capped to
        # (`ThermalParameters.dhw_hard_max_temp`), as the config flow does.
        vol.Optional("dhw_legionella_temperature"): _float_range(55, 70),
        vol.Optional("dhw_legionella_interval_days"): _positive(60),
        # Weather sensitivity parameters
        vol.Optional("wind_sensitivity_factor"): _UNIT_FRACTION,
        vol.Optional("rain_heat_loss_multiplier"): _float_range(1.0, 2.0),
        # ECL110 dynamics and displace limits. The coordinator has handled the
        # two limit keys since the mirrors were added, but the schema never
        # admitted them, so the handling was unreachable from the service.
        vol.Optional("ecl110_pid_time_constant_hours"): _positive(24),
        vol.Optional("ecl110_displace_min"): _float_range(-30, 0),
        vol.Optional("ecl110_displace_max"): _float_range(0, 30),
        vol.Optional("entry_id"): cv.string,
    }
)


def _loaded_entries(
    hass: HomeAssistant, target_entry: str | None = None
) -> list[HeatPumpOptimizerConfigEntry]:
    """The entries a service call acts on, resolved when the call arrives.

    With an ``entry_id``: that entry, which must exist under this domain and
    be loaded. Without one: every loaded entry, and at least one -- the
    services exist even when no entry does, so an empty answer is refused
    rather than acted on silently. ``LOADED`` is the state Home Assistant
    gives an entry once ``async_setup_entry`` has returned True and takes
    away again at unload, so ``runtime_data`` is there on every entry this
    returns.
    """
    if target_entry is not None:
        entry = hass.config_entries.async_get_entry(target_entry)
        if entry is None or entry.domain != DOMAIN:
            raise ServiceValidationError(
                f"No Heat Pump Optimizer config entry has the id "
                f"{target_entry!r}",
                translation_domain=DOMAIN,
                translation_key="config_entry_not_found",
                translation_placeholders={"entry_id": str(target_entry)},
            )
        if entry.state is not ConfigEntryState.LOADED:
            raise ServiceValidationError(
                f"Heat Pump Optimizer config entry {target_entry!r} "
                f"is not loaded",
                translation_domain=DOMAIN,
                translation_key="config_entry_not_loaded",
                translation_placeholders={"entry_id": str(target_entry)},
            )
        return [entry]
    loaded = [
        entry
        for entry in hass.config_entries.async_entries(DOMAIN)
        if entry.state is ConfigEntryState.LOADED
    ]
    if not loaded:
        raise ServiceValidationError(
            "No loaded Heat Pump Optimizer config entry matched this call",
            translation_domain=DOMAIN,
            translation_key="no_loaded_config_entry",
        )
    return loaded


def _loaded_coordinators(
    hass: HomeAssistant, target_entry: str | None = None
) -> list[tuple[str, HeatPumpOptimizerCoordinator]]:
    """``_loaded_entries`` as (entry id, coordinator) pairs."""
    return [
        (entry.entry_id, entry.runtime_data)
        for entry in _loaded_entries(hass, target_entry)
    ]


async def handle_run_optimization(hass: HomeAssistant, call: ServiceCall) -> None:
    """Handle the run_optimization service call.

    One refresh per entry, the Optimize Now button's path: prices and weather
    are fetched, then the plan is solved, actuated and published (D17-s3-01).
    The coordinator reports a reason code when the solve could not run
    rather than raising — its own ``except Exception`` fence (which feeds
    the repair issue) would swallow one — so a run that quietly did not
    happen is refused here instead of being acknowledged as success
    (#294, action-exceptions: an automation calling this used to see its
    call succeed behind a dead price feed).
    """
    _LOGGER.info("Manual optimization triggered via service call")
    not_run: dict[str, str] = {}
    for entry_id, coord in _loaded_coordinators(hass):
        reason = await async_optimize_now(coord)
        if reason is not None:
            not_run[entry_id] = reason
    if not_run:
        entry_ids = ", ".join(not_run)
        if "no_prices" in not_run.values():
            raise HomeAssistantError(
                f"The optimization did not run for {entry_ids}: fewer "
                "than four electricity price steps were available",
                translation_domain=DOMAIN,
                translation_key="run_optimization_no_prices",
                translation_placeholders={"entry_ids": entry_ids},
            )
        raise HomeAssistantError(
            f"The optimization did not run for {entry_ids}: the solve "
            "failed; the error is in the integration's log",
            translation_domain=DOMAIN,
            translation_key="run_optimization_solve_failed",
            translation_placeholders={"entry_ids": entry_ids},
        )

async def handle_set_away(hass: HomeAssistant, call: ServiceCall) -> None:
    """Write the Plan-page away override through the coordinator store."""
    kwargs: dict[str, Any] = {}
    if "active" in call.data:
        kwargs["active"] = call.data["active"]
    if "return_time" in call.data:
        raw = call.data["return_time"]
        # D10-s1-01: a value that neither clears nor parses was stored as
        # the absent time, wiping a held return; refused before any write.
        if not away_mode.clears_return_time(raw) and away_mode.parse_return_time(raw) is None:
            raise ServiceValidationError(
                f"Invalid return_time {raw!r}: not a date and time",
                translation_domain=DOMAIN,
                translation_key="away_invalid_return_time",
                translation_placeholders={"return_time": str(raw)},
            )
        kwargs["return_time"] = raw
    for _entry_id, coord in _loaded_coordinators(hass):
        await coord.async_set_away(**kwargs)


def _boost_minutes(call: ServiceCall, key: str) -> timedelta | None:
    """``call``'s ``key`` in minutes as a length; refused outside the boost's bounds."""
    minutes = call.data.get(key)
    if minutes is None:
        return None
    try:
        length: timedelta | None = timedelta(minutes=minutes)
    except (ValueError, OverflowError):  # "nan", "inf", 1e300: ``vol.Coerce(float)`` admits them
        length = None
    if length is None or boost.length_refused(length):
        low, high = (int(b.total_seconds() // 60) for b in (boost.BOOST_MIN, boost.BOOST_MAX))
        raise ServiceValidationError(
            f'Invalid {key} "{minutes:g}": a boost or block lasts {low} to {high} minutes',
            translation_domain=DOMAIN,
            translation_key="boost_invalid_duration",
            translation_placeholders={
                "field": key, "value": f"{minutes:g}", "min": str(low), "max": str(high)},
        )
    return length


def _refuse_block_shape(call: ServiceCall, channel: str, block: bool) -> None:
    """Refuse ``all`` without ``block``, and a single channel's block given a
    length: no single-channel chosen-length block exists (its switch is two
    hours). A single channel's lengthless block passes."""
    if block and channel != boost.CHANNEL_ALL and not any(call.data.get(k) is not None for k in ("duration", "extend")):
        return
    if channel == boost.CHANNEL_ALL:
        raise ServiceValidationError(
            "A channel of all needs block: true: it blocks every channel and boosts none",
            translation_domain=DOMAIN,
            translation_key="boost_all_needs_block",
        )
    raise ServiceValidationError(
        f"A block of {channel} alone is the switch's two-hour block: it takes no duration or extend; "
        "use channel all for a block of another length",
        translation_domain=DOMAIN,
        translation_key="block_length_needs_all",
        translation_placeholders={"channel": channel},
    )


def _refuse_hot_water_without_tank(
    coords: list[tuple[str, Any]], translation_key: str, consequence: str,
    **placeholders: str,
) -> None:
    """Refuse a hot-water request when a targeted entry has no hot water.

    The one tank-less check of the services that act on a tank: an entry
    without hot water (``has_hot_water``) is named and the whole call refused
    before anything is written to any target.
    """
    tankless = [entry_id for entry_id, coord in coords if not has_hot_water(coord)]
    if not tankless:
        return
    entry_ids = ", ".join(tankless)
    raise ServiceValidationError(
        f"No hot water is configured for {entry_ids}: {consequence}",
        translation_domain=DOMAIN,
        translation_key=translation_key,
        translation_placeholders={"entry_ids": entry_ids, **placeholders},
    )


async def handle_set_boost(hass: HomeAssistant, call: ServiceCall) -> None:
    """Start, extend or cancel one boost channel, or a block, of each targeted entry (``boost.press``)."""
    channel, active, block = call.data["channel"], call.data["active"], call.data["block"]
    if (channel == boost.CHANNEL_ALL) != block:
        _refuse_block_shape(call, channel, block)
    duration = _boost_minutes(call, "duration")
    extend = _boost_minutes(call, "extend")
    targets = _loaded_entries(hass, call.data.get("entry_id"))
    if active and channel == boost.CHANNEL_DHW:
        _refuse_hot_water_without_tank(
            [(e.entry_id, e.runtime_data) for e in targets],
            "boost_no_hot_water", "there is no tank to boost")
    for entry in targets:
        coord = entry.runtime_data
        setter = boost.set_block if block else boost.set_channel
        write = setter(
            coord, channel, active, refresh=False,
            duration=duration or timedelta(hours=boost.BOOST_HOURS), extend=extend)
        await boost.press(
            coord, write, publish=coord.async_update_listeners,
            spawn=partial(entry.async_create_background_task, hass,
                          name="heatpump_optimizer_action_refresh"))


async def handle_set_mode(hass: HomeAssistant, call: ServiceCall) -> None:
    """Handle the set_mode service call."""
    mode = call.data["mode"]
    _LOGGER.info("Setting optimizer mode to: %s", mode)
    for _entry_id, coord in _loaded_coordinators(hass):
        await coord.async_set_mode(mode)

def _refuse_zone_fields_on_one_zone(
    targets: list[tuple[str, Any]], params: Mapping[str, Any]
) -> None:
    """Refuse a floor's mass, the inter-zone transfer or the radiator share
    for a one-zone model (R11-LATE-P2-ZONE-GATE), the mirror of the rule below.

    Of ``TWO_ZONE_FIELDS`` one zone reads only the solar orientation, which this
    action does not take. The others need a two-zone model. It is judged on
    the config the call leaves. Under "auto" these keys are the presence that
    turns the model two-zone, so there the call is the switch and is taken.
    Only an install whose mode keeps it one zone would acknowledge a write
    that changes nothing.
    """
    asked = {k: v for k, v in params.items() if k in TWO_ZONE_FIELDS and v is not None}
    if not asked:
        return
    for _entry_id, coord in targets:
        if not two_zone_from_config({**coord.effective_config, **asked}):
            field = next(iter(asked))
            raise ServiceValidationError(
                f"{field} applies to a two-zone model only; this install runs "
                "one zone. Set house_thermal_mass and "
                "house_heat_loss_coefficient on this action, or turn on the "
                "options' Two-zone model page.",
                translation_domain=DOMAIN,
                translation_key="set_thermal_params_zone_field_one_zone",
                translation_placeholders={"field": field},
            )


def _refuse_house_fields_on_two_zones(
    targets: list[tuple[str, Any]], params: Mapping[str, Any]
) -> None:
    """Refuse a whole-house mass or loss for a two-zone model (D17-s3-02).

    Only a one-zone model reads them (``SINGLE_ZONE_HOUSE_FIELDS``), so on
    two zones the write would be acknowledged and change nothing. Refused
    before any write, by the model's own two-zone answer for the config each
    target coordinator was built from (its published ``effective_config``);
    the error names the fields that do act.
    """
    field = next((k for k in SINGLE_ZONE_HOUSE_FIELDS if params.get(k) is not None), None)
    if field is None:
        return
    for _entry_id, coord in targets:
        if two_zone_from_config(coord.effective_config):
            raise ServiceValidationError(
                f"{field} applies to a one-zone model only; this install runs "
                "two zones. Set upper_floor_thermal_mass and "
                "lower_floor_thermal_mass on this action, and each zone's heat "
                "loss on the options' Two-zone model page.",
                translation_domain=DOMAIN,
                translation_key="set_thermal_params_house_field_two_zone",
                translation_placeholders={"field": field},
            )


def _refuse_presence_without_tank(
    params: Mapping[str, Any], targets: list[tuple[str, Any]]
) -> None:
    """Refuse ``dhw_windows`` or ``dhw_tank_volume`` naming an entry with no hot water.

    Both are presence keys (``dhw_enabled_from_config``): stored on such an
    entry they configured a tank it never had, and the plan heated it (carry 0
    of R11-D12-apply-schedule-dhw). Switching hot water on is apply_topology's
    ``dhw`` field, so the call is refused, as set_boost refuses a hot-water
    boost there.
    """
    presence = sorted(k for k in _HOT_WATER_PRESENCE_KEYS if params.get(k) is not None)
    if presence:
        keys = ", ".join(presence)
        _refuse_hot_water_without_tank(
            targets, "set_thermal_params_no_hot_water",
            f"{keys} would configure a tank it does not have", keys=keys)


async def handle_set_thermal_params(hass: HomeAssistant, call: ServiceCall) -> None:
    """Handle the set_thermal_parameters service call."""
    params = dict(call.data)
    targets = _loaded_coordinators(hass, params.pop("entry_id", None))

    # The hot water windows are parsed before anything is written. The
    # coordinator used to log a WARNING and silently drop an unparseable
    # spec while the call reported success — the same swallow class as
    # #294, found by the handler sweep — and apply_schedule already
    # refuses the identical input, so this service now does too.
    # Both parsers, flat one first: that is exactly the pair, in that
    # order, the write path (async_update_thermal_params) runs, and it
    # drops the whole write when either raises. Gating a weekly spec on
    # the weekly parser alone let "Sa,Su 08:00-09:30" through — the
    # weekly chunker reassembles a selector's comma, the flat parser
    # splits on it — so the call was acknowledged and the write dropped
    # with a WARNING (#321).
    if params.get(CONF_DHW_WINDOWS) is not None:
        raw_windows = params[CONF_DHW_WINDOWS]
        try:
            parse_windows(raw_windows)
            parse_weekly_windows(raw_windows)
        except DHWWindowError as err:
            raise _windows_refused(err.reason, err.token) from err

    _refuse_presence_without_tank(params, targets)

    # #1910: the quiet specs get the same pre-write refusal, canonicalised
    # so what is stored is what the optimizer will read back, plus the
    # cross-spec overlap rule judged against each coordinator's effective
    # hot-water spec. The stored quiet rows come from the published
    # config view (#1739), the same interface the deadband pair below uses.
    if any(
        params.get(k) is not None
        for k in (CONF_QUIET_SILENT_WINDOWS, CONF_QUIET_OFF_WINDOWS)
    ):
        for _entry_id, coord in targets:
            stored = EntryConfig.from_mapping(coord.effective_config)
            _refuse_quiet(
                params,
                stored.quiet_silent_windows,
                stored.quiet_off_windows,
                coord.configured_dhw_windows(),
                dhw_override=params.get(CONF_DHW_WINDOWS),
            )
        params = {**params, **_canonical_quiet_updates(params)}

    # Same deadband rule apply_schedule enforces, checked against the
    # *effective* pair per coordinator before anything is written — the
    # schema cannot express a cross-field rule, and a minimum at or above
    # the setpoint is the one configuration the solver silently cannot
    # satisfy.
    wanted_min = params.get("dhw_min_temperature")
    wanted_set = params.get("dhw_setpoint")
    if wanted_min is not None or wanted_set is not None:
        for _entry_id, coord in targets:
            # Each coordinator's effective pair, read through the published
            # read-only view (#1739): the service is invoked by Home
            # Assistant far from the coordinator, so the view is the
            # interface here, not an injected parameter.
            setpoint = (
                wanted_set
                if wanted_set is not None
                else coord.thermal_params.dhw_setpoint
            )
            minimum = (
                wanted_min
                if wanted_min is not None
                else coord.thermal_params.dhw_min_temp
            )
            ceiling = float(setpoint) - DHW_MIN_TEMP_SETPOINT_MARGIN
            if float(minimum) > ceiling:
                raise ServiceValidationError(
                    f"A hot water minimum of {float(minimum):g} °C "
                    f"leaves no deadband below the {float(setpoint):g} °C "
                    f"setpoint; it must be at most {ceiling:g} °C",
                    translation_domain=DOMAIN,
                    translation_key="set_thermal_params_dhw_min_no_deadband",
                    translation_placeholders={
                        "minimum": f"{float(minimum):g}",
                        "setpoint": f"{float(setpoint):g}",
                        "ceiling": f"{ceiling:g}",
                    },
                )

    _refuse_house_fields_on_two_zones(targets, params)
    _refuse_zone_fields_on_one_zone(targets, params)

    _LOGGER.info("Updating thermal parameters: %s", params)
    for _entry_id, coord in targets:
        await coord.async_update_thermal_params(params)

async def handle_simulate_plan(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    """Price a hypothetical comfort choice without disturbing operation.

    Backs the dashboard card's what-if simulator. Returns a response rather
    than firing an event so the card can await the answer directly, and the
    coordinator rate-limits the underlying solve so that dragging a slider
    cannot trigger one solve per pixel.

    ``async_simulate`` reports a what-if that could not run as an
    ``{"error": ...}`` entry in its response — a contract its internal
    callers (the fuse advisor, the price tiles) consume — so the raise
    the action-exceptions rule wants (#294) happens here, where the only
    consumer is a user. Every answer carrying an ``error`` key is refused,
    an empty text too, so the card renders the refusal's translation from
    its except branch and never the coordinator's English (#3798); Home
    Assistant surfaces the failed call as a toast.
    """
    # ``None`` means "not supplied"; an empty string is a real value that
    # simulates removing the hot water demand windows entirely.
    overrides = {k: v for k, v in call.data.items() if v is not None}
    results: dict[str, Any] = {}
    for entry_id, coord in _loaded_coordinators(hass):
        # #1910: refuse an overlapping or unparseable what-if the same way
        # the save path refuses it, before the solve runs -- judged against
        # the coordinator's published config view (#1739) with the call's
        # rows folded in.
        if any(
            k in overrides for k in (CONF_QUIET_SILENT_WINDOWS, CONF_QUIET_OFF_WINDOWS)
        ):
            stored = EntryConfig.from_mapping(coord.effective_config)
            overrides = {**overrides, **_refuse_quiet(
                overrides,
                stored.quiet_silent_windows,
                stored.quiet_off_windows,
                coord.configured_dhw_windows(),
                dhw_override=overrides.get(CONF_DHW_WINDOWS),
            )}
        results[entry_id] = await coord.async_simulate(overrides, steady=True)
    errors = {
        entry_id: answer
        for entry_id, answer in results.items()
        if isinstance(answer, dict) and "error" in answer  # an empty text too (#3798)
    }
    if errors:
        raise _simulate_refused(", ".join(errors), next(iter(errors.values())))
    return {"results": results}

async def handle_assign_entity(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    """Assign or clear one optional sensor from the setup diagram.

    Item 32's click-to-assign. It writes the same options the config flow
    writes, through the same reload, so an assignment made on the card and
    one made in the options pages are indistinguishable afterwards.

    Two checks the schema cannot make. The entity must exist -- a config
    flow's picker can only offer real entities, and this service is
    callable directly, so without this a typo would be stored and the
    model would plan against a sensor that never reports. And its domain
    must be one the slot accepts: assigning a switch to a temperature slot
    is the mistake a clickable diagram makes easy, and it produces a model
    quietly planning against nonsense rather than an error.
    """
    key = call.data["key"]
    raw = str(call.data["entity_id"]).strip()
    target_entry = call.data.get("entry_id")

    if raw:
        if hass.states.get(raw) is None:
            raise ServiceValidationError(
                f"Entity {raw} does not exist",
                translation_domain=DOMAIN,
                translation_key="assign_entity_missing",
                translation_placeholders={"entity_id": raw},
            )
        domains = setup_slots.ASSIGNABLE_KEYS[key]
        domain = raw.split(".", 1)[0]
        if domain not in domains:
            raise ServiceValidationError(
                f"{raw} is a {domain} entity; {key} accepts "
                f"{', '.join(domains)}",
                translation_domain=DOMAIN,
                translation_key="assign_entity_wrong_domain",
                translation_placeholders={
                    "entity_id": raw,
                    "domain": domain,
                    "key": key,
                    "domains": ", ".join(domains),
                },
            )

    targets = _loaded_entries(hass, target_entry)

    # ``None`` rather than "" for a cleared slot: that is what the options
    # flow stores, and what every reader treats as absent.
    value = raw or None
    setpoint = call.data.get("manual_setpoint")
    write_setpoint = (
        setpoint is not None and key == CONF_MIXING_VALVE_TARGET_ENTITY
    )
    # A slot can be an identity slot: re-derive the unique id with it, as the
    # options flow does (D10-s1-01). Every entry is judged before one is
    # written, so a refusal leaves them all as they were (#4465).
    writes = []
    taken: set[str] = set()
    for entry in targets:
        options = {**dict(entry.options), key: value}
        if write_setpoint:
            options[CONF_MIXING_VALVE_TARGET] = float(setpoint)
        try:
            identity = identity_update(hass, entry, options=options)
            unique_id = identity.get("unique_id")
            if unique_id in taken:
                raise AbortFlow("already_configured")
        except AbortFlow as err:
            raise ServiceValidationError(
                f"With this value for {key}, two entries would describe the same heat pump. Nothing was changed",
                translation_domain=DOMAIN,
                translation_key="assign_entity_duplicate",
                translation_placeholders={"key": key},
            ) from err
        if unique_id is not None:
            taken.add(unique_id)
        writes.append((entry, options, identity))
    for entry, options, identity in writes:
        hass.config_entries.async_update_entry(entry, options=options, **identity)

    _LOGGER.info(
        "Assigned %s = %s on %d entry(ies)", key, value, len(targets)
    )
    result: dict[str, Any] = {"key": key, "entity_id": value}
    if write_setpoint:
        result["manual_setpoint"] = float(setpoint)
    return result

def _refuse_plumbing(layout: str, answers: Mapping[str, Any], config: Mapping[str, Any], dhw: bool | None) -> None:
    """Refuse a plumbing answer the layout or the hot-water tank, as this write leaves them, has no pipe for."""
    if answers.keys() & valve_store.PLUMBING_ANSWERS.keys() and layout != valve_store.PLUMBING_LAYOUT:
        # The joining pipes exist only between the two tanks of two_tank_4way.
        raise ServiceValidationError(
            f"How the tanks are joined applies only to the "
            f"{topology.LAYOUTS[valve_store.PLUMBING_LAYOUT].label} layout",
            translation_domain=DOMAIN,
            translation_key="apply_topology_plumbing_layout",
            translation_placeholders={"layout": topology.LAYOUTS[valve_store.PLUMBING_LAYOUT].label},
        )
    if process_plant.dhw_answers_refused(answers, config, dhw):
        raise ServiceValidationError(
            "The hot-water exchanger applies only to a separate hot-water tank",
            translation_domain=DOMAIN, translation_key="apply_topology_exchanger_tank")


def _layout_in_force(layout: str | None, config: Mapping[str, Any]) -> str:
    """The layout ``config`` runs: the one named, refused when it cannot honor it, else the model's own."""
    p = ThermalParameters.from_config(dict(config))
    if layout is None:
        return p.topology_layout
    if topology_layout_valid(
        layout,
        two_zone=p.two_zone_enabled,
        throttling=mixing_valve.is_throttling(p.mixing_valve_mode),
        wood_probe=p.wood_tank_configured,
    ):
        return layout
    drawn = topology.LAYOUTS[layout]
    raise ServiceValidationError(
        f"This system cannot use the {drawn.label} layout: it needs {drawn.requirement}",
        translation_domain=DOMAIN,
        translation_key="apply_topology_unsupported",
        translation_placeholders={"layout": drawn.label, "requirement": drawn.requirement},
    )


async def handle_apply_topology(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    """Store the layout the card's editor snapped to (v3.16.0).

    Mirrors assign_entity's discipline: server-side validation, an
    options write, the ordinary reload. The schema already restricts
    the key to selectable catalog entries; what it cannot know is
    whether THIS configuration can honor it — a two-tank layout needs
    a wood probe, a valved layout needs a valve — so that is checked
    per entry here, and the rejection names the requirement so the
    editor can show it verbatim.

    A call that names no layout leaves the stored choice alone: the model
    falls back while a tank it needs is off, and returns to it afterwards.
    """
    layout = call.data.get("layout")
    positions = call.data.get("positions")
    target_entry = call.data.get("entry_id")

    targets = _loaded_entries(hass, target_entry)

    plumbing = {k: call.data[k] for k in _PLUMBING_ANSWERS if k in call.data}
    toggles = {
        opt: bool(call.data[field])
        for field, opt in (
            ("dhw", CONF_DHW_ENABLED),
            ("wood", CONF_WOOD_FURNACE_ENABLED),
        )
        if field in call.data
    }
    written = {**({CONF_TOPOLOGY_LAYOUT: layout} if layout else {}), **plumbing, **toggles}
    if not written and positions is None:
        return {"layout": None, "reason": "nothing to apply"}
    for entry in targets:
        merged = {**entry.data, **entry.options, **toggles}
        _refuse_plumbing(_layout_in_force(layout, merged), plumbing, merged, call.data.get("dhw"))

    for entry in targets:
        options = {**dict(entry.options), **written}
        if positions is not None:
            options[CONF_TOPOLOGY_POSITIONS] = {
                place: [float(x), float(y)]
                for place, (x, y) in positions.items()
            }
        if toggles.get(CONF_DHW_ENABLED) and {**entry.data, **options}.get(CONF_DHW_TANK_VOLUME) is None:
            options[CONF_DHW_TANK_VOLUME] = DEFAULT_DHW_TANK_VOLUME
        hass.config_entries.async_update_entry(entry, options=options)

    _LOGGER.info("Topology %s stored on %d entry(ies)", written, len(targets))
    return {"layout": layout}

async def handle_apply_schedule(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    """Persist a schedule the user built in the what-if simulator.

    The simulator deliberately runs against a copy of the configuration, so
    nothing it does survives. This is the deliberate second step: it writes
    the same fields into the config entry's options, where they become the
    schedule the optimizer actually plans against.

    Writing options triggers ``async_update_options``, which reloads the
    entry — so the next plan is computed from the new schedule without the
    user restarting anything.
    """
    data = dict(call.data)
    # Resolved first, as in every sibling: an empty call naming no entry, or
    # with none loaded, is refused, not "nothing to apply" (D10-s1-51).
    targets = _loaded_entries(hass, data.pop("entry_id", None))

    updates: dict[str, Any] = {}
    for key in (
        CONF_DAY_START_HOUR,
        CONF_DAY_END_HOUR,
        CONF_COMFORT_TEMP_DAY,
        CONF_DHW_MIN_TEMP, CONF_DHW_SETPOINT, CONF_TARGET_TEMP,
    ):
        if data.get(key) is not None:
            updates[key] = data[key]

    # Validate and normalise the windows before storing them. A malformed
    # spec written to options would fail on every subsequent load, turning
    # a mistyped time into a broken integration; parsing here converts that
    # into a rejected service call instead. Round-tripping through the
    # parser also canonicalises the format, so what is stored is what the
    # optimizer will read back.
    if data.get(CONF_DHW_WINDOWS) is not None:
        raw = data[CONF_DHW_WINDOWS]
        try:
            # Weekly specs (#3) normalise through their own round trip;
            # the flat formatter would silently drop the day selectors
            # and turn "weekdays 06-07, weekend 08-09" into "06-07,
            # 08-09" every day -- a behaviour change wearing a
            # canonicalisation costume.
            weekly = parse_weekly_windows(raw)
            updates[CONF_DHW_WINDOWS] = (
                format_weekly_windows(weekly)
                if weekly is not None
                else format_windows(parse_windows(raw))
            )
        except DHWWindowError as err:
            raise _windows_refused(err.reason, err.token) from err

    updates.update(_quiet_schedule_fields(data))  # #1910: quiet rows + fraction

    if not updates:
        return {"updated": {}, "reason": "nothing to apply"}

    # The comfort band's cross-field rules, the same ones the config flow
    # runs. This service writes `comfort_temp_day` and the day window
    # straight into the entry options, and the only thing standing between
    # a call and stored configuration was the schema's 5-30 range: a
    # daytime temperature below the stored night one, or a day window that
    # never opens, went in unremarked and left the plan in a contradiction
    # nothing downstream reports.
    #
    # Only violations this call INTRODUCES may refuse it. Judging the
    # merged result outright would make the service fail on a
    # contradiction already sitting in the entry's options and untouched
    # by the call -- and one is genuinely out there, because until v5.1.7
    # the thermostat slider ran to `max_temp + 1` and wrote it unchecked,
    # so a single tap on its top notch stored `target 24` against a
    # `max 23` ceiling. A nightly `dhw_windows` automation would then have
    # started throwing at 03:00 about a ceiling it never mentioned. The
    # stored contradiction is real and worth telling the user about, but
    # a repair issue is where that belongs (`_audit_comfort_band` in the
    # coordinator), not an unrelated service call's exception.
    #
    # The call may still update one half of a pair and collide with the
    # stored other half, so both sides are evaluated against the
    # *effective* values, not the call's own.
    for entry in targets:
        stored = {**entry.data, **entry.options}
        already = {
            (v.field, v.code) for v in comfort_band.violations({}, stored)
        }
        introduced = [
            v
            for v in comfort_band.violations(updates, stored)
            if (v.field, v.code) not in already
        ]
        if introduced:
            raise ServiceValidationError(
                comfort_band.describe(introduced), translation_domain=DOMAIN,
                translation_key=f"comfort_band_{introduced[0].variant}",
                translation_placeholders=comfort_band.numbers(introduced))

    # The hot water minimum has to clear a deadband below the setpoint, and
    # the setpoint is per entry, so this cannot live in the schema. Check
    # every target before writing to any of them: a call that fails halfway
    # would leave two heat pumps on different schedules with no indication
    # of which ones took.
    #
    # The solver treats the tank limits as *soft* penalties, so an
    # impossible minimum is not rejected downstream -- the plan would simply
    # sit in permanent slight violation, which is close to undiagnosable
    # from the outside. Hence a hard failure here.
    if CONF_DHW_MIN_TEMP in updates or CONF_DHW_SETPOINT in updates:
        for entry in targets:
            stored = {**entry.data, **entry.options}
            wanted, setpoint, ceiling = comfort_band.dhw_deadband(updates, stored)
            if wanted > ceiling:
                raise ServiceValidationError(
                    f"A hot water minimum of {wanted:g} °C leaves no "
                    f"deadband below the {setpoint:g} °C setpoint; it "
                    f"must be at most {ceiling:g} °C",
                    translation_domain=DOMAIN,
                    translation_key="apply_schedule_dhw_min_no_deadband",
                    translation_placeholders={
                        "minimum": f"{wanted:g}",
                        "setpoint": f"{setpoint:g}",
                        "ceiling": f"{ceiling:g}",
                    },
                )

    _refuse_quiet_conflicts(updates, targets)  # #1910: overlaps, per entry

    updated: dict[str, Any] = {}
    for entry in targets:
        own = _hot_water_kept(
            updates, {**entry.data, **entry.options}, _HOT_WATER_SCHEDULE_KEYS)
        if not own:
            continue
        options = {**dict(entry.options), **own}
        hass.config_entries.async_update_entry(entry, options=options)
        updated[entry.entry_id] = own

    if not updated:
        return {"updated": {}, "reason": "nothing to apply"}
    _LOGGER.info("Applied schedule to %d entry(ies): %s", len(updated), updated)
    return {"updated": updated}


#: The schedule keys that set up a hot-water tank: its demand windows, its
#: usable minimum and its setpoint (R11-D12-apply-schedule-dhw).
_HOT_WATER_SCHEDULE_KEYS = frozenset({CONF_DHW_WINDOWS, CONF_DHW_MIN_TEMP, CONF_DHW_SETPOINT})
#: The set_thermal_parameters keys that ``dhw_enabled_from_config`` reads as a
#: tank's presence, refused on an entry with no hot water
#: (R11-D12-apply-schedule-dhw, carry 0).
_HOT_WATER_PRESENCE_KEYS = frozenset({CONF_DHW_WINDOWS, CONF_DHW_TANK_VOLUME})


def _hot_water_kept(
    updates: dict[str, Any], stored: Mapping[str, Any], hot_water_keys: frozenset[str]
) -> dict[str, Any]:
    """The part of a validated service call one entry stores.

    An entry with no hot water (``dhw_enabled_from_config``) stores none of
    ``hot_water_keys``. ``dhw_windows`` is a presence key: stored on an entry
    with no explicit switch, it configured a tank the install never had, and
    the plan heated it (survey P2-G2). The minimum
    and setpoint of an absent tank are settings nothing reads until a
    topology change adopts them unseen. Switching hot water on is
    ``apply_topology``'s ``dhw`` field.
    """
    if dhw_enabled_from_config(stored):
        return dict(updates)
    return {k: v for k, v in updates.items() if k not in hot_water_keys}

def _manual_targets(
    hass: HomeAssistant, target_entry: str | None
) -> list[tuple[str, HeatPumpOptimizerCoordinator]]:
    """Loaded coordinators the manual-plan services should act on."""
    return _loaded_coordinators(hass, target_entry)

async def handle_apply_manual_plan(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    """Pin *when* space heating and hot water run for the rest of the day.

    Unlike apply_schedule, which only shifts the envelope the optimizer
    keeps re-deciding inside, this fixes the actual run slots until
    ``expires_at`` (20 hours from now by default). The pins are validated
    in full *before* any coordinator is touched, so a rejected call leaves an
    existing override completely untouched. Safety still wins: the optimizer
    releases a forced-off slot if the house or tank would breach a hard
    floor — see the coordinator and optimizer for how.
    """
    data = dict(call.data)
    target_entry = data.pop("entry_id", None)
    now = dt_util.now()

    raw_expires = data.get("expires_at")
    if raw_expires is None:
        # Measured from this moment, not from the end of the day. A midnight
        # expiry shrank as the day wore on -- an override applied at 22:00
        # lasted two hours -- and the card's edit ceiling had to track it,
        # or slots showed as pinned past the point `channel_pins` frees them.
        expires_at = utc_shift(now, timedelta(hours=MANUAL_PLAN_WINDOW_HOURS))
    else:
        parsed = dt_util.parse_datetime(raw_expires)
        if parsed is None:
            raise ServiceValidationError(
                f"Invalid expires_at {raw_expires!r}: "
                f"not an ISO 8601 datetime",
                translation_domain=DOMAIN,
                translation_key="manual_plan_invalid_expires_at",
                translation_placeholders={"expires_at": str(raw_expires)},
            )
        expires_at = parsed

    # Validate once, up front. build_override raises for a past expiry, an
    # unparseable slot, an end at or before its start, or overlapping slots.
    try:
        override = build_override(
            dhw_slots=data.get("dhw_slots"),
            space_slots=data.get("space_slots"),
            expires_at=expires_at,
            now=now,
        )
    except ManualPlanError as err:
        raise ServiceValidationError(
            _english(f"manual_plan_{err.reason}", err.placeholders),
            translation_domain=DOMAIN,
            translation_key=f"manual_plan_{err.reason}",
            translation_placeholders=err.placeholders,
        ) from err

    applied: dict[str, Any] = {}
    first = True
    for entry_id, coord in _manual_targets(hass, target_entry):
        # Reuse the already-validated override for the first (usually only)
        # entry; give any further entries their own copy so the transient
        # safety-release annotations of one never bleed into another.
        this_override = override if first else build_override(
            dhw_slots=data.get("dhw_slots"),
            space_slots=data.get("space_slots"),
            expires_at=expires_at,
            now=now,
        )
        first = False
        applied[entry_id] = await coord.async_apply_manual_plan(this_override)

    _LOGGER.info("Applied manual plan to %d entry(ies)", len(applied))
    return {"applied": applied}

async def handle_clear_manual_plan(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    """Remove any manual override so planning reverts to fully automatic."""
    target_entry = dict(call.data).get("entry_id")
    cleared: list[str] = []
    for entry_id, coord in _manual_targets(hass, target_entry):
        await coord.async_clear_manual_plan()
        cleared.append(entry_id)
    return {"cleared": cleared}

async def handle_reset_heat_loss(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    """Return the named heat-loss learners (default both) to the configuration and re-plan."""
    data = dict(call.data)
    learners = tuple(data.get("learners") or HEAT_LOSS_LEARNERS)
    reset: list[str] = []
    for entry_id, coord in _manual_targets(hass, data.get("entry_id")):
        await coord.async_reset_heat_loss_learners(learners)
        await coord.async_request_refresh()
        reset.append(entry_id)
    return {"reset": reset, "learners": list(learners)}

async def handle_factory_reset(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    """One entry's ``scope`` to its defaults, after an undo point; the entry is set up again."""
    data = dict(call.data)
    for _, coord in _manual_targets(hass, data["entry_id"]):
        if not await async_factory_reset(coord, data["scope"]):
            raise HomeAssistantError(
                f"The factory reset of {data['entry_id']} was not applied: Home "
                "Assistant refused to unload the entry, or a learned store could not be read "
                "(the log names it); settings and learned state are unchanged",
                translation_domain=DOMAIN,
                translation_key="factory_reset_not_applied",
                translation_placeholders={"entry_id": data["entry_id"]},
            )
    return {"reset": data["entry_id"], "scope": data["scope"]}

async def handle_restore_snapshot(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    """Roll the learners back to the newest trustworthy snapshot (#42).

    A rollback that found nothing to roll back to is an operational
    failure, not an empty success: until #294 the call answered
    ``{"restored": []}`` and an automation could not tell a refused
    rollback from a completed one. The qualifying-snapshot rule stays in
    the coordinator; the raise lives here because that is where the
    caller is.

    ``source: refit`` accepts the drift advisor's heat-loss refit instead
    (#1936), through the same restore machinery and refused the same way
    when none is on offer.
    """
    data = dict(call.data)
    target_entry = data.get("entry_id")
    from_refit = data.get("source") == "refit"
    restored: list[str] = []
    unqualified: list[str] = []
    for entry_id, coord in _manual_targets(hass, target_entry):
        if await (
            async_adopt_heat_loss_refit(coord)
            if from_refit
            else coord.async_restore_learned_snapshot()
        ):
            restored.append(entry_id)
        else:
            unqualified.append(entry_id)
    if unqualified and from_refit:
        entry_ids = ", ".join(unqualified)
        raise HomeAssistantError(
            f"No heat-loss refit is on offer for {entry_ids}: a refit needs "
            f"an active drift alarm and {REFIT_SETTLED_DAYS:g} settled days "
            "of evidence",
            translation_domain=DOMAIN,
            translation_key="restore_learned_snapshot_no_refit",
            translation_placeholders={"entry_ids": entry_ids},
        )
    if unqualified:
        entry_ids = ", ".join(unqualified)
        raise HomeAssistantError(
            f"No learner snapshot qualifies for restore for {entry_ids}: "
            "a snapshot needs healthy inputs and in-band accuracy at its "
            "capture time",
            translation_domain=DOMAIN,
            translation_key="restore_learned_snapshot_no_snapshot",
            translation_placeholders={"entry_ids": entry_ids},
        )
    return {"restored": restored}

async def handle_diagnose_interval(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    """Attribute the last settled interval's residual (T6 #52)."""
    target_entry = dict(call.data).get("entry_id")
    reports: dict[str, Any] = {}
    failed: dict[str, ProcessWorkerUnavailable] = {}
    for entry_id, coord in _manual_targets(hass, target_entry):
        # The button's snapshot path; a bound method on the executor read
        # live coordinator state off the loop (#1529).
        try:
            reports[entry_id] = await coord.async_diagnose_interval()
        except ProcessWorkerUnavailable as err:
            # A worker that timed out or could not run the job: the service
            # call failed, so it says so in the shape the other services use,
            # not as the worker's own RuntimeError.
            failed[entry_id] = err
    if failed:
        entry_ids = ", ".join(failed)
        error = next(iter(failed.values()))
        # The worker's own text is for the debug log, not the user's language (#3798, #4467).
        _LOGGER.debug("The interval diagnosis could not run for %s: %s", entry_ids, error)
        raise HomeAssistantError(
            f"The interval diagnosis could not run for {entry_ids}",
            translation_domain=DOMAIN,
            translation_key="diagnose_interval_failed",
            translation_placeholders={"entry_ids": entry_ids},
        ) from error
    return {"diagnosis": reports}


async def handle_debug_collect(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    """Start, stop or read each targeted entry's debug collection (#1939)."""
    data = dict(call.data)
    return {"debug": {
        entry.entry_id: debugger.async_command(hass, entry, data["action"])
        for entry in _loaded_entries(hass, data.get("entry_id"))
    }}


def _assistant_target_entry(hass: HomeAssistant, target_entry: str | None) -> HeatPumpOptimizerConfigEntry:
    """Resolve one loaded config entry for assistant actions."""
    entries = _loaded_entries(hass, target_entry)
    if len(entries) > 1:
        raise ServiceValidationError(
            "Multiple Heat Pump Optimizer config entries are loaded; specify entry_id.",
            translation_domain=DOMAIN,
            translation_key="assistant_entry_id_required",
        )
    return entries[0]


def _entry_brief(
    hass: HomeAssistant,
    entry: HeatPumpOptimizerConfigEntry,
    ctx: Any,
    translations: Mapping[str, Any],
) -> tuple[Any, dict[str, Any], str]:
    """Build catalog, brief, and prompt or raise the translated HomeAssistantError."""
    try:
        return assistant_flow.build_entry_brief(hass, entry, ctx, translations)
    except ValueError as err:
        raise HomeAssistantError(
            "Could not build the tuning brief for this configuration; verify stored values and try again.",
            translation_domain=DOMAIN,
            translation_key="assistant_brief_failed",
        ) from err


async def handle_export_tuning_brief(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    """Build the redacted tuning brief and prompt without writing state."""
    entry = _assistant_target_entry(hass, dict(call.data).get("entry_id"))
    translations = await settings_index.load_translations(hass, "options")
    _cat, brief, prompt = _entry_brief(hass, entry, assistant_runtime(), translations)
    return {"entry_id": entry.entry_id, "brief": brief, "prompt": prompt}


async def handle_suggest_settings(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    """Validate and optionally stage an assistant reply without writing options."""
    data = dict(call.data)
    answer: str = data.get("answer") or ""
    entity = data.get("ai_task_entity")
    if bool(answer) == bool(entity):
        raise ServiceValidationError(
            "Fill either the reply field or the AI Task entity, not both.",
            translation_domain=DOMAIN,
            translation_key="assistant_one_source",
        )
    entry = _assistant_target_entry(hass, data.get("entry_id"))
    ctx = assistant_runtime()
    translations = await settings_index.load_translations(hass, "options")
    catalog, brief, prompt = _entry_brief(hass, entry, ctx, translations)
    if entity:
        try:
            answer = await assistant_flow.async_answer_from_ai_task(hass, entity, prompt, tuple(catalog.items))
        except assistant_flow.AssistantTransportError as err:
            if err.kind == "unavailable":
                raise ServiceValidationError(
                    "No AI Task entity that can generate data is available. Choose another entity or use the copy-and-paste assistant.",
                    translation_domain=DOMAIN,
                    translation_key="assistant_ai_task_unavailable",
                ) from err
            raise HomeAssistantError(
                "The AI Task entity did not return a usable answer within 60 seconds. Try again, or use the copy-and-paste assistant.",
                translation_domain=DOMAIN,
                translation_key="assistant_ai_task_failed",
            ) from err

    stored = ctx.in_force(entry)
    parsed = assistant.parse_tuning_answer(
        answer, catalog, stored, assistant_flow.shape_tuple
    )
    if parsed.error == "too-many-items":
        raise ServiceValidationError(
            "The reply lists more than 12 items. Ask the assistant for at most 12 settings and paste again.",
            translation_domain=DOMAIN,
            translation_key="assistant_too_many",
        )
    if parsed.error:
        raise ServiceValidationError(
            "That reply could not be read as an hpo-suggest/1 JSON object. Paste the assistant's JSON reply and try again.",
            translation_domain=DOMAIN,
            translation_key="assistant_bad_format",
        )

    staged_slot = None
    if data.get("stage") and parsed.accepted:
        staged_slot = assistant_flow.stage_proposal(
            entry, parsed.accepted, parsed.refused
        )

    return {
        "entry_id": entry.entry_id,
        "brief": brief,
        "accepted": [
            {"key": i.key, "value": i.value, "current": stored.get(i.key, "unset"), "reason": i.reason, "page": i.page}
            for i in parsed.accepted
        ],
        "refused": [
            {"key": r.key, "value": r.value, "reason_class": r.reason_class, "detail": r.detail}
            for r in parsed.refused
        ],
        "unchanged": list(parsed.unchanged),
        "staged": staged_slot is not None,
        "staged_at": staged_slot.staged_at.isoformat() if staged_slot is not None else None,
    }


def async_register_services(hass: HomeAssistant) -> None:
    """The service handlers, registered by ``async_setup``.

    They take ``hass`` explicitly and close over nothing else: which
    entries a call acts on is decided when the call arrives, from the
    entries Home Assistant holds and their state, never from anything
    captured at setup.

    Ten actions are registered through ``async_register_admin_service``: the
    eight that write options or stored state, plus the two read-only AI setup
    assistant actions. A logged-in non-administrator is refused with
    ``Unauthorized`` before the handler runs; a call with no user runs.
    The helper passes ``supports_response`` through and returns the handler's
    response from Home Assistant 2025.6.0, the floor ``hacs.json`` declares.
    Operational controls (mode, away, boost, a manual plan) and the other
    read-only actions stay open to every user, as the entities they mirror are.
    """
    hass.services.async_register(
        DOMAIN,
        SERVICE_RUN_OPTIMIZATION,
        partial(handle_run_optimization, hass),
        schema=SERVICE_SCHEMA_RUN_OPTIMIZATION,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_MODE,
        partial(handle_set_mode, hass),
        schema=SERVICE_SCHEMA_SET_MODE,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_AWAY,
        partial(handle_set_away, hass),
        schema=SERVICE_SCHEMA_SET_AWAY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_BOOST,
        partial(handle_set_boost, hass),
        schema=SERVICE_SCHEMA_SET_BOOST,
    )
    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_SET_THERMAL_PARAMS,
        partial(handle_set_thermal_params, hass),
        schema=SERVICE_SCHEMA_SET_THERMAL_PARAMS,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SIMULATE_PLAN,
        partial(handle_simulate_plan, hass),
        schema=SERVICE_SCHEMA_SIMULATE_PLAN,
        supports_response=SupportsResponse.ONLY,
    )
    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_APPLY_SCHEDULE,
        partial(handle_apply_schedule, hass),
        schema=SERVICE_SCHEMA_APPLY_SCHEDULE,
        supports_response=SupportsResponse.OPTIONAL,
    )
    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_ASSIGN_ENTITY,
        partial(handle_assign_entity, hass),
        schema=SERVICE_SCHEMA_ASSIGN_ENTITY,
        supports_response=SupportsResponse.OPTIONAL,
    )
    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_APPLY_TOPOLOGY,
        partial(handle_apply_topology, hass),
        schema=SERVICE_SCHEMA_APPLY_TOPOLOGY,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_APPLY_MANUAL_PLAN,
        partial(handle_apply_manual_plan, hass),
        schema=SERVICE_SCHEMA_APPLY_MANUAL_PLAN,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_CLEAR_MANUAL_PLAN,
        partial(handle_clear_manual_plan, hass),
        schema=SERVICE_SCHEMA_CLEAR_MANUAL_PLAN,
        supports_response=SupportsResponse.OPTIONAL,
    )
    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_RESTORE_SNAPSHOT,
        partial(handle_restore_snapshot, hass),
        schema=SERVICE_SCHEMA_RESTORE_SNAPSHOT,
        supports_response=SupportsResponse.OPTIONAL,
    )
    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_RESET_HEAT_LOSS,
        partial(handle_reset_heat_loss, hass),
        schema=SERVICE_SCHEMA_RESET_HEAT_LOSS,
        supports_response=SupportsResponse.OPTIONAL,
    )
    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_FACTORY_RESET,
        partial(handle_factory_reset, hass),
        schema=SERVICE_SCHEMA_FACTORY_RESET,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_DIAGNOSE_INTERVAL,
        partial(handle_diagnose_interval, hass),
        schema=SERVICE_SCHEMA_DIAGNOSE_INTERVAL,
        supports_response=SupportsResponse.OPTIONAL,
    )
    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_DEBUG_COLLECT,
        partial(handle_debug_collect, hass),
        schema=SERVICE_SCHEMA_DEBUG_COLLECT,
        supports_response=SupportsResponse.OPTIONAL,
    )
    async_register_admin_service(
        hass, DOMAIN, SERVICE_EXPORT_TUNING_BRIEF, partial(handle_export_tuning_brief, hass),
        schema=SERVICE_SCHEMA_EXPORT_TUNING_BRIEF, supports_response=SupportsResponse.ONLY,
    )
    async_register_admin_service(
        hass, DOMAIN, SERVICE_SUGGEST_SETTINGS, partial(handle_suggest_settings, hass),
        schema=SERVICE_SCHEMA_SUGGEST_SETTINGS, supports_response=SupportsResponse.ONLY,
    )
