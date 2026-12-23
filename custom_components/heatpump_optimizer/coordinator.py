"""Data coordinator for Heat Pump Cost Optimizer.

The coordinator manages:
1. Fetching electricity prices — from the Tibber API or from the configured
   price entity (``_fetch_tibber_prices`` handles both)
2. Fetching weather forecasts from Home Assistant weather entities
3. Fetching solar radiation, floor return temperature, and DHW temperature
4. Running the MPC optimization (with predictive weather anticipation + DHW)
5. Applying optimization results to heat pump control
"""
from __future__ import annotations

import atexit
import asyncio
import contextvars
import copy
import functools
import inspect
import json
import logging
import math
import os
import pickle
import selectors
import subprocess
import sys
import threading
import time
from types import SimpleNamespace
from bisect import bisect_right
from dataclasses import dataclass, field, replace
from operator import attrgetter
from datetime import datetime, timedelta
from pathlib import Path
from collections.abc import Awaitable, Callable, Mapping, Sequence
from typing import TYPE_CHECKING, Any, Final, NamedTuple, NoReturn, cast

import aiohttp
import numpy as np

from homeassistant.components import mqtt
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STOP, UnitOfSpeed
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed, ServiceValidationError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceEntryType
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.update_coordinator import REQUEST_REFRESH_DEFAULT_COOLDOWN, DataUpdateCoordinator, Debouncer, UpdateFailed
from .entity import action_heating_channels
from .payload import (
    AwayFold,
    Battery,
    ContractComparison,
    CurrentAction,
    DhwAdvisor,
    DhwCandidate,
    DhwForecastStep,
    DhwMixed,
    DhwScheduleStep,
    DhwView,
    Ecl110Payload,
    Ecl110View,
    EnergyTotals,
    ExternalHeatView,
    DiagnosisReport,
    FreqControl,
    FuseAdvisor,
    GridView,
    InputHealthView,
    Insight,
    LearnerProgress,
    LearningView,
    ManualPlan,
    MeasurementView,
    MixingValveView,
    Narrative,
    Payload,
    PlanSettingsView,
    PlanViews,
    PowerHeadroom,
    Pv,
    REASON_BOOST,
    REASON_COMFORT_MODE,
    REASON_IDLE_CAPACITY,
    REASON_UNTAGGED,
    Scores,
    SolarForecastStep,
    SpaceForecastStep,
    SpacePlan,
    ThermalView,
)
from .store import LedgerStore, QuarantiningStore, admitted, load_mapping, save_held
from .entry_config import EntryConfig, factory_settings, undo_point, undone_settings
from homeassistant.util import dt as dt_util

from .const import (
    HOUSE_LOSS_MAX_SAMPLE_HOURS,
    DOMAIN,
    CONF_INDOOR_HUMIDITY_ENTITY,
    CONF_PV_PRODUCTION_ENTITY,
    CONF_INDOOR_TEMP_ENTITY,
    CONF_OUTDOOR_TEMP_ENTITY,
    CONF_SOLAR_RADIATION_ENTITY,
    CONF_FLOOR_RETURN_TEMP_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_MIXING_VALVE_TARGET_ENTITY,
    CONF_BUFFER_ROOM_TEMP_ENTITY,
    CONF_DHW_TEMP_ENTITY,
    CONF_DHW_DISINFECTION_SWITCH_ENTITY,
    CONF_DHW_SCHEDULE_ENABLED,
    CONF_DHW_WINDOWS,
    CONF_DHW_IDLE_MIN_TEMP,
    CONF_DHW_COOLING_RATE,
    CONF_DHW_LEGIONELLA_ENABLED,
    CONF_DHW_LEGIONELLA_TEMP,
    CONF_DHW_LEGIONELLA_INTERVAL_DAYS,
    CONF_TARGET_TEMP,
    buffer_cooling_rate_bounds,
    default_buffer_cooling_rate,
    CONF_BUFFER_COOLING_RATE,
    CONF_BUFFER_TANK_TEMP_ENTITY,
    DEFAULT_HOUSE_HEAT_LOSS_SCALE,
    HOUSE_HEAT_LOSS_SCALE_MAX,
    HOUSE_HEAT_LOSS_SCALE_MIN,
    DEFAULT_LOWER_FLOOR_LOSS_RATIO,
    FACTORY_RESET_SCOPES,
    HEAT_LOSS_LEARNERS,
    LOWER_FLOOR_LOSS_RATIO_MAX,
    LOWER_FLOOR_LOSS_RATIO_MIN,
    MIXING_VALVE_WRITE_EPSILON,
    MODE_AUTO,
    MODE_COMFORT,
    ECONOMY_MIN_TEMP_WIDENING,
    MODE_ECONOMY,
    MODE_LAST_GOOD_MAX_AGE_MINUTES,
    OPERATION_MODES,
    MODE_OFF,
    MODE_BOOST,
    SOLAR_SOURCE_OPEN_METEO,
    CONF_POWER_ENTITY,
    CONF_THERMAL_POWER_ENTITY,
    CONF_COP_ENTITY,
    CONF_ENERGY_ENTITY,
    CONF_HEAT_ENERGY_ENTITY,
    CONF_HOUSE_POWER_ENTITY,
    CONF_COP_SCALE,
    COP_SCALE_MAX,
    COP_SCALE_MIN,
    COP_TRACKING_ERROR_GATE,
    CONF_EXTERNAL_HEAT_ENTITY,
    CONF_VALVE_OUTLET_TEMP_ENTITY,
    CONF_WOOD_TANK_TOP_ENTITY,
    CONF_WOOD_TANK_BOTTOM_ENTITY,
    PRICE_MODEL_STORE_VERSION,
    FUSE_LADDER_A,
    PEAK_GUARD_DISPLACE_NUDGE_C,
    OUTAGE_GAP_MINUTES,
    OUTAGE_RECOVERY_HOURS,
    OUTAGE_DHW_DELAY_MINUTES,
    ACCURACY_STORE_VERSION,
    ENERGY_STORE_VERSION,
    LEDGER_STORE_VERSION,
    SNAPSHOT_STORE_VERSION,
    MANUAL_PLAN_STORE_VERSION,
    MANUAL_PLAN_WINDOW_HOURS,
    VENT_CUSUM_THRESHOLD_C,
    VENT_CUSUM_DRIFT_C,
    VENT_CUSUM_CLIP_C,
    VENT_CUSUM_STARVE_HOURS,
    VENT_CUSUM_REFERENCE_HOURS,
    OPEN_WINDOW_RELAX_C,
    COP_BASELINE_MIN_SAMPLES,
    COP_BASELINE_ALPHA,
    COP_HEALTH_THRESHOLD,
    COP_HEALTH_DRIFT,
    SNOW_CM_PER_MM_WATER,
    SNOW_HEAVY_CM,
    SNOW_ROOF_DAMPING,
    SNOW_ROOF_DAYS,
    CAPACITY_MIN_SAMPLES,
    CAPACITY_FLOOR_FRACTION,
    CAPACITY_FORGET,
    SOLAR_APERTURE_MIN,
    SOLAR_APERTURE_MAX,
    SOLAR_APERTURE_MIN_IRRADIANCE,
    SOLAR_APERTURE_ALPHA,
    SOLAR_APERTURE_MIN_SAMPLES,
    INTERNAL_GAINS_MIN_UA_CONFIDENCE,
    CONFIDENCE_MARGIN_CAP_C,
    MOLD_SURFACE_RH_LIMIT,
    SCORE_FREE_SPAN_RESET,
    TEMPERATURE_UNIT_TO_C,
    OUTDOOR_AIR_RANGE_C,
)
from .const import finite_float
from .inputs import (
    UNBOUNDED,
    InputHealth,
    InputReader,
    InputReading,
    InputReturnWatch,
    age_of,
    delivers_to,
    entry_reader,
    normalize_price_per_kwh,
    on_entity_grid,
    parse_bool,
    read_rooms,
    read_start_hysteresis,
    price_per_kwh,
    stale_summary,
    state_power_kw,
    state_unit,
    temperature_c,
    write_setpoint_c,
)
from .external_heat import (
    ExternalHeatConfig,
    ExternalHeatDetector,
    ExternalHeatObservation,
    wood_mean_temperature,
)
from . import away as away_mode
from . import external_heat as extheat
from . import boost
from .fabric_learning import (
    HOUSE_LOSS_ALPHA,
    HeatLossLearned,
    LEARNER_TRUST_REGION as _LEARNER_TRUST_REGION,
    carried_lower_zone, opening_lower_interval, slab_prior,
    fold_buffer_cooling,
    fold_house_heat_loss_step,
    fold_internal_gains,
    heat_loss_anchors,
    house_loss_confidence,
    house_loss_terms as _house_loss_terms,
    joint_gains_moments,
    learned_zone_temperature as _learned_zone_temperature,
    reanchor_learned,
    reset_joint_gains_moments,
    zone_capacity as _zone_capacity,
)
from . import circulation
from . import cop_law
from . import driving_grade
from . import battery as battery_view
from . import comfort_band
from . import draw_range
from . import heat_energy, heat_price
from . import hybrid_source, learning_freeze, room_source
from . import heat_curve
from . import mixing_valve
from . import off_restore
from . import topology
from . import pv as pv_model
from . import presets
from . import running_signal
from . import scenario_offer, scenario_savings
from .accuracy import (
    COP_REFUSED_BLENDED,
    COP_REFUSED_DISTORTED,
    COP_REFUSED_FROST_BAND,
    COP_REFUSED_FROZEN,
    COP_REFUSED_LEARNING_OFF,
    COP_REFUSED_MODELLED,
    COP_REFUSED_NO_COP,
    COP_REFUSED_NO_HEAT,
    COP_REFUSED_NO_POWER,
    COP_REFUSED_OBSERVED,
    COP_REFUSED_SPAN_OPEN,
    COP_REFUSED_UNALIGNED,
    LEAD_BUCKETS,
    CopInterval,
    MeasuredCop,
    cop_observability,
    pairs_interval,
    AccuracySample,
    AccuracyTracker,
    delivered_ratio,
    REFIT_SETTLED_DAYS,
    heat_loss_refit,
    utc_elapsed_seconds,
)
from .comfort_learning import ComfortLearner, OverrideEvent
from .defrost import DefrostDerate, DefrostWindow, in_frost_band
from . import duty_switch, early_cutoff, fault_hold, frost_hold, pump_arbiter, pump_signals, supply_hold
from . import issues, setpoint_check
from . import quiet_windows
from . import room_record, rooms, slab_keep, slab_seed
from . import price_tiles
from . import solve_gate, whatif
from .pump_mode import FULL_CAPABILITY, ModeCapability
from .pump_signals import PumpSignals, resistive_carve_out
from .manual_plan import (
    CHANNEL_DHW,
    CHANNEL_SPACE,
    ManualOverride,
    ManualPlanError,
)
from .price_model import (
    PriceShapeLearner,
    PriceShapeModel,
    _raw_value,
    entity_priced,
    extend_price_series,
    price_feed,
    PriceFailure,
    fetch_error,
    pull_prices,
)
from . import sysid
from .sysid import HousePlant, SysIdConfig, SystemIdentification, adoption_decision, step_detached
from .plan_slots import plan_slots
from .plan_step import PLAN_STEP_MINUTES, covering_index, hold_current_hour, plan_step_start
from .tariff import CapacityTariff, PeakTracker, peak_tariff_hours, peak_tariff_months
from .grid_fee import (
    GridFeeSchedule,
    fee_bound,
    min_component as grid_fee_min_component,
    max_abs_component as grid_fee_max_abs_component,
)
from .dhw_draws import labels_for
from .dhw_learning import DhwProfileLearner
from .legionella import LegionellaGuard
from .disinfection import DisinfectionSwitch
from .curve_learning import CurveLearner, worst_zone_margin_k
from .currency import feed_currency, figure_currency, resolve_currency
from .drift import utc_shift
from .drift import Cusum, EvidenceLog, comparable_ts, stored_instant, utc_step_starts
from .ledger import (
    SETTLEMENT_KEYS,
    MonthlyLedger,
    explain_metered,
    freeze_month_report,
    month_key,
    roll_receipts,
    stored_reports,
)
from .wear import RiseHold, StartCounter, wear_price_per_start
from . import narrative
from . import diagnosis
from .freq_control import (
    FREQ_MODE_CONTROL,
    FREQ_MODE_OBSERVE,
    FREQ_WRITE_MIN_INTERVAL_S,
    FrequencyMap,
    FrequencyWatchdog,
    defrost_interval,
    resolve_reading,
)
from .flow_lift import FlowCurveBias, charge_offset_priors, curve_supply_temp
from .flow_meter import cop_evidence, cop_scale_step, learns_cop, observe_water, replay_freeze, space_reference_cop, dhw_reference_temp
from .power_guard import GuardState, has_lever, project_window_mean
from .snapshots import BIAS_TRIP_DAYS, SnapshotRing
from .learner_progress import HELD_BY, Freeze, FreezeRecord, LearnerInputs, log_skip, learner_progress, snapshot_rates
from . import pump_schedule
from homeassistant.helpers import issue_registry as ir
from .open_meteo import OpenMeteoSolar
from .wood_fuel import (
    WOOD_SOURCE,
    simulate_wood_slots,
    wood_furnace_on,
    wood_fuel_from_parts,
    wood_fuel_price,
    wood_fuel_sek_per_kwh,
    wood_settlement,
)
from .thermal_model import (
    ThermalModel,
    ThermalParameters,
    ThermalState,
    channel_heating_steps,
    dhw_mixed_litres,
    is_sunlit_interval,
    heat_loss_entity_voids,
    learner_newton_step,
    ROOMS_PARTIAL_FREEZE,
    learner_room_unread,
    mold_safe_room_floor,
    learner_unmetered,
    levels_clamped,
    immersion_level_kw,
    immersion_over,
    plan_step_runs,
    planned_draw_runs,
    flow_setpoint_driven, probe_install,
    partload_factor,
    power_for_heat_per_cop_kw,
    pump_heat_now_kw,
)
from .dhw_schedule import (
    DHWWindowError,
    format_weekly_windows,
    format_windows,
    hour_in_windows,
    hours_until_next_window,
    overlap_fraction,
    parse_weekly_windows,
    parse_windows,
    windows_in_force,
)
from .optimizer import (
    ForecastSeries,
    HeatPumpOptimizer,
    OptimizationConfig,
    OptimizationResult,
    SolveInputs,
    SolveLimits,
    optimize_in_process,
    slab_settlement_cap,
)
# After every other import: the numbers' restores register behind theirs.
from . import number_restore

if TYPE_CHECKING:  # annotations only; tests/hastub carries neither name
    from homeassistant.core import Event
    from homeassistant.helpers.event import EventStateChangedData

_LOGGER = logging.getLogger(__name__)
_create_issue = issues.create_issue
# The learned scale's store key and published attribute are this config key.
_COP_STORE_KEY = CONF_COP_SCALE
#: The COP health watch's memory in the thermal-learning store, keyed apart
#: from its pre-R10-HOTFIX-COP-UNMEASURED "cop_baseline" and "cop_health_cusum",
#: whose samples a heat measurement never vouched for: the key is the provenance.
_COP_BASELINE_KEY: Final = "cop_baseline_measured"
_COP_HEALTH_CUSUM_KEY: Final = "cop_health_cusum_measured"

# Forecast wind speed arrives in whatever unit the user's Home Assistant is
# configured for, so it has to be converted explicitly rather than guessed.
# Forecast precipitation likewise, per hour into the mm the model reads:
# an inch entity's 0.1 in/h is 2.54 mm/h, not 0.1 (#1513 follow-up).
_PRECIPITATION_UNIT_TO_MM: dict[Any, float] = {"mm": 1.0, "cm": 10.0, "in": 25.4}

_WIND_UNIT_TO_MS = {
    UnitOfSpeed.METERS_PER_SECOND: 1.0,
    UnitOfSpeed.KILOMETERS_PER_HOUR: 1.0 / 3.6,
    UnitOfSpeed.MILES_PER_HOUR: 1.0 / 2.236936,
    UnitOfSpeed.FEET_PER_SECOND: 0.3048,
    UnitOfSpeed.KNOTS: 1.0 / 1.943844,
}


def _plain_types(value: Any) -> Any:
    """Recursively convert numpy scalars/arrays into plain Python types.

    Entity attributes have to survive Home Assistant's JSON serialization, and
    orjson rejects numpy types such as ``float32``, ``int64`` and ``ndarray``.
    """
    if isinstance(value, dict):
        return {k: _plain_types(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain_types(v) for v in value]
    if isinstance(value, np.ndarray):
        return [_plain_types(v) for v in value.tolist()]
    if isinstance(value, np.generic):
        return value.item()
    return value


def _stored_isoformat(raw: Any, kept: datetime | None) -> datetime | None:
    """A stored ISO instant: ``kept`` where none is stored, None where it does not parse."""
    if not isinstance(raw, str):
        return kept
    try:
        return datetime.fromisoformat(raw)
    except ValueError:
        return None


def _stored_learner(stored: Mapping[str, Any], key: str | None, samples: str, apply: Callable[[float], None]) -> int | None:
    """Apply a scalar learner's stored ``key`` (the thermal store's four); its
    ``samples`` count, or None where the key is absent (or ``None``) or does not parse."""
    if key is None or (value := stored.get(key)) is None:
        return None
    try:
        apply(float(value))
        count = _storable_sample_count(stored.get(samples, 0))
    except (TypeError, ValueError, OverflowError) as err:
        _LOGGER.debug("Could not load %s: %s", key, err)
        return None
    _LOGGER.info("Loaded learned %s %.3f (%d samples)", key, float(value), count)
    return count


def _storable_sample_count(raw: Any) -> int:
    """A stored sample count a fold could have written (D1-s2-03).

    Raises ValueError for one it could not: a count past int64 parses with
    ``int()`` and then wedges the published state's ``np.isfinite`` on every
    cycle, across restarts. No fold reaches 2**31 in a lifetime, so past it
    the entry is corrupt, not evidence.
    """
    count = float(raw)  # raises for non-numeric, as int() did
    if not np.isfinite(count) or not 0 <= count <= 2**31:
        raise ValueError(f"sample count {raw!r} is not one a fold wrote")
    return int(raw)


def _at_least(raw: Any, lo: float, default: float) -> float:
    """A stored reading as a finite float no lower than ``lo``, else ``default``.

    The aperture fit's sums of squares and sample weight are never negative
    as its fold writes them (F9.3); its means and covariance are signed.
    """
    value = finite_float(raw)
    return value if value is not None and value >= lo else default


def _learned_pair(entry: Any, least: int = 1) -> list[Any]:
    """A stored ``[value, samples]`` fold, as the fold writes it (F9.3).

    The value is positive (a COP, a capacity in kW) and the count at least
    ``least``: one, or 0 where the fold seeds a measured floor (D15-s1-05);
    else ValueError: the entry is dropped, not installed.
    """
    value, count = float(entry[0]), _storable_sample_count(entry[1])
    if not (np.isfinite(value) and value > 0 and count >= least):
        raise ValueError(f"stored fold {entry!r} is not one a fold wrote")
    return [value, count]


def _refuses_non_finite(method: Callable[..., None]) -> Callable[..., None]:
    """Wrap a learned-scalar seam so a non-finite value never reaches the model.

    The thermal-learning loader and the snapshot rollback both parse each stored
    scalar with ``float()`` under a ``(TypeError, ValueError, OverflowError)``
    guard, and ``float('nan')`` raises nothing -- so a corrupted store reaches
    ``np.clip``, which propagates NaN onto the live model: a NaN ``cop_scale``
    then publishes a cost ~36 % too high and a NaN ``house_heat_loss_scale``
    fails every solve and is written back non-finite. ``np.clip`` *clamps* +-inf
    rather than refusing it, so "not NaN" is the wrong test: every non-finite
    value is dropped at the seam, leaving the scalar it would replace in place.
    """
    @functools.wraps(method)
    def guarded(self: Any, value: Any) -> None:
        try:
            finite = math.isfinite(float(value))
        except (TypeError, ValueError, OverflowError):
            finite = False
        if finite:
            method(self, value)
    return guarded


def _parse_ecl110_state(
    payload: Any, displace_window: tuple[float, float] | None = None
) -> tuple[float | None, float | None]:
    """(displace, effective_displace) from an ECL110 MQTT state payload.

    Four shapes arrive: the legacy dict, a nested ``command`` dict, a bare JSON
    number, and bytes of either. Raises TypeError/ValueError/OverflowError, or
    RecursionError on deep nesting, for a malformed payload, and ValueError on
    NaN or +-inf: ``json.loads`` accepts ``NaN``/``Infinity`` and overflows
    ``1e999``, and neither is a measurement. ``displace_window``, the (lo, hi)
    the integration itself commands, is a plausibility bound (round-9
    D1-s2-02): a finite value outside it is not a measurement this
    integration could produce, and comes back ``None`` -- refused, not
    raised, like an implausible input reading.
    """
    if isinstance(payload, bytes):
        payload = payload.decode("utf-8", errors="ignore")
    data = json.loads(payload) if isinstance(payload, str) else payload
    displace_raw = effective_raw = None
    if isinstance(data, dict):
        displace_raw = data.get("displace")
        if displace_raw is None and isinstance(data.get("command"), dict):
            displace_raw = data["command"].get("displace")
        effective_raw = data.get("effective_displace")
    elif type(data) in (int, float):  # a JSON bool is a flag (D1-s3-02)
        displace_raw = data
    parsed = [None if isinstance(raw, (bool, type(None))) else float(raw)
              for raw in (displace_raw, effective_raw)]
    if not all(v is None or math.isfinite(v) for v in parsed):
        raise ValueError(f"non-finite value in {parsed!r}")
    if displace_window is not None:
        parsed = [_within_window(v, displace_window) for v in parsed]
    return parsed[0], parsed[1]


def _within_window(value: float | None, window: tuple[float, float]) -> float | None:
    """``value`` inside ``window``, else ``None``: refused, not raised."""
    lo, hi = window
    return value if value is None or lo <= value <= hi else None


#: One forecast step, as the clock ``drift.utc_step_starts`` walks; its
#: width is the plan's (``plan_step.PLAN_STEP_MINUTES``).
FORECAST_STEP = timedelta(minutes=PLAN_STEP_MINUTES)


def _humidity_with_data(series: np.ndarray) -> np.ndarray | None:
    """#21: a solve's humidity series only when it carries data, which keeps
    the solve's inner loop free of dead lookups."""
    return series if series.size and bool(np.any(np.isfinite(series))) else None


def _comparable_ts(raw: Any, reference: datetime) -> datetime | None:
    """Parse an entry timestamp so it can be ordered against the step grid.

    A naive timestamp against an aware grid is taken as UTC, matching
    ``_get_current_price``; an aware one against a naive grid is read as the
    configured zone's wall clock (UTC unless the zone is set).

    Module level, not a coordinator method: it reads nothing off ``self``
    and never did, and the class it sat in is the one the decomposition
    programme is trying to empty.
    """
    return comparable_ts(raw, reference, local_fn=dt_util.as_local)


#: R10 N-log-flood (#2226): the transition latch lives in ``log_latch.py``, a
#: leaf module, so the pump arbiter and the input reader can route a persisting
#: condition through it without importing this module (which imports them all).
from .entry_tasks import EntryTasks
from .log_latch import async_call_held, forget_entry, log_held  # noqa: E402


#: Each (fence message, cause) pair already surfaced once at WARNING.
#: Module-level state on ``_WORKER_FALLBACK_CAUSES``'s precedent: the fence
#: belongs to the process, not to one coordinator instance, and the set is
#: bounded by the distinct causes an install actually sees (D1-s2-04).
_FENCED_CAUSES: dict[tuple[str, str], None] = {}
#: The newest causes kept; one dropped warns again if it returns.
_FENCED_CAUSES_MAX = 64


def _track_states(
    hass: HomeAssistant, entity_ids: list[str], action: Callable[[Any], None]
) -> Callable[[], None]:
    """``async_track_state_change_event`` for a plain callable, run on the loop.

    The tracker ``InputReturnWatch`` is handed, so ``inputs`` imports no
    Home Assistant; ``@callback`` keeps the action off the executor.
    """
    return async_track_state_change_event(hass, entity_ids, callback(lambda event: action(event)))


async def _best_effort_cycle_step(step: Callable[[], Any], message: str) -> Any:
    """Run one best-effort cycle step, logging -- never raising -- its fault;
    the step's result, ``None`` where it raised.

    #1644 (D1-s2-51/D1-s2-91): a learner, arbiter or accuracy step on the
    cycle path owns its own failure; one raising used to fail the whole
    cycle and skip every step after it. One fence, one call site.

    D1-s2-04: fenced at DEBUG *forever* is invisible at the log's default
    level, and five cycle-path guards swallowed persistent actuation
    failures that way for good. The FIRST occurrence of each (step, cause)
    reaches WARNING -- keyed per distinct cause exactly as the
    worker-fallback note keys its repair notice, so the timestamp still
    says when the failures started -- and repeats stay at DEBUG, where
    their volume belongs.
    """
    try:
        out = step()
        return await out if inspect.isawaitable(out) else out
    except Exception as err:  # noqa: BLE001
        cause = f"{type(err).__name__}: {err}"
        if (message, cause) not in _FENCED_CAUSES:
            _FENCED_CAUSES[(message, cause)] = None
            if len(_FENCED_CAUSES) > _FENCED_CAUSES_MAX:
                del _FENCED_CAUSES[next(iter(_FENCED_CAUSES))]
            _LOGGER.warning(
                message + " (first occurrence; repeats log at DEBUG)", err
            )
        else:
            _LOGGER.debug(message, err)


def _note_solve_failure(coord: "HeatPumpOptimizerCoordinator", err: Exception) -> None:
    """Count a failed solve and raise the repair issue at its threshold.

    Module level like the fences beside it: it reads the coordinator but
    owns none of its state, and the failure branch it serves must stay one
    screen (#1644, D1-s4-02 moved its third caller into it).
    """
    log_held(coord, "solve_failure", True, "Optimization failed: %s", err, exc_info=err)
    coord._solve_failures += 1
    if coord._solve_failures == SOLVE_FAILURE_ISSUE_COUNT:
        # Exactly-at, not at-or-above: the issue is idempotent to
        # re-create, but re-raising it every cycle would refresh its
        # timestamp and bury when the failures started. Persistent: the
        # stale plan survives a restart (it is simply re-solved — or not),
        # so the notice must too.
        _create_issue(
            coord.hass,
            DOMAIN,
            "solve_failures",
            is_fixable=False,
            is_persistent=True,
            severity=ir.IssueSeverity.WARNING,
            translation_key="solve_failures",
            translation_placeholders={
                "count": str(coord._solve_failures),
                "last_success": (
                    coord._last_optimization.isoformat(
                        sep=" ", timespec="minutes"
                    )
                    if coord._last_optimization
                    else "—"
                ),
            },
        )


async def _valve_write_problem(hass: Any, entity_id: str, target: float) -> str | None:
    """Write the valve target; ``None`` when written, else why it was not.

    A failure is swallowed into the reason, so a balky valve never breaks
    planning: an entity of a domain smart_write cannot command, or the write
    raising. The target caps what the valve delivers, so it rounds down onto
    the entity's step.
    """
    try:
        if await write_setpoint_c(hass, entity_id, target, rounding="down"):
            return None
    except Exception as err:  # noqa: BLE001 - never break planning
        return f"could not be commanded: {err}"
    return (f"is a {entity_id.split('.', 1)[0]}; smart_write can command "
            "number, input_number and climate entities")


def covering_forecast_row(
    forecast: list[dict[str, Any]], now: datetime
) -> dict[str, Any] | None:
    """The forecast row covering ``now``, or ``None`` past the last row's hour.

    Matched by the rows' own timestamps: row 0 is the current hour only while
    the forecast is fresh, and a held one reads hours out of phase (#2229,
    D14-s2-02). Before the first row, the first is the best information.
    """
    if not forecast:
        return None
    timed = sorted(
        (
            (ts, entry)
            for entry in forecast
            if (ts := _comparable_ts(entry.get("datetime"), now)) is not None
        ),
        key=lambda item: item[0],
    )
    if not timed:
        # No timestamps anywhere: the same positional assumption
        # `_weather_series` falls back to, which starts the series at now.
        return forecast[0]
    starts = [ts for ts, _ in timed]
    index = 0 if now < starts[0] else covering_index(starts, now, timedelta(hours=1))
    return None if index is None else timed[index][1]


def forecast_outdoor_now(forecast: list[dict[str, Any]], now: datetime) -> float | None:
    """The outdoor temperature the solve horizon starts on, °C.

    The plan is solved on the forecast, not on the outdoor thermometer, and
    without a thermometer `ThermalState.outdoor_temperature` is never
    overwritten at all -- `_update_current_state` writes it only under
    ``if outdoor.ok``. So the published "outdoor" 5.0 °C was a dataclass
    default standing beside a plan made at −5 °C, and the modelled COP that
    reads it followed (#282). This is the number the plan is actually
    acting on. The row is :func:`covering_forecast_row`'s; ``None`` where it
    has none -- with no forecast the constructor default really is what the
    horizon gets, and `_weather_series` falls back to the same state.
    """
    entry = covering_forecast_row(forecast, now)
    if entry is None:
        return None
    temperature = entry.get("temperature")
    return None if temperature is None else finite_float(temperature, 5.0)


def forecast_reply_problem(
    rows: list[dict[str, Any]], now: datetime, entity_id: str
) -> str | None:
    """Why a fetched forecast may not replace the held one, or ``None`` when it may.

    The held forecast stays the best data either way, but stale from here on:
    an empty reply used to keep it forever with no signal (D8-02), and a reply
    whose rows have all ended is a provider's last answer, not a recovery (D1-s2-03).
    """
    if not rows:
        return f"Empty forecast returned for {entity_id}"
    if covering_forecast_row(rows, now) is None:
        return f"Forecast for {entity_id} ends before now"
    return None


def current_weather(forecast: list[dict[str, Any]], now: datetime) -> tuple[float, float]:
    """Wind (m/s) and precipitation (mm/h) of the row covering ``now``; calm and dry past the last row."""
    row = covering_forecast_row(forecast, now)
    if row is None:
        return 0.0, 0.0
    return (
        max(0.0, finite_float(row.get("wind_speed"), 0.0)),
        max(0.0, finite_float(row.get("precipitation"), 0.0)),
    )


# A failed solve keeps the last good plan published — deliberately, a solver
# hiccup must not blank the entities — but a plan that keeps failing to
# refresh eventually describes yesterday's prices and weather, not today's.
# Stale = older than three missed solve cycles, floored at 90 minutes so even
# the shortest update interval the options allow does not declare a plan stale
# over one transient failure. A stale plan stops being actuated (the pump falls back
# to its own curve, exactly as when no plan exists) and, after three
# consecutive failures, raises a repair issue.
PLAN_STALE_INTERVALS = 3
PLAN_STALE_FLOOR_MINUTES = 90.0


def plan_stale_limit_minutes(config: Any) -> float | None:
    """The plan age, in minutes, past which a plan solved every cycle is stale.

    ``None`` when ``config`` carries no readable ``optimization_interval``:
    a caller that only displays the verdict then keeps the one it was given
    rather than inventing a limit.
    """
    interval = getattr(config, "optimization_interval", None)
    if isinstance(interval, bool) or not isinstance(interval, (int, float)):
        return None
    return max(PLAN_STALE_INTERVALS * interval, PLAN_STALE_FLOOR_MINUTES)


SOLVE_FAILURE_ISSUE_COUNT = 3
# Consecutive in-process fallbacks before the GIL solve is skipped and the
# last plan is kept (#783). The first N still degrade: a slow plan beats none
# (#511). The streak is counted on hass.data and keyed BY CONFIG ENTRY (#1755),
# not one per hass: a success in entry B must not reset entry A's cap. Still on
# hass.data, not a process global, so a later test's new hass is not charged
# for an earlier one.
WORKER_FALLBACK_CAP = 3
# How long ``_run_in_process`` waits for the worker's reply before it reaps
# the worker as hung. Far above any real solve: on a Raspberry Pi 4 the
# spread measured on one install over three days was a median of 18 s and a maximum
# of 426 s, while the hang this bounds ran for about 55 minutes with one core
# busy. A module global read at call time, so a test can shorten it.
PROCESS_REPLY_TIMEOUT_S = 1800.0
# How long the stop path waits for ``_PROCESS_LOCK`` after killing the worker,
# and how long a timed-out reply's reap waits for the killed child. The swap
# is only bookkeeping, and neither a read the kill did not break nor a child
# slow to die may hold a solve or Home Assistant's shutdown hostage.
_SHUTDOWN_LOCK_TIMEOUT_S = 5.0
# How long the reply frame may take to arrive once its first byte has. The
# worker serialises its whole reply before writing it, so the frame then flows
# at pipe speed (a 50 MB reply round-trips in about half a second); this only
# bounds a writer stopped mid-frame (SIGSTOP, a stalled host). Module global,
# read at call time, so a test can shorten it.
_REPLY_FRAME_TIMEOUT_S = 60.0
# The most the reply frame may carry, counted on what the unpickler asks for.
# The bytes come from the worker, so a frame's declared lengths are bounded
# before they are allocated. Module global, read at call time, so a test can
# shorten it.
_REPLY_FRAME_MAX_BYTES = 256 * 1024 * 1024


async def _publish_uncycled(coord: Any, data: Payload | None = None) -> None:
    """Publish ``data``, else the cycle's payload and the published first-solve marker (no plan lands here), outside a cycle: ``async_set_updated_data`` re-arms the interval."""
    coord.data = data if data is not None else solve_gate.keep_first_solve_marker(coord.data or {}, await _with_sensor_advisor(coord, coord._build_data_dict()))
    coord.async_update_listeners()


def _republish_handover_ages(coord: Any, handover: Payload) -> Payload:
    """Overwrite frozen plan_age_minutes / plan_stale / next_optimization on a reload handover."""
    last = handover.get("last_optimization")
    if isinstance(last, datetime):
        coord._last_optimization = last
    age = coord._plan_age_minutes()
    handover["plan_age_minutes"] = round(age, 1) if age is not None else None
    handover["plan_stale"] = coord._plan_is_stale()
    handover["next_optimization"] = dt_util.now()  # the background solve setup requested
    return handover


def _utc_age_seconds(newer: datetime, older: datetime) -> float:
    """Seconds between two stamps as instants (#1299).

    Both stamps usually carry Home Assistant's single process-wide ZoneInfo,
    and CPython resolves subtraction of two aware datetimes that SHARE one
    tzinfo object as naive wall-clock subtraction -- so an age spanning a DST
    transition is off by the offset delta (a true 2 h fold-night outage read
    60 min). Normalising both to UTC first keeps every age seam true across
    a fold or gap; naive stamps (the identity-timezone test stub) keep their
    wall difference, which is what their direct subtraction gave.
    """
    return (dt_util.as_utc(newer) - dt_util.as_utc(older)).total_seconds()


def _outage_reading(
    last_tick_iso: str | None, now: datetime, ahead: bool
) -> str | None:
    """What reads as an outage at this restart, or None (#22).

    A gap past ``OUTAGE_GAP_MINUTES`` does. So does a heartbeat ahead of the
    clock (one that ran ahead, or was set back): its gap is unknowable, and
    the store has bounded it to ``now``, so ``ahead`` carries what the bound
    hid, while a raw stamp ahead of ``now`` reads the same way (tvofi, card
    C13: #775's rule).
    """
    try:  # None and "" fail the parse like any other garbage
        last = datetime.fromisoformat(str(last_tick_iso))
    except (TypeError, ValueError):
        return None
    if last.tzinfo is None and now.tzinfo is not None:
        last = last.replace(tzinfo=now.tzinfo)
    gap_minutes = _utc_age_seconds(now, last) / 60.0
    if ahead or gap_minutes < 0.0:
        return "A heartbeat ahead of the clock"
    if gap_minutes <= OUTAGE_GAP_MINUTES:
        return None
    return f"Update gap of {gap_minutes:.0f} minutes"


def _dhw_current_hour() -> float:
    """The local hour now, fractional, as the hot-water windows read it."""
    now = dt_util.now()
    return now.hour + now.minute / 60.0


def _cop_fold_blocked(coord: Any) -> bool:
    """#1067: whether this interval's meter reading describes the compressor.

    The immersion latch (#11) already said "a resistive kW in the ratio is a
    different appliance on the same meter". Two things it cannot see join it
    here. The pump's OWN backup heater and tank booster are that same
    appliance, and on a pump publishing no power meter at all -- the Rotenso
    Windmi's Tuya surface carries a unit-less demand level, which
    ``inputs.normalize_power_kw`` correctly refuses -- the draw-based latch
    can never fire, so the flags are the only evidence there is. Night mode
    is the second: a frequency-capped compressor shows an efficiency and a
    capacity that are the cap's, not the machine's.

    A module-level predicate rather than three clauses inside the learner:
    everything hanging off ``_learn_measured_cop``'s tail -- the COP health
    watch and the capacity envelope -- inherits whatever this returns, so it
    is one question asked once, and the learner's own complexity is unmoved.
    """
    # ``bool(...)``, matching ``_freq_fold_blocked``'s own tail: ``coord`` is
    # ``Any``, so both operands are ``Any`` and the bare expression is an
    # ``Any`` returned from a ``-> bool`` function -- which is what the typing
    # ruler reports as ``no-any-return``, at a recorded error count of zero.
    return bool(
        coord._immersion_active
        or coord._pump_signals.electric_heat.compressor_draw_distorted
    )


def _fold_flow_lift(coord: Any, now: datetime, split: tuple[float, float]) -> None:
    """#1067: fold this interval's supply-vs-curve residual into the bias.

    Six gates, and each is somebody else's question already answered:

    * a FRESH supply reading — ``last_supply_c`` is cleared every cycle the
      slot is unconfigured, unreadable or past its horizon, so this is also
      what makes an install that never maps the slot completely inert;
    * the efficiency learner's own duty floor, because below a third of
      nameplate the pump is barely running and the supply pipe is holding
      water the compressor stopped making;
    * learners not frozen, on the outdoor reading the curve is computed from;
    * the draw not distorted — ``_cop_fold_blocked``, not a restatement of
      it: a resistive element or a capped compressor is running the plant at
      a supply temperature the compressor did not choose;
    * a space-dominant interval by its attribution (the mode dwell where
      observed, else the commanded split), at the efficiency reference's
      ``_COP_CURVE_SHARE``: the curve is a SPACE heating curve, and a hot-water
      interval runs the supply at the tank's charge temperature;
    * no throttling valve on a single-zone house: its supply is the valve's tank charge.

    The charging offsets (R11-OWNER-TWO-TANK-COUPLING-COP) take this interval's
    sample past the first, second and fourth gates and the attribution: a hot-water
    interval and a valve's tank charge are the samples they learn from.

    ``now`` is the cycle's timestamp (``_record_accuracy``'s per-cycle block gives it to
    every observer): only the wood-tank rate of the coupling share is time-weighted.

    ``split``: the closed interval's plan split, which the supply describes, not the plan in force (#3760).
    """
    ctx = getattr(coord, "_ctx", coord)
    coord._flow_bias.advance_coupling(now, ctx._current_state.wood_tank_temperature)
    supply = coord._flow_bias.last_supply_c
    if supply is None:
        return
    params, st, cfg = ctx._thermal_params, ctx._current_state, ctx._config
    if split[0] + split[1] < draw_range.power_floor_kw(coord._accuracy.draw, params) or _cop_fold_blocked(coord):
        return
    meter = heat_energy.meter_of(coord)
    a = meter.attribution(split)
    if a.space + a.dhw <= 1e-6:
        return
    share = heat_energy.dhw_share(a)
    coord._flow_bias.fold_charge(
        share, coord._COP_CURVE_SHARE,
        st.buffer_tank_temperature if cfg.buffer_tank_temp_entity else None,
        st.dhw_temperature if cfg.dhw_temp_entity else None, params.pump_max_outlet_c)
    measured = meter.interval_space_heat_kw(coord._flow_bias.heat_output_kw, split)
    heat = pump_heat_now_kw(coord._thermal_model, measured, st.outdoor_temperature, coord._measured_power)
    coord._flow_bias.fold_coupling(share, coord._COP_CURVE_SHARE, (params, coord._thermal_model), st,
                                   coord._measured_power, heat, coord._external_heat.state)
    if mixing_valve.is_throttling(params.mixing_valve_mode) and not params.two_zone_enabled:
        return
    # An unplanned charge runs the supply at the tank's charge temperature (#3760).
    if coord._learning_frozen(CONF_OUTDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.SPACE_HEAT,
                              evidence=_space_evidence(coord, split, room_heat=learning_freeze.ROOM_HEAT_EXCLUDED)) is not None:
        return
    if heat_energy.dhw_share(a) > coord._COP_CURVE_SHARE:
        return
    curve = curve_supply_temp(coord._thermal_model, st.outdoor_temperature, coord.target_temperature)
    if curve is None:
        return
    coord._flow_bias.observe(supply, curve)
    _LOGGER.debug(
        "Flow-curve bias: supply %.1f °C against a curve of %.1f °C; "
        "bias now %.2f K (%d samples)",
        supply,
        curve,
        coord._flow_bias.bias_k,
        coord._flow_bias.samples,
    )


def _interval_measured_heat_kw(coord: Any) -> float | None:
    """#2016, #2507: the measured heat kW for the interval a learner replays.

    ``None`` leaves the model inferring Q_hp from the draw and its own COP.
    Whether anything was measured is ``flow_meter.read_heat_output_kw``'s,
    with every source ranking and refusal; whether the interval was the
    house's is ``heat_energy.space_heat_kw``'s on its attribution, since the
    meter reads one sum and a hot-water charge is heat the rooms did not get.
    The one place the substitution is decided, so the two interval learners
    and the slab estimate cannot diverge about what the interval delivered.
    """
    return heat_energy.meter_of(coord).interval_space_heat_kw(coord._flow_bias.heat_output_kw, coord._commanded_split())


def _replay_step(
    model: ThermalModel,
    state: ThermalState,
    power: float,
    outdoor: float,
    weather: tuple[float, float],
    dt_h: float,
    hour_of_day: float,
    measured_heat_kw: float | None,
    house_heat_kw: float | None = None,
    source: Any = None,
    room_heat_kw: tuple[float, float] | None = None,
) -> ThermalState:
    """The interval replay's model step: the worker's job, shipped by name (P10).

    ``house_heat_kw`` is the house circuit's metered heat, the emitter node's
    delivery on a valved step (``ThermalModel.simulate_step``); ``source`` the
    hybrid source's ``SourceStep``, ``room_heat_kw`` room-source ``(upper, lower)`` kW."""
    wind_speed, precipitation = weather
    return model.simulate_step(
        state,
        power,
        outdoor,
        wind_speed=wind_speed,
        precipitation=precipitation,
        solar_radiation=state.solar_radiation,
        dt_hours=dt_h,
        # #53: the replay must predict with the learned per-hour profile,
        # or its residuals never re-centre and the gains learner becomes
        # an open-loop integrator converging to α/ridge times the true
        # correction. None-profile (flag off, nothing learned) makes this
        # byte-inert.
        hour_of_day=hour_of_day,
        measured_heat_kw=measured_heat_kw,
        house_heat_kw=house_heat_kw,
        source=source,
        room_heat_kw=room_heat_kw,
    )


async def _observe_hybrid_interval(coord: Any, interval: FabricInterval | None, opening: Any = None,
                                   opening_at: datetime | None = None) -> None:
    """The executed interval replayed with the source it ran under, for the hybrid freeze rows
    (design 558aa60aa6 section 4a); no replay leaves it unknown, which fails closed.

    The settlement's interval (``Observed.settled``) is the span since ``opening_at`` whatever the
    fabric gates closed (a hot-water, short or unmetered one too), under the source its settlement
    opened with, so the month's fuel is replayed, not left unpriced (#4001)."""
    ctx = _ctx_of(coord)
    step = hybrid_source.source_step(ctx._config, hybrid_source.flags_of(coord), hybrid_source.observed(coord).reading,
                                     cooling=bool(coord._pump_signals.mode.cooling))
    replayed = await _hybrid_replayed(coord, interval, step, _interval_measured_heat_kw(coord))
    settled_step = hybrid_source.settlement_step(ctx._config, coord._pending_prediction)
    settled = replayed if interval is not None and settled_step == step else await _hybrid_replayed(
        coord, (interval or _settlement_span(coord._pending_prediction, opening, opening_at)) if settled_step else None, settled_step, None)
    hybrid_source.observe(coord, interval=replayed, settled=settled)


async def _hybrid_replayed(coord: Any, interval: FabricInterval | None, step: Any,
                           heat_kw: float | None) -> tuple[float, float] | None:
    """``interval`` replayed with ``step``'s source and the room sources' heat: (source kWh, store charge kWh); ``None`` without either or on a failure."""
    if step is None or interval is None:
        return None
    room_kw = room_source.interval_kw(room_source.states_for(coord), (ctx := _ctx_of(coord))._config, ctx._thermal_params)
    return cast(tuple[float, float] | None, await async_call_held(
        coord, "replay_failed:hybrid_source", "Hybrid source learning simulation failed: %s",
        lambda: _await_off_loop(
            coord.hass, _hybrid_replay, coord._thermal_model, interval.state, interval.power,
            interval.state.outdoor_temperature, coord._current_weather(), interval.dt_h,
            interval.start.hour + interval.start.minute / 60.0, heat_kw, coord._flow_bias.house_heat_kw, step,
            *((room_kw,) if room_kw is not None else ()),
        ),
    ))


def _settlement_span(pending: dict[str, Any] | None, opening: Any, opening_at: datetime | None) -> FabricInterval | None:
    """The settled interval the fabric gates did not close, from ``opening`` to now at ``pending``'s commanded
    space power (the settlement's own fallback); ``None`` without an opening or where the settlement pairs none."""
    now = dt_util.now()
    if not pending or "when" not in pending or opening is None or opening_at is None or not pairs_interval(_utc_age_seconds(now, pending["when"]) / 3600.0) or (dt_h := utc_elapsed_seconds(now, opening_at) / 3600.0) <= 0.0:
        return None
    return FabricInterval(opening, opening_at, now, dt_h, _planned_split(pending)[0])


def _hybrid_replay(model: ThermalModel, *args: Any) -> tuple[float, float]:
    """:func:`_replay_step` with the source, through ``hybrid_source.replay_kwh``: the worker's job."""
    return hybrid_source.replay_kwh(_replay_step, model, *args)


class FabricInterval(NamedTuple):
    """One elapsed interval, as both fabric learners replay it (#2249).

    Closed once per cycle by ``_close_fabric_interval``, the one place the
    baseline advances: the house scale and the lower floor's ratio read the
    same opening state, start, end, length and power, so neither sees the
    other's baseline move and their call order cannot silence one.
    """

    state: ThermalState
    start: datetime
    end: datetime
    dt_h: float
    power: float


async def _replay_interval(
    coord: Any,
    previous_state: Any,
    previous_power: float,
    previous_time: datetime,
    dt_h: float,
    label: str,
    heat_kw: float | None,
) -> Any:
    """Replay the elapsed interval through the model off the loop, or None on failure (#4500)."""
    room_kw = room_source.interval_kw(room_source.states_for(coord), (ctx := _ctx_of(coord))._config, ctx._thermal_params)
    return await async_call_held(
        coord, f"replay_failed:{label}", f"{label} learning simulation failed: %s",
        lambda: _await_off_loop(
            coord.hass, _replay_step, coord._thermal_model, previous_state,
            previous_power, previous_state.outdoor_temperature, coord._current_weather(), dt_h,
            previous_time.hour + previous_time.minute / 60.0,
            heat_kw, coord._flow_bias.house_heat_kw, *((None, room_kw) if room_kw is not None else ()),
        ),
    )


async def _closed_carrying_lower_zone(coord: Any) -> FabricInterval | None:
    """``_close_fabric_interval``; on two zones with no lower-floor sensor, the new baseline's lower zone the model's.

    The room stand-in opened every replay cold of that zone, learnt as house loss: the replay carries it (``carried_lower_zone``)
    for its readers, the house learner and a counter span opened here, neither folding without a room (``learner_room_unread``).
    Until a replay has carried it this setup (``LOWER_ZONE_CARRIED``), the interval opens at ``lower_zone_at_rest``.
    """
    ctx, opening = _ctx_of(coord), coord._last_house_sample
    interval: FabricInterval | None = coord._close_fabric_interval()
    if opening is not None and ctx._thermal_params.two_zone_enabled and not ctx._config.lower_floor_temp_entity and learner_room_unread(ctx._config) is None:
        interval = opening_lower_interval(interval, coord._thermal_model, coord._current_weather())
        end = interval and await _replay_interval(coord, interval.state, interval.power, interval.start, interval.dt_h,
                                                  "Lower zone carry", _interval_measured_heat_kw(coord))
        coord._last_house_sample = carried_lower_zone(coord._last_house_sample, opening, end, coord._thermal_model)
    return interval


async def _propagated_slab(coord: Any, prior: Any, prior_at: datetime | None, interval: FabricInterval | None = None) -> float | None:
    """The unsensed slab, advanced from ``prior`` (at ``interval``'s opening lower zone) by the heat delivered.

    The plan's trajectory advances it by the heat COMMANDED; a pump drawing
    less left the difference in the slab, for the house learner to book as
    loss (#2499). No usable reading, or past the learners' sample window:
    the plan's prediction.
    """
    now = dt_util.now()
    dt_h = 0.0 if prior_at is None else utc_elapsed_seconds(now, prior_at) / 3600.0
    signals = coord._pump_signals
    split = heat_energy.meter_of(coord).slab_space_split(
        coord._commanded_split(), signals.space_heat, signals.mode_observed
    )
    kw = draw_range.space_draw_kw(
        coord._accuracy.draw,
        coord._measured_power,
        (split.space, split.dhw),
        shared=coord._immersion_active or signals.electric_heat.resistive_heat,
        space_served=split.served,
    )
    if kw is not None and prior_at is not None and 0.0 < dt_h <= HOUSE_LOSS_MAX_SAMPLE_HOURS and (state := await _replay_interval(
        coord, slab_prior(prior, interval), kw, prior_at, dt_h, "Slab estimate",
        _interval_measured_heat_kw(coord),
    )) is not None:
        return float(state.slab_temperature)
    return _open_loop_plan_value(coord._optimization_result, "slab_temp_trajectory", now)


def _observe_heat_energy(coord: Any, reader: Any, at: datetime) -> None:
    """This cycle's mode and counter reads into the heat-energy meter (#2261).

    How the meter reads them is :meth:`heat_energy.HeatEnergyMeter.observe_cycle`'s.
    """
    ctx = _ctx_of(coord)
    heat, tank = reader.read(CONF_HEAT_ENERGY_ENTITY), reader.read(CONF_DHW_TEMP_ENTITY)
    heat_energy.meter_of(coord).observe_cycle(
        at, coord._pump_signals, heat, coord._measured_energy, ctx._config.optimization_interval,
        HOUSE_LOSS_SAMPLE_BOUNDS_H, ctx._thermal_params, tank.value if tank.ok else None,
        probe_install(ctx._config).heat_sees_dhw and not (coord._immersion_active or coord._pump_signals.electric_heat.resistive_heat),
    )


def _ceiling_frozen(coord: Any) -> bool:
    """A draw-range ceiling sample's ask (D2-s3-09): refused at the running floor in force."""
    at_floor = draw_range.at_running_floor(coord._accuracy.draw, coord._measured_power)
    return coord._learning_frozen(CONF_POWER_ENTITY, sample=learning_freeze.Sample.CEILING,
                                  evidence=learning_freeze.Evidence(at_running_floor=at_floor)) is not None


def _space_evidence(
    coord: Any, split: tuple[float, float], *, room_heat: str = learning_freeze.ROOM_HEAT_UNSEEN,
) -> learning_freeze.Evidence:
    """A space-heat ask's evidence for the interval ``split`` planned (#3760, D12-s3-03)."""
    return learning_freeze.Evidence(
        unplanned_charge=heat_energy.meter_of(coord).unplanned_charge(split), room_heat=room_heat,
    )


def _replay_gate(
    coord: Any, interval: FabricInterval | None, span_heat_kw: float | None, raw: str | None
) -> tuple[float | None, bool, str | None, bool]:
    """A fabric learner's ``(heat kW, span clean, freeze, folds)`` for one run (#2261).

    ``raw`` is the learner's ``_learning_frozen`` answer; the rule, and the
    inputs it reads, are :func:`heat_energy.replay_gate`'s.
    """
    cfg, heat_kw = _ctx_of(coord)._config, _interval_measured_heat_kw(coord)
    return heat_energy.replay_gate(
        span_heat_kw, interval, replay_freeze(raw, cfg, 0.0), replay_freeze(raw, cfg, heat_kw), heat_kw,
        heat_energy.meter_of(coord), coord._commanded_split(), probe_install(cfg).heat_sees_dhw,
        coord._immersion_active or coord._pump_signals.electric_heat.resistive_heat)


async def _async_earn_heat_basis(coord: Any, heat_kw: float | None) -> None:
    """The first replay of a heat meter's reading earns the ``measured_heat`` basis.

    The earlier basis's evidence is void against it (``HEAT_LOSS_BASES``), so
    the void path runs first, before the replay, and the earned basis is saved.
    """
    meter = heat_energy.meter_of(coord)
    if heat_kw is not None and meter.earns_basis(probe_install(_ctx_of(coord)._config).measured_heat):
        prior = coord._heat_loss_anchors()
        meter.earn_basis()
        coord._reanchor_house_heat_loss_scale(prior)
        await coord._async_save_thermal_learning()


async def _replay_fabric(coord: Any, interval: FabricInterval, heat_kw: float | None, label: str) -> Any:
    """A fabric learner's replay of ``interval`` (:func:`_replay_interval`).

    The first replay of a heat meter's reading earns the ``measured_heat``
    basis before it runs (:func:`_async_earn_heat_basis`).
    """
    await _async_earn_heat_basis(coord, heat_kw)
    return await _replay_interval(coord, interval.state, interval.power, interval.start, interval.dt_h, label, heat_kw)


async def _async_learn_heat_span(coord: Any, clean: dict[str, bool]) -> None:
    """A heat counter's span, folded at its close on every learner's ANDed gates (#2261).

    Which learners it reaches, and on what, is :func:`heat_energy.close_span`'s:
    the space share replays from the span's opening state, and the COP folds
    on the two counters' deltas, judged on the span's duty. A COP sensor's
    readings fold as the span's mean (``FlowCurveBias.observe_cop``, #4002).
    """
    ctx = _ctx_of(coord)
    meter = heat_energy.meter_of(coord)
    split = coord._commanded_split()
    modelled_cop = coord._thermal_model.compute_cop(ctx._current_state.outdoor_temperature)
    close = heat_energy.close_span(meter, clean, split, coord._last_house_sample, coord._last_house_sample_time,
                                   modelled_cop, COP_REFUSED_UNALIGNED, FabricInterval)
    # The span's own evidence; its cycles' facts are already ANDed into ``clean``.
    if frozen := learning_freeze.reason(learning_freeze.Facts(), (), learning_freeze.Sample.SPACE_HEAT,
                                        learning_freeze.Evidence(unplanned_charge=close.unplanned_charge)):
        # One span, one note (it spoils every learner it would reach).
        if close.house or close.lower:
            coord._learner_freezes.note_freeze("house" if close.house else "lower", frozen)
        if close.cop:
            coord._measured_cop.refusal = COP_REFUSED_FROZEN
        return
    if close.lower:
        await coord._async_learn_lower_floor_loss(close.interval, close.space_kw)
    if close.house:
        await coord._async_learn_house_heat_loss(close.interval, close.space_kw)
    if close.cop:
        # With no power entity there is no per-cycle draw, so the span judges the floor.
        coord._measured_cop.refusal = close.refusal or (None if coord._measured_power is not None else MeasuredCop.judge_floor(close.asked_kw, close.elec_kw, ctx._thermal_params, coord._accuracy.draw)) or coord._fold_cop_evidence(close.asked_kw, close.elec_kw, close.heat_kw, coord._cop_reference_curve(close.reference), observed_cop=coord._flow_bias.span_cop)


def _watch_lift(coord: Any, dhw_curve: bool) -> tuple[float, bool | str] | None:
    """#1067: ``(divisor, baseline curve key)`` for a health sample, or ``None``.

    ``_learn_measured_cop`` credits the pump's true COP at the supply it ran
    at, lift included, so one outdoor bucket holding 45 degC and 55 degC
    intervals reads the harder lift as a decline (+18 % at 8 degC). Once the
    plan prices the lift (``flow_curve_cop``), the watch judges a space
    sample at the reference flow instead: divided by the model's own Carnot
    factor at the MEASURED supply. Never the priced curve -- the bucket's
    spread is exactly the supply moving away from it.

    Three answers. ``(1.0, dhw_curve)``, the raw sample into the baseline it
    always went to, with the option off, for a hot-water sample (its curve
    prices its own hot water) and when no supply slot is configured.
    ``(factor, "lift")`` for a normalised space sample, which goes to its OWN
    baseline: a raw and a normalised COP differ by the lift itself, so a
    baseline holding both reads a healthy pump as 31-38 % better or worse
    whenever the option or the slot is toggled, or a store from before the
    option loads. ``None`` -- skip -- when a supply slot IS configured but
    this cycle has no fresh reading, so a dead supply sensor leaves the space
    watch with no input at all: a raw sample there would judge nothing the
    normalised baseline could compare against.
    """
    ctx = getattr(coord, "_ctx", coord)
    if dhw_curve or not ctx._thermal_params.flow_curve_cop:
        return 1.0, bool(dhw_curve)
    if not ctx._config.heat_pump_supply_temp_entity:
        return 1.0, False
    supply = coord._flow_bias.last_supply_c
    if supply is None:
        return None
    return float(coord._thermal_model.lift_factor(
        float(ctx._current_state.outdoor_temperature), supply)), cop_law.lift_curve(ctx._thermal_params.cop_map)


def _freq_fold_blocked(coord: Any) -> bool:
    """The COP gate, a defrost, a pump freeze or a pinned unusable power reading.

    The map is a kW-per-Hz curve for the compressor, so it asks
    :func:`_cop_fold_blocked` itself -- immersion and distorted draw, never a
    copy of either -- and :func:`defrost_interval`, the one defrost predicate
    its watchdog asks too (D7-s2-01), plus its own two: any freeze reason
    ``pump_signals`` returns (offline, fault, cooling -- none is the
    compressor's own curve) and a pinned reading. #781 records why a
    bad fold matters here: the map is keyed by decile only, so it is
    inherited when the user later switches to control.
    """
    if _cop_fold_blocked(coord) or defrost_interval(coord._pump_signals.defrosting):
        return True
    if coord._pump_signals.freeze_reason is not None:
        return True
    frozen = coord._learning_frozen(CONF_POWER_ENTITY, evidence=learning_freeze.EXCLUDED_ROOM_EVIDENCE)
    return bool(frozen and ":" in frozen)


def _accuracy_freeze_allows_sample(reason: str | None, unplanned: bool = False) -> bool:
    """#1935: the boost freeze suppresses the prediction, not the sample.

    A boost interval's row is recorded — with its overlay tag and no
    predicted temperature — because a post-drift recommendation excludes
    override rows by that tag; every other freeze reason skips the sample
    outright (D7-03/D7-05). An unplanned DHW charge skips the sample too (#3760).
    """
    return not unplanned and (reason is None or reason == boost.FREEZE_REASON)


def _planned_split(pending: dict[str, Any]) -> tuple[float, float]:
    """An interval's planned (space, dhw) kW, the duty split; an absent channel planned 0.

    The diagnosis record apportions the meter by it; the energy settlement's
    hot-water line recounts it by use on a combi store (``heat_energy.recount_dhw``).
    """
    return (
        float(pending.get("space_power") or 0.0),
        float(pending.get("dhw_power") or 0.0),
    )


def _settle_interval_diag(
    coord: Any, sample: AccuracySample, pending: dict[str, Any],
    elapsed: float, now: datetime,
) -> None:
    """T6 #52: the settled triple the diagnosis button re-runs.

    Realised values measured NOW close the interval whose assumptions were
    captured when it began. The meter reads the whole pump; the model's
    power input is the space channel. Apportion the measured draw by the
    interval's attribution (``heat_energy``: the mode dwell where observed,
    else the plan's own split), the duty split, so the power swap compares
    space against space.
    """
    diag = pending.get("diag")
    if diag is None or sample.actual_temp is None:
        return
    ctx = getattr(coord, "_ctx", coord)
    # The meter's own booking: the hot water's share, all of it on an unplanned charge (#3760).
    share = 1.0 - heat_energy.meter_of(coord).booked_dhw_share(_planned_split(pending))
    coord._last_interval_record = {
        "when": now.isoformat(timespec="seconds"),
        "state": diag["state"],
        "planned": diag["planned"],
        "dt_hours": elapsed,
        "realised": {
            "electrical_power": (
                sample.actual_power_kw * share
                if sample.actual_power_kw is not None
                else None
            ),
            "outdoor_temp": ctx._current_state.outdoor_temperature,
            "solar_radiation": ctx._current_state.solar_radiation,
        },
        "actual": float(sample.actual_temp),
    }


def _restored_stores(coord: Any) -> tuple[Any, ...]:
    """The stores ``_async_save_restored`` writes, each read before a restore applies."""
    return (coord._thermal_learning_store, coord._dhw_learner.profile_store, coord._dhw_learner.draws_store,
            coord._price_model_store, coord._accuracy_store, duty_switch.record_for(coord).store)


async def _async_save_restored(coord: Any) -> None:
    """Persist every learner a snapshot restore rewrote, each by its own store."""
    await coord._async_save_thermal_learning()
    await coord._dhw_learner.async_save_profile()
    await coord._dhw_learner.async_save_draws()
    await coord._async_save_price_model()
    await coord._async_save_accuracy()


def predicted_next_room_temp(coord: Any) -> float | None:
    """R9-UX-7 (#1795): the room temperature the running plan predicts for
    the next interval -- the figure the accuracy tracker files and later
    scores -- or ``None`` while no plan governs the room (the method's gate).
    """
    predict = getattr(coord, "_predicted_next_room_temp", None)
    return predict() if callable(predict) else None


def restart_advice(
    ring: SnapshotRing | None,
    scale: float,
    params: ThermalParameters,
    tracker: AccuracyTracker,
    dt_hours: float,
) -> dict[str, Any]:
    """R9-DIAG-2S (#1936): the restart points the drift alarm can offer.

    Nothing until the #42 alarm is raised. Then the last known-good
    snapshot (``best_restore``: healthy, in band, pre-streak) and a batch
    refit of the heat-loss scale from the tracker's settled pairs -- the
    evidence that raised the alarm. Recommend-only: nothing here applies
    anything; the restore service does, on an explicit request.
    """
    advice: dict[str, Any] = {
        "drift_alarm": bool(getattr(ring, "alarmed", False)),
        "current_scale": None if scale is None else round(float(scale), 3),
        "refit": None,
        "restore": None,
    }
    if ring is None or not ring.alarmed:
        return advice
    snap = ring.best_restore()
    if snap is not None:
        thermal = (snap.get("learners") or {}).get("thermal_learning") or {}
        advice["restore"] = {
            "taken_at": snap.get("taken_at"),
            "scale": thermal.get("house_heat_loss_scale"),
        }
    base_u, capacity = _house_loss_terms(params)
    advice["refit"] = heat_loss_refit(
        tracker.samples,
        current_scale=float(scale),
        base_u=base_u,
        capacity=capacity,
        dt_hours=dt_hours,
        min_delta=HOUSE_LOSS_MIN_DELTA,
        max_residual=HOUSE_LOSS_MAX_RESIDUAL,
        settle=boost.SPACE_SETTLE_TAIL,
        since=tracker.evidence_since,
    )
    return advice


def model_restart_advice(coord: Any) -> dict[str, Any]:
    """``restart_advice`` read off the coordinator's own learners."""
    ctx = getattr(coord, "_ctx", coord)
    return restart_advice(
        getattr(coord, "_snapshot_ring", None),
        coord._house_heat_loss_scale,
        ctx._thermal_params,
        coord._accuracy,
        ctx._config.optimization_interval / 60.0,
    )


async def async_adopt_heat_loss_refit(coord: Any) -> bool:
    """Accept the drift advisor's heat-loss refit (#1936); True when applied.

    Through ``_apply_learner_payloads`` -- the path every snapshot restore
    takes -- with the thermal store's own current payload and only the scale
    replaced, so nothing else moves. The restore restarts the evidence,
    which is what keeps the pairs this refit came from out of the next one.
    """
    # #4554: wait for startup reads before writing learners, matching
    # async_restore_learned_snapshot so an in-flight load cannot overwrite the refit.
    for store in _restored_stores(coord):
        await store.async_wait_for_read()
    refit = model_restart_advice(coord)["refit"]
    scale = refit["scale"] if refit else None
    if scale is None:
        _LOGGER.warning(
            "No heat-loss refit is on offer: it needs an active drift alarm "
            "and %g settled days of evidence", REFIT_SETTLED_DAYS,
        )
        return False
    previous = coord._house_heat_loss_scale
    coord._apply_learner_payloads(
        {"thermal_learning": {**coord._thermal_learning_payload(), "house_heat_loss_scale": scale}}
    )
    _LOGGER.info(
        "House heat-loss scale restarted from the drift refit on request: "
        "%.3f -> %.3f (estimator band about +/-7-10%%)",
        previous, coord._house_heat_loss_scale,
    )
    await coord._async_save_thermal_learning()
    await coord._async_save_accuracy()
    # A cycle re-plans on the adopted scale and re-takes the advice the
    # inbox and the house grade read (``_insight_view``, once a cycle).
    await coord.async_request_refresh()
    return True


#: Each learned store by name, in ``_restored_stores``' order, with what a
#: factory reset drops of it (R10-FACTORY-RESET): the keys that then load absent,
#: their initial state, or None for a store learned throughout. The heat-loss
#: pair is the void path's (``_void_heat_loss_learners``); the rest is fact --
#: the anchors, the meter's last COP, snow memory, the frequency watchdog's
#: latch, the billed peaks and the operation mode.
_FACTORY_VOID: Final[tuple[tuple[str, tuple[str, ...] | None], ...]] = (
    ("thermal_learning", (
        "buffer_cooling_rate", "buffer_cooling_samples", _COP_STORE_KEY, "cop_samples",
        "vent_cusum", _COP_BASELINE_KEY, _COP_HEALTH_CUSUM_KEY, "immersion_events",
        "capacity_envelope", "solar_aperture", "internal_gains_profile",
        "curve_learner", "freq_map", "flow_bias",
    )),
    ("dhw_profile", None),
    ("dhw_draws", None),
    ("price_model", None),
    ("accuracy", ("accuracy", "dhw_accuracy", "defrost", "comfort")),
    ("duty_switch", None),
)


async def _async_store_documents(coord: Any) -> dict[str, Any]:
    """Each learned store's document by name, the learners flushed to them first."""
    await _async_save_restored(coord)
    return {name: await store.async_load() for (name, _), store in zip(_FACTORY_VOID, _restored_stores(coord))}


def voided_documents(stored: Mapping[str, Any]) -> dict[str, Any]:
    """Each learned store's document with ``_FACTORY_VOID``'s keys dropped; None
    for a store voided whole."""
    return {name: None if keys is None else {k: v for k, v in (stored[name] or {}).items() if k not in keys}
            for name, keys in _FACTORY_VOID}


async def _async_rewrite_entry(coord: Any, documents: Callable[[], Awaitable[Mapping[str, Any]]],
                               settings: tuple[dict[str, Any], dict[str, Any]] | None) -> bool:
    """Unload; write ``documents()`` (None removes a store) and ``settings``; set up again. False if refused."""
    entry, hass = coord.entry, coord.hass
    if not await hass.config_entries.async_unload(entry.entry_id):
        return False
    written = await documents()
    for (name, _), store in zip(_FACTORY_VOID, _restored_stores(coord)):
        if name in written:
            await (store.async_remove() if written[name] is None else store.async_save(written[name]))
    if settings is not None:
        hass.config_entries.async_update_entry(entry, data=settings[0], options=settings[1])
    await hass.config_entries.async_setup(entry.entry_id)
    return True


async def async_factory_reset(coord: Any, scope: str) -> bool:
    """``scope``'s settings, learners or both to their defaults (R10-FACTORY-RESET): the undo
    point; then, unloaded so no save in flight writes the old state back, the heat-loss pair's
    void path, the rest written, the entry set up again. False, only the undo point, if refused."""
    for store in (*_restored_stores(coord), coord._snapshot_store):
        await store.async_wait_for_read()
    entry, documents = coord.entry, await _async_store_documents(coord)
    coord._snapshot_ring.take(dt_util.now(), coord._learner_snapshot_payloads(), coord._accuracy.summary(),
                              coord._inputs_unhealthy() is None,
                              {**undo_point(scope, entry.data, entry.options), "stores": documents})
    await coord._async_save_snapshots()

    async def voided() -> dict[str, Any]:
        if scope == FACTORY_RESET_SCOPES[0]:
            return {}
        await coord.async_reset_heat_loss_learners()
        return voided_documents(await _async_store_documents(coord))

    ctx = _ctx_of(coord)
    settings = None if scope == FACTORY_RESET_SCOPES[1] else factory_settings(
        entry.data, entry.options, two_zone=ctx._thermal_params.two_zone_enabled,
        dhw=ctx._thermal_params.dhw_enabled, wood=wood_furnace_on(ctx._config))
    done = await _async_rewrite_entry(coord, voided, settings)
    _LOGGER.warning("Factory reset (%s) %s", scope, "applied; restore_learned_snapshot undoes it" if done
                    else "not applied: Home Assistant refused to unload the entry")
    return done


async def _async_undo_factory_reset(coord: Any, snap: dict[str, Any]) -> bool:
    """A reset's undo point back: its stores' documents and the settings it dropped,
    over the wiring in force; spent, an ordinary snapshot. False where the unload is refused."""
    undo = snap["before_reset"]

    async def spent() -> Mapping[str, Any]:
        del snap["before_reset"]
        await coord._async_save_snapshots()
        return undo.get("stores") or {}

    return await _async_rewrite_entry(coord, spent, undone_settings(coord.entry.data, coord.entry.options, undo))

#: Which configured entity backs each published temperature -- the table
#: `_thermal_view` builds its ``reading_ok`` map from. ``ThermalState`` has
#: constructor defaults (55.0 tank, 40.0 buffer, 22.0 slab, 21.0 either
#: floor, 5.0 outdoor), and a field an entity did not read keeps one or takes
#: a stand-in (``house_level``, ``tank_levels``): without this map nothing
#: downstream can tell a measurement from either (#282).
READING_SOURCES: dict[str, str] = {
    # The indoor thermometer is the upper zone, by the two-zone convention
    # `_update_current_state` states and applies.
    "upper_floor_temperature": CONF_INDOOR_TEMP_ENTITY,
    # Only a real lower-floor thermometer; the room-temperature fallback is
    # a modelling stand-in, not a second measurement.
    "lower_floor_temperature": CONF_LOWER_FLOOR_TEMP_ENTITY,
    "floor_return_temperature": CONF_FLOOR_RETURN_TEMP_ENTITY,
    # The slab is never sensed. It is integrated from the floor return, so
    # it is a live estimate exactly while that sensor reads and a one-off
    # `room + 1.0` seed otherwise.
    "slab_temperature": CONF_FLOOR_RETURN_TEMP_ENTITY,
    "buffer_tank_temperature": CONF_BUFFER_TANK_TEMP_ENTITY,
    # Published by `_dhw_view`; the freshness of every temperature this
    # integration publishes belongs in one map.
    "dhw_temperature": CONF_DHW_TEMP_ENTITY,
    # The one this map was missing. Without an outdoor thermometer the 5.0
    # default is what the Outdoor sensor, the climate attribute and the
    # modelled COP all read, every cycle, forever -- and nothing said so.
    "outdoor_temperature": CONF_OUTDOOR_TEMP_ENTITY,
}

# Age limit for the DHW inlet probe, read outside InputReader. It is
# genuinely slow-moving (ground temperature), so a day; past that the
# seasonal model is the honest fallback.
DHW_INLET_MAX_AGE_MINUTES = 24.0 * 60.0


class ForecastArrays(NamedTuple):
    """The horizon, as the optimizer sees it.

    A NamedTuple rather than a dataclass so the seven series stay indexable
    for the callers that slice them, while everything else can use the names
    instead of remembering that position five is the price provenance mask.
    """

    #: Raw import prices. The optimizer charges consumption piecewise against
    #: ``pv_surplus`` — up to it at the export compensation, beyond it at
    #: these — so no repricing happens here.
    prices: np.ndarray
    outdoor_temps: np.ndarray
    wind_speeds: np.ndarray
    precipitation: np.ndarray
    solar_radiation: np.ndarray
    #: True where the price came from published market data rather than the
    #: learned diurnal prior.
    price_known: np.ndarray
    pv_surplus: np.ndarray
    #: The prior's learned one-sigma dispersion per step (#34), zero on
    #: known steps. Appended, never inserted: the positional consumers
    #: slice by index and an insertion would silently re-map them all.
    price_sigma: np.ndarray = np.array([], dtype=float)
    #: Forecast relative humidity per step, % with NaN where unknown (#21).
    #: Appended, never inserted — same rule as above.
    humidity: np.ndarray = np.array([], dtype=float)
    #: Forecast snowfall rate per step, cm/h (#30). Zero when no data.
    snowfall: np.ndarray = np.array([], dtype=float)

    @classmethod
    def empty(cls) -> "ForecastArrays":
        """No usable horizon, so the caller should skip the run."""
        blank = np.array([], dtype=float)
        return cls(
            blank, blank, blank, blank, blank, blank, blank, blank, blank,
            blank,
        )

    def series(self, external_heat_kw: np.ndarray | None, fuel_sek_per_kwh: Mapping[str, float | None] | None = None,
               source: Mapping[str, Any] | None = None, room_heat_kw: np.ndarray | None = None) -> ForecastSeries:
        """The solve's forecast; the live plan and the what-if it is differenced
        against build it alike, the price sigma (#34) and humidity (#21) included."""
        return ForecastSeries(
            prices=self.prices, outdoor_temps=self.outdoor_temps, wind_speeds=self.wind_speeds,
            precipitation=self.precipitation, solar_radiation=self.solar_radiation,
            price_known=self.price_known, pv_surplus=self.pv_surplus, price_sigma=self.price_sigma,
            humidity=_humidity_with_data(self.humidity), external_heat_kw=external_heat_kw,
            room_heat_kw=room_heat_kw, fuel_sek_per_kwh=fuel_sek_per_kwh, **(source or {}),
        )


# House heat loss learning: the interval gates. The estimator, its step
# constants and the folds are ``fabric_learning``'s.
# Below this indoor/outdoor difference the residual says almost nothing about
# UA and dividing by it amplifies sensor noise without limit.
HOUSE_LOSS_MIN_DELTA = 6.0
HOUSE_LOSS_MIN_SAMPLE_HOURS = 0.15
#: The interval learners' ``(min, max)`` sample length, which a heat counter's span lands inside.
HOUSE_LOSS_SAMPLE_BOUNDS_H = (HOUSE_LOSS_MIN_SAMPLE_HOURS, HOUSE_LOSS_MAX_SAMPLE_HOURS)
# What the re-anchor reads back; a store missing any is adopted on load.
_HEAT_LOSS_ANCHOR_KEYS = ("house_heat_loss_anchor", "lower_floor_loss_anchor", "house_heat_loss_basis", "heat_loss_zone_entities")
# Residuals beyond this are a door left open, a wood stove, or a sensor glitch
# rather than a heat loss error.
HOUSE_LOSS_MAX_RESIDUAL = 1.0  # °C


def _loss_residual_rejected(residual: float, what: str) -> bool:
    """Whether a fabric-loss residual is too large to be a heat-loss error.

    The one magnitude gate both loss learners fold behind; a refusal is
    logged naming the learner (``what``), so the two cannot disagree on the
    bound or on whether a refused sample is reported.
    """
    if abs(residual) <= HOUSE_LOSS_MAX_RESIDUAL:
        return False
    _LOGGER.debug(
        "Ignoring %s sample: residual %.2f°C is too large to be a heat loss error",
        what,
        residual,
    )
    return True


#: The confidence one EWMA time constant (``1 / HOUSE_LOSS_ALPHA`` samples)
#: reaches, about ``1 - 1/e``: from here on more of the scale is measurement
#: than starting prior. Derived from the learner's constant, no tuning of its own.
_HOUSE_LOSS_CONVERGED_CONFIDENCE = house_loss_confidence(round(1.0 / HOUSE_LOSS_ALPHA))


def house_loss_converged(samples: int) -> bool:
    """Whether the heat-loss scale is the house as measured (#2258).

    The one predicate the learning view's ``house_heat_loss_learned`` (the
    Health tab's "learned") and the envelope grade both read, so the two
    cannot disagree about whether the learner has converged.
    """
    return house_loss_confidence(samples) >= _HOUSE_LOSS_CONVERGED_CONFIDENCE


def internal_gains_gate_open(house_samples: int) -> bool:
    """#2223: the gains profile folds only once the heat-loss level has converged.

    The one gate ``_fold_internal_gains`` and the learner progress view read.
    """
    return house_loss_confidence(house_samples) >= INTERNAL_GAINS_MIN_UA_CONFIDENCE


def _solar_aperture_walked(samples: int) -> float:
    """The aperture's EWMA walk: one ``SOLAR_APERTURE_ALPHA`` step per sample past its gate."""
    walk = max(0, samples - SOLAR_APERTURE_MIN_SAMPLES)
    return 1.0 - (1.0 - SOLAR_APERTURE_ALPHA) ** walk


def learner_progress_view(
    state: ThermalState,
    params: ThermalParameters,
    config: Any,
    snapshots: Sequence[Mapping[str, Any]],
    samples: tuple[float, float, float],
    frozen: Mapping[str, Freeze | None] | None = None,
) -> dict[str, LearnerProgress]:
    """Each thermal learner's phase, progress and wait (R10-IDENT Q3).

    ``samples`` are the house, lower and solar learners' counts; a
    non-finite one (a corrupted store) counts as none. ``frozen``: the
    freeze each learner recorded this cycle, with its end, by learner; a
    card learner reads its own (``HELD_BY``).
    ``learner_progress`` owns the phases, this only gathers their inputs.
    """
    counts = {
        name: int(n) if np.isfinite(n) else 0
        for name, n in zip(("house", "lower", "solar"), samples)
    }
    rates = snapshot_rates(snapshots, dt_util.now(), counts)
    outdoor = state.outdoor_temperature

    # The house, lower and gains folds' own dark gate (#2223), on the reading now.
    darker = "darker" if is_sunlit_interval(state.solar_radiation) else None

    def colder(zone: float) -> str | None:
        # The house and lower folds' own ΔT gate, on the reading in force now.
        return "colder" if zone - outdoor < HOUSE_LOSS_MIN_DELTA else None

    house_cold = colder(_learned_zone_temperature(state, params))
    house_wait = house_cold or darker
    # The aperture folds inside the house learner, behind its ΔT gate and
    # ahead of its dark one.
    irradiance = float(state.solar_radiation or 0.0)
    solar_wait = "sunnier" if irradiance < SOLAR_APERTURE_MIN_IRRADIANCE else house_cold
    learners = {
        "house": LearnerInputs(
            True, counts["house"], house_loss_converged, house_loss_confidence,
            house_wait, rates["house"],
        ),
        "lower": LearnerInputs(
            params.two_zone_enabled and bool(config.lower_floor_temp_entity),
            counts["lower"], None, house_loss_confidence,  # the same HOUSE_LOSS_ALPHA step
            colder(state.lower_floor_temperature) or darker, rates["lower"],
        ),
        "solar": LearnerInputs(
            bool(config.solar_aperture_learning_enabled), counts["solar"],
            lambda n: n >= SOLAR_APERTURE_MIN_SAMPLES, _solar_aperture_walked,
            solar_wait, rates["solar"],
        ),
        # Counts the house learner's samples until its gate opens; the profile
        # has no count of its own past it, so settling carries no progress.
        "gains": LearnerInputs(
            bool(config.internal_gains_learning_enabled), counts["house"],
            internal_gains_gate_open, None, house_wait, rates["house"],
        ),
    }
    return {name: learner_progress(inputs, (frozen or {}).get(HELD_BY[name])) for name, inputs in learners.items()}


THERMAL_LEARNING_STORE_VERSION = 1

# COP learning. Slower than the house-loss learner because a single interval's
# ratio of commanded to measured power is noisy: compressor start transients,
# defrost cycles and any auxiliary heater all land in the measurement.
COP_LEARNING_ALPHA = 0.03
COP_LEARNING_MAX_STEP = 0.05


_PROCESS_LOCK = threading.Lock()
_PROCESS_WORKER: "subprocess.Popen[bytes] | None" = None
# D14-s3-02: the job in the worker, as its awaiter's cancel event, and that
# worker; ``_JOB_LOCK`` is held across no I/O, so the loop may take it.
_JOB_LOCK = threading.Lock()
_JOB_IN_WORKER: "tuple[threading.Event, subprocess.Popen[bytes]] | None" = None
_PROCESS_ATEXIT = False
# #1755: the cause latch is keyed by config-entry id, not one per process —
# entry B's recovery must not withdraw entry A's notice. ``None`` is the key
# for a caller that does not name an entry (the pre-#1755 per-hass behaviour).
_WORKER_FALLBACK_CAUSES: dict[Any, str] = {}
_WORKER_FALLBACK_STREAK = f"{DOMAIN}_worker_fallback_streak"
# #1755: the config-entry id of the solve in flight, so the worker-fallback
# streak and cause are keyed per entry. A contextvar (task-scoped): two entries
# solving concurrently run in separate tasks, so their contexts never mix, and
# the test doubles that replace ``_await_optimize`` keep the signature they
# already mimic. The coordinator sets it before each solve; ``_await_optimize``
# reads it. Default ``None`` is the pre-#1755 per-hass key.
_CURRENT_ENTRY_ID: contextvars.ContextVar[Any] = contextvars.ContextVar(
    "hpo_current_entry_id", default=None
)

class ProcessWorkerUnavailable(RuntimeError):
    """The process route could not carry the job: spawn, transport or unpickle.

    Distinct from an error the job itself raised, which comes back as
    ``("err", ...)`` and belongs to the caller. Only this one may degrade to
    an in-process solve (#511).
    """


class ProcessWorkerTimeout(ProcessWorkerUnavailable):
    """The worker took the job and gave no reply within the deadline.

    Not a transport fault that an in-process solve would route around: the
    same job would occupy an executor thread just as long. The worker has
    been reaped; the caller keeps the last plan and the next cycle spawns a
    fresh worker.
    """


def _worker_env() -> dict[str, str]:
    """Make the package importable in the child under BOTH of its names.

    Home Assistant loads the integration as
    ``custom_components.heatpump_optimizer``, and pickle ships a module-level
    function by qualified NAME, so that spelling has to resolve in the child
    as well as the bare ``heatpump_optimizer`` the test suite uses. Exporting
    only the package's parent left every real install unable to unpickle any
    job at all (#511).
    """
    env = os.environ.copy()
    here = Path(__file__).resolve().parent
    # here.parent is <config>/custom_components; here.parent.parent is
    # <config> under Home Assistant, and the repository root under test.
    extra = [str(here.parent), str(here.parent.parent)]
    tests_dir = here.parent.parent / "tests"
    if tests_dir.is_dir():
        extra.append(str(tests_dir))
        extra.append(str(tests_dir / "hastub"))
    old = env.get("PYTHONPATH")
    env["PYTHONPATH"] = os.pathsep.join(extra + ([old] if old else []))
    return env


def _ensure_worker() -> "subprocess.Popen[bytes]":
    """Persistent child interpreter. Not multiprocessing: spawn reimports __main__."""
    global _PROCESS_WORKER, _PROCESS_ATEXIT
    worker = _PROCESS_WORKER
    if worker is not None and worker.poll() is None:
        return worker
    script = Path(__file__).resolve().with_name("process_worker.py")
    _PROCESS_WORKER = subprocess.Popen(
        [sys.executable, "-u", str(script)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=None,
        env=_worker_env(),
    )
    if not _PROCESS_ATEXIT:
        atexit.register(_shutdown_process_pool, at_exit=True)
        _PROCESS_ATEXIT = True
    return _PROCESS_WORKER


def _shutdown_process_pool(*, at_exit: bool = False) -> None:
    """Reap the solve worker. ``at_exit`` is the ``atexit`` backstop's route.

    ``Popen.wait(timeout=...)`` polls with ``time.sleep``, and ``atexit``
    handlers run on the thread that started the interpreter -- under Home
    Assistant, the loop thread. ``homeassistant.util.loop.protect_loop`` fires
    on ``threading.get_ident() == loop_thread_id`` alone and never asks whether
    a loop is still running, so that wait is reported as a blocking call in the
    event loop although the loop has already gone, and the report tells the
    user to open a bug here (#533). Nothing is being served by then, so the
    stall is not the harm; the report is.

    ``SIGKILL`` and a timeout-less ``wait`` reap the child through
    ``os.waitpid``, which blocks in C without ``time.sleep``. Nothing is lost
    by not asking politely at that point: stdin is closed above, which is the
    worker's own clean exit (``process_worker.run_worker`` returns on EOF), and
    it holds no file, lock or buffer that a ``SIGTERM`` would let it flush.

    D1-s2-05: the handle is taken and the child killed BEFORE the lock. The
    lock is held by ``_run_in_process`` for a whole solve, so taking it first
    was Home Assistant's stop waiting out the entire in-flight solve before
    reaping. Killing first breaks that solve's pipe read at once --
    ``_run_in_process`` translates the dead pipe into its own fallback route
    and releases the lock -- so the swap below never waits longer than that.
    """
    global _PROCESS_WORKER
    worker = _PROCESS_WORKER
    if worker is None:
        return
    try:
        if worker.stdin:
            worker.stdin.close()
    except Exception:  # noqa: BLE001 - shutdown must not raise
        pass
    if worker.poll() is None:
        if at_exit:
            try:
                worker.kill()
                worker.wait()
            except Exception:  # noqa: BLE001 - shutdown must not raise
                pass
        else:
            worker.terminate()
            try:
                worker.wait(timeout=2)
            except Exception:  # noqa: BLE001
                worker.kill()
    # Bounded: a read the kill above did not break would otherwise hold the
    # stop for as long as it held the lock (observed: the shutdown ran into
    # the supervisor's timeout). Skipping the swap then only leaves a handle
    # to a dead child, which ``_ensure_worker`` replaces on its next call.
    if not _PROCESS_LOCK.acquire(timeout=_SHUTDOWN_LOCK_TIMEOUT_S):
        _LOGGER.debug("Solve worker lock still held at stop; skipping the handle swap")
        return
    try:
        # Only the swap is locked, and only when this reap's own handle is
        # still the installed one: a solve that died on the killed pipes has
        # already cleared it, and a worker spawned after that must not be
        # clobbered by a stop it outlived.
        if _PROCESS_WORKER is worker:
            _PROCESS_WORKER = None
    finally:
        _PROCESS_LOCK.release()


@callback
def async_register_worker_shutdown(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
    """Reap the solve worker at Home Assistant's stop, on the executor (#525).

    ``Popen.wait`` polls with ``time.sleep``, and the ``atexit`` backstop
    above runs on the loop thread, where a child that does not answer
    ``terminate`` stalls the whole instance for the full two-second timeout.
    Reaping at ``EVENT_HOMEASSISTANT_STOP`` instead leaves that backstop
    nothing to wait for. Dropped with the entry, so a reload does not stack
    up one-shot listeners.
    """

    async def _stop(_event: Event) -> None:
        hass.data[solve_gate.WORKER_STOPPING] = True  # before the reap: the solve it breaks is no fault
        await hass.async_add_executor_job(_shutdown_process_pool)

    entry.async_on_unload(
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _stop)
    )


def _reply_ready(stream: Any, timeout_s: float) -> bool:
    """Whether ``stream`` turns readable within ``timeout_s``.

    A selector, never ``select.select``: that refuses any descriptor at or
    above FD_SETSIZE (1024), and Home Assistant raises its own soft fd limit
    past it, so a worker respawned into a full fd table read as a transport
    fault and every solve fell back in process.
    """
    with selectors.DefaultSelector() as selector:
        selector.register(stream, selectors.EVENT_READ)
        return bool(selector.select(timeout_s))


def _send_job(stream: Any, job: bytes, timeout_s: float) -> None:
    """Write ``job`` whole within ``timeout_s``: a worker alive but not reading fills the pipe for good.

    A stream with no descriptor (an in-memory one) is written directly.
    """
    try:
        fd = stream.fileno()
    except (AttributeError, OSError, ValueError):
        stream.write(job)
        stream.flush()
        return
    os.set_blocking(fd, False)
    deadline, left = time.monotonic() + timeout_s, memoryview(job)
    with selectors.DefaultSelector() as selector:
        selector.register(fd, selectors.EVENT_WRITE)
        while left:
            left_s = deadline - time.monotonic()
            if left_s <= 0 or not selector.select(left_s):
                raise ProcessWorkerTimeout(f"process worker took no whole job within {timeout_s:g} s")
            try:
                left = left[os.write(fd, left):]
            except BlockingIOError:
                continue


def _frame_reader(fd: int, timeout_s: float) -> SimpleNamespace:
    """``pickle.load``'s file over the reply pipe, every read under one deadline.

    Reads the raw descriptor, never the buffered stream, whose held bytes a
    selector cannot see. It has no ``peek``, so the unpickler asks for
    exactly the bytes it consumes and nothing past the frame is taken.
    """
    deadline = time.monotonic() + timeout_s
    left_bytes = _REPLY_FRAME_MAX_BYTES

    def read(size: int) -> bytes:
        nonlocal left_bytes
        # Refused on the size asked for, before ``os.read`` allocates it: a
        # frame's declared lengths come from the worker and are not trusted.
        # Not a timeout, so the transport route reaps the worker mid-frame.
        if size > left_bytes:
            raise ValueError(
                f"reply frame exceeds {_REPLY_FRAME_MAX_BYTES} bytes"
            )
        left_bytes -= size
        chunks: list[bytes] = []
        while size > 0:
            # Checked here, not left to the wait: a descriptor at end of
            # stream always reads as ready, so the wait alone never expires.
            left_s = deadline - time.monotonic()
            if left_s <= 0 or not _reply_ready(fd, left_s):
                raise ProcessWorkerTimeout(
                    f"process worker stopped mid-reply: the frame did not "
                    f"arrive within {timeout_s:g} s"
                )
            chunk = os.read(fd, size)
            if not chunk:
                break  # end of stream: the unpickler reports the short frame
            chunks.append(chunk)
            size -= len(chunk)
        return b"".join(chunks)

    def readline() -> bytes:
        # Only text opcodes ask, and the worker's binary protocol sends none.
        line = b""
        while not line.endswith(b"\n") and (byte := read(1)):
            line += byte
        return line

    return SimpleNamespace(read=read, readline=readline)


def _read_reply(stdout: Any) -> Any:
    """The worker's ``(status, payload)``, its wait and its frame each bounded.

    The worker serialises its whole reply before writing it
    (``process_worker._dump``), so a readable pipe means the job is done.
    Waiting for that with a deadline instead of blocking in ``pickle.load``
    matters because a worker alive but silent never raises, and holding
    ``_PROCESS_LOCK`` in that read wedged every later solve, every reload and
    the stop path until a restart. The frame then has its own deadline, so a
    writer stopped mid-reply (SIGSTOP, a stalled host) cannot hold it either.
    A stream with no descriptor (an in-memory one) has nothing to wait on
    and is read directly; the worker's pipe always has one.
    """
    try:
        fd = stdout.fileno()
    except (AttributeError, OSError, ValueError):
        return pickle.load(stdout)
    timeout = PROCESS_REPLY_TIMEOUT_S
    if not _reply_ready(stdout, timeout):
        raise ProcessWorkerTimeout(
            f"process worker gave no reply within {timeout:g} s"
        )
    return pickle.load(_frame_reader(fd, _REPLY_FRAME_TIMEOUT_S))


def _reap_killed(worker: "subprocess.Popen[bytes]") -> None:
    """Kill a worker whose stream is in an unknown state, and reap it, bounded.

    Both of ``_run_in_process``'s fault arms hold ``_PROCESS_LOCK`` here: a
    child the kill does not end at once (one stuck in the kernel on I/O) must
    not hold every peer's solve behind an unbounded wait (D1-s3-04). Never
    raises, so the cause the caller re-raises is not masked.
    """
    try:
        worker.kill()
        worker.wait(timeout=_SHUTDOWN_LOCK_TIMEOUT_S)
    except Exception:  # noqa: BLE001 - must not mask the caller's cause
        pass


def _run_in_process(fn: Callable[..., Any], args: tuple[Any, ...], cancelled: threading.Event | None = None) -> Any:
    """Run ``fn(*args)`` in the process worker. ``fn`` must be picklable.

    The translating try opens at the SPAWN, not after it (D1-s2-55): a
    worker that cannot start raises a bare ``OSError`` out of
    ``subprocess.Popen``, and raised before the try it escaped as itself --
    ``_await_optimize`` catches only ``ProcessWorkerUnavailable``, so an
    install that could not fork got neither the in-process fallback nor its
    repair notice: no plan at all.

    The job is serialised whole before the pipe is touched, as the worker's
    replies are (``process_worker._dump``): a job that will not pickle fails
    here with the worker untouched, never as a dropped handle to a child
    parked on half a frame. A fault after that leaves the stream in an
    unknown state, so the child is reaped, never left running unheld.
    ``cancelled`` is ``_await_process``'s: set, the job is dropped unrun, or
    its worker killed under it and reaped here, never handed the next job.
    """
    global _PROCESS_WORKER, _JOB_IN_WORKER
    try:
        job = pickle.dumps((fn, args), protocol=pickle.HIGHEST_PROTOCOL)
    except Exception as err:  # noqa: BLE001 - the job's state, not the worker
        raise ProcessWorkerUnavailable(f"job cannot be pickled: {err}") from err
    with _PROCESS_LOCK:
        worker: "subprocess.Popen[bytes] | None" = None
        try:
            worker = _ensure_worker()
            stdin, stdout = worker.stdin, worker.stdout
            if stdin is None or stdout is None:
                raise ProcessWorkerUnavailable("process worker pipes missing")
            with _JOB_LOCK:
                if cancelled is not None and cancelled.is_set():
                    raise ProcessWorkerUnavailable("job cancelled before it reached the worker")
                _JOB_IN_WORKER = None if cancelled is None else (cancelled, worker)
            try:
                _send_job(stdin, job, _REPLY_FRAME_TIMEOUT_S)
                status, payload = _read_reply(stdout)
            except ProcessWorkerTimeout:
                _PROCESS_WORKER = None
                _reap_killed(worker)
                raise
            finally:
                with _JOB_LOCK:
                    _JOB_IN_WORKER = None
                    killed = cancelled is not None and cancelled.is_set()
            if killed:  # the cancel's kill landed after the reply: the transport arm reaps it
                raise ConnectionAbortedError("job cancelled; its worker was killed")
        except ProcessWorkerUnavailable:
            # Already the class the fallback route catches; rewrapping it
            # would bury the pipes/load-err cause under a generic one.
            raise
        except Exception as err:  # noqa: BLE001 - transport, never the job
            _PROCESS_WORKER = None
            if worker is None:
                raise ProcessWorkerUnavailable(
                    f"process worker cannot start: {err}"
                ) from err
            rc = worker.poll()
            _reap_killed(worker)  # a no-op on a child poll() has already reaped
            raise ProcessWorkerUnavailable(
                f"process worker exited rc={rc}: {err}"
            ) from err
        if status == "load-err":
            # The child could not unpickle the job (#511) and has ended its
            # loop, so it must not be handed the next one -- reusing it races
            # the exit and reports "rc=0: Ran out of input" instead of the
            # cause. The job never ran: this is the worker being unusable,
            # not the caller's error.
            _PROCESS_WORKER = None
            raise ProcessWorkerUnavailable(
                f"process worker cannot load the job: {payload}"
            )
    if status == "err":
        raise payload
    return payload


async def _await_process(hass: HomeAssistant, fn: Callable[..., Any], *args: Any) -> Any:
    """Park on HA's executor; the CPU work is in another interpreter.

    A cancel (an unload's of its refresh, D14-s3-02) takes the job with it:
    queued, it never runs; in the worker, the worker is killed, as at stop.
    """
    cancelled = threading.Event()
    try:
        return await hass.async_add_executor_job(_run_in_process, fn, args, cancelled)
    except asyncio.CancelledError:
        with _JOB_LOCK:
            cancelled.set()
            if _JOB_IN_WORKER is not None and _JOB_IN_WORKER[0] is cancelled:
                _JOB_IN_WORKER[1].kill()
        raise


async def _await_off_loop(hass: HomeAssistant, fn: Callable[..., Any], *args: Any) -> Any:
    """Model work anywhere but the event loop (P10, #1658).

    The process worker first; a worker that cannot carry the job degrades to
    the executor, the #511 trade -- a GIL-holding thread, never the loop.
    A job that outran the reply deadline is not rerun there: the same job
    would hold an executor thread and a core with no deadline at all. It
    raises to the caller, which skips its job this cycle (the replay and the
    sensor advisor) or fails the cycle through ``_note_solve_failure`` (away
    recovery, sysid); the warning is held per job until one completes.
    """
    name = fn.__qualname__
    key = f"off_loop_timeout:{name}"
    try:
        result = await _await_process(hass, fn, *args)
    except ProcessWorkerTimeout as err:
        log_held(hass, key, True, "%s; %s skipped this cycle", err, name)
        raise
    except ProcessWorkerUnavailable as err:
        if solve_gate.worker_stopping(hass):
            raise  # the stop killed the worker: no rerun on a thread
        _LOGGER.debug("Process worker unusable (%s); using the executor", err)
        return await hass.async_add_executor_job(fn, *args)
    log_held(hass, key, False)
    return result


async def _sysid_step_off_loop(
    hass: HomeAssistant, experiment: SystemIdentification, **kwargs: Any
) -> float | None:
    """D9-s1-03: advance the experiment off the loop and take its state back.

    A step can size the injection, price the night on the declared plant and
    fit the finished experiment -- up to several reference solves of CPU.
    """
    state, override = await _await_off_loop(hass, step_detached, experiment, kwargs)
    vars(experiment).update(state)
    return None if override is None else float(override)


def _recovery_off_loop(
    hass: HomeAssistant, model: ThermalModel, live: ThermalState
) -> away_mode.RecoveryEstimate:
    """D14-s1-01: away's recovery ramp, simulated in the process worker.

    A cold house steps the model up to ``away.MAX_RECOVERY_HOURS`` deep, and
    the resolve is inline in the update cycle. The state is a snapshot taken
    here, on the loop: the job is pickled off it while callbacks write the
    live one.
    """
    house = replace(live)

    async def estimate(target_temp: float) -> float:
        return float(await _await_off_loop(
            hass, away_mode.estimate_recovery_hours,
            model, house, target_temp, house.outdoor_temperature,
        ))

    return estimate


async def _with_sensor_advisor(coordinator: Any, data: Payload) -> Payload:
    """D9-s2-01: rank the sensor advisor once per cycle, off the event loop.

    The ranking sweeps ``ThermalModel.simulate_step`` across every candidate's
    clamp band; both plan sensors publish this one cached answer, where each
    used to re-simulate it on the loop at every state write. An advisory:
    a failed ranking leaves the attribute out and never fails the cycle.
    """
    hp_kw = [  # the numbers only, holes dropped (#1226)
        float(v) for v in data.get("heat_pump_power_series") or ()
        if isinstance(v, (int, float))
    ]
    config = dict(getattr(coordinator, "_ctx", coordinator)._config)
    try:  # hp_kw positional: the worker call ships a named function
        ranking = await _await_off_loop(
            coordinator.hass, topology.rank_sensor_advisor, config, hp_kw,
            coordinator.hass.config.language,
        )
    except Exception as err:  # noqa: BLE001 - an advisory never fails the cycle
        _LOGGER.debug("Sensor advisor ranking skipped: %s", err)
        ranking = None
    if ranking:
        data["sensor_advisor"] = ranking
    return data


def _note_worker_fallback(
    hass: HomeAssistant, err: BaseException, entry_id: Any = None
) -> None:
    """Say that the plan came from the slow route, and why (#511).

    Silence here is what let a worker that could unpickle nothing ship in
    v6.3.15. The warning repeats every cycle because the log is where the
    cause is read; the notice is raised once per distinct cause so its
    timestamp still says when the failures started, as ``solve_failures`` does,
    latched per entry (``_WORKER_FALLBACK_CAUSES``).
    """
    cause = f"{type(err).__name__}: {err}"
    _LOGGER.warning(
        "Process-solve worker unusable (%s); solving in this process instead. "
        "The plan is correct, but the solve holds the GIL (#199 #290 #511).",
        cause,
    )
    if _WORKER_FALLBACK_CAUSES.get(entry_id) == cause:
        return
    _WORKER_FALLBACK_CAUSES[entry_id] = cause
    _create_issue(
        hass,
        DOMAIN,
        "solve_worker_fallback",
        is_fixable=False,
        # Persistent: a worker that cannot start is a property of the install,
        # so the notice must survive the restart that does not fix it.
        is_persistent=True,
        severity=ir.IssueSeverity.WARNING,
        translation_key="solve_worker_fallback",
        translation_placeholders={"cause": cause},
    )


def _clear_worker_fallback(hass: HomeAssistant, entry_id: Any = None) -> None:
    """This entry's process route carried a solve again; withdraw its notice.

    Per entry (#1755): reset only ``entry_id``'s streak, and delete the shared
    repair issue only once NO entry has a latched cause left -- so entry B's
    success no longer resets entry A's #783 cap or flaps A's notice.
    """
    _reset_worker_fallback_streak(hass, entry_id)
    _WORKER_FALLBACK_CAUSES.pop(entry_id, None)
    # Also when nothing was latched: a notice restored from before a restart
    # has no cause in this process and would otherwise never clear (D1-s1-01).
    if not _WORKER_FALLBACK_CAUSES:
        ir.async_delete_issue(hass, DOMAIN, "solve_worker_fallback")


def _worker_fallback_streak(hass: HomeAssistant, entry_id: Any = None) -> int:
    data = getattr(hass, "data", None)
    if not isinstance(data, dict):
        return 0
    bag = data.get(_WORKER_FALLBACK_STREAK)
    if not isinstance(bag, dict):
        return 0
    try:
        return int(bag.get(entry_id) or 0)
    except (TypeError, ValueError):
        return 0


def _bump_worker_fallback(hass: HomeAssistant, entry_id: Any = None) -> int:
    data = getattr(hass, "data", None)
    if not isinstance(data, dict):
        return 1
    bag = data.get(_WORKER_FALLBACK_STREAK)
    if not isinstance(bag, dict):
        bag = data[_WORKER_FALLBACK_STREAK] = {}
    n = _worker_fallback_streak(hass, entry_id) + 1
    bag[entry_id] = n
    return n


def _reset_worker_fallback_streak(hass: HomeAssistant, entry_id: Any = None) -> None:
    data = getattr(hass, "data", None)
    if isinstance(data, dict):
        bag = data.get(_WORKER_FALLBACK_STREAK)
        if isinstance(bag, dict):
            bag.pop(entry_id, None)


async def _await_optimize(
    hass: HomeAssistant, optimizer: Any, inputs: SolveInputs
) -> Any:
    """Submit ``optimizer.optimize`` through the process pool (#199 #290).

    A worker that cannot carry the job degrades to an in-process solve rather
    than to no plan (#511). That re-acquires the GIL the process route exists
    to escape, which is the accepted trade -- a slow plan beats none -- and it
    is never silent, or this class of fault ships again. After
    ``WORKER_FALLBACK_CAP`` consecutive fallbacks for the SAME config entry the
    in-process solve is skipped and the last plan stays published (#783),
    the streak and cause keyed per entry off ``_CURRENT_ENTRY_ID`` (#1755).
    """
    entry_id = _CURRENT_ENTRY_ID.get()
    try:
        result = await _await_process(hass, optimize_in_process, optimizer, inputs)
    except ProcessWorkerTimeout as err:
        # Held, not per cycle: a worker that keeps timing out warns once and
        # says "Resolved" on the first solve it carries again (R10 N-log-flood).
        log_held(hass, f"process_worker_timeout:{entry_id}", True,
                 "%s; keeping the last plan, a fresh worker starts next cycle", err)
        _raise_update_failed(
            "process_worker_timeout", f"{err}; the last plan stays in effect", err,
            minutes=f"{PROCESS_REPLY_TIMEOUT_S / 60:.0f}",
        )
    except ProcessWorkerUnavailable as err:
        if solve_gate.worker_stopping(hass):
            raise  # the stop killed the worker: no notice, no in-process rerun
        _note_worker_fallback(hass, err, entry_id)
        n = _bump_worker_fallback(hass, entry_id)
        if n > WORKER_FALLBACK_CAP:
            _raise_update_failed(
                "process_worker_unusable", f"The optimization worker failed for {n} consecutive cycles; "
                "the last plan stays in effect", err, cycles=str(n),
            )
        return await hass.async_add_executor_job(
            optimize_in_process, optimizer, inputs
        )
    _clear_worker_fallback(hass, entry_id)
    log_held(hass, f"process_worker_timeout:{entry_id}", False)
    return result


def _warm_seeded(
    coord: "HeatPumpOptimizerCoordinator", optimizer: Any
) -> Any:
    """Hand a fresh per-solve optimizer the previous cycle's shipped plan.

    ``SolveRecord.optimizer`` builds a fresh optimizer for every solve and
    the solve itself runs in a worker process, so no optimizer survives an
    MPC cycle.
    This is the seat that carries the MPC warm start (#1295) across one: the
    previous plan lives on the coordinator as ``_optimization_result``, and
    ``HeatPumpOptimizer`` reads it back as one extra multi-start candidate.
    Nothing is copied when there is no previous plan (a cold start), and the
    optimizer itself drops a plan whose width does not match the horizon it is
    asked to solve.
    """
    result = coord._optimization_result
    if result is not None:
        optimizer._prev_shipped_plan = np.asarray(
            result.power_schedule, dtype=float
        ).copy()
    return optimizer


@dataclass(frozen=True)
class SolveRecord:
    """One solve's inputs, built once and never written (#1736).

    The three hubs say what the user configured and the sensors last read;
    a record says what ONE solve plans with -- this solve's tariff and
    draw blend, the away setback, economy's floor -- in private copies. The
    live solve, the fuse advisor and the price tiles read the same record,
    so nothing is written into the hubs for the width of the await and
    nothing is unwound after it.
    """

    config: OptimizationConfig
    params: ThermalParameters
    inputs: SolveInputs
    #: The band ``params`` books (``draw_range.solve_band``), stamped on the
    #: plan this record solves so the arbiter maps it by the same band.
    band: draw_range.SolveBand

    def optimizer(self) -> HeatPumpOptimizer:
        return HeatPumpOptimizer(ThermalModel(self.params), self.config)


def _tariff_fields(tariff: CapacityTariff, threshold_kw: float) -> dict[str, Any]:
    """The capacity tariff as the configuration fields a solve prices it by."""
    return {
        "peak_price_per_kw": tariff.marginal_price_per_kw,
        "peak_threshold_kw": threshold_kw,
        "peak_window_minutes": tariff.window_minutes,
        "peak_count": tariff.peaks_averaged,
        "peak_distinct_days": tariff.distinct_days,
        "peak_months": tariff.months,
        "peak_hours": tariff.peak_hours,
        "peak_weekdays_only": tariff.weekdays_only,
        "peak_offpeak_factor": tariff.offpeak_factor,
    }


def _energy_totals_view(totals: dict[str, float]) -> EnergyTotals:
    """The six lifetime accumulators, rounded for the payload."""
    return {
        "space_energy_kwh": round(totals["space_energy_kwh"], 4),
        "dhw_energy_kwh": round(totals["dhw_energy_kwh"], 4),
        "total_energy_kwh": round(totals["total_energy_kwh"], 4),
        "space_cost": round(totals["space_cost"], 4),
        "dhw_cost": round(totals["dhw_cost"], 4),
        "total_cost": round(totals["total_cost"], 4),
    }


def _sweep_price(kwh_price: float | None, prices: list[dict[str, Any]]) -> float:
    """The price level the setpoint sweep is priced at: ``kwh_price`` (the
    grid view's recent kWh price), else the price feed's window mean.

    The sweep ranks candidates by cost, and ranking needs a positive
    price level: a negative mean flips every ``cost_day`` negative and
    min-cost then crowns the candidate using the MOST energy. The
    sweep is a relative comparison, so on a worthless-energy day a
    floored positive level keeps the ranking meaningful — better than
    the advisor entity vanishing, which would look like a bug.
    """
    level = kwh_price or float(np.mean([p.get("total", 0.0) for p in prices]))
    return level if level > 1e-6 else max(abs(level), 0.1)


def _solve_band(draw: draw_range.DrawRange, hub: ThermalParameters, config: Any) -> draw_range.SolveBand:
    """This moment's ``draw_range.solve_band`` from the hub and the store;
    the learned floor applies where the plan's levels are clamped to the band."""
    return draw_range.solve_band(
        draw, hub, probe_install(config), dt_util.now().timestamp(),
        applies_floor=levels_clamped(config),
    )


def _band_fields(band: draw_range.SolveBand) -> dict[str, float]:
    """The solve copy's power range under ``band``; none where both ends are
    configured, so such a band leaves the copy the hub's figures byte for byte."""
    if band.source == "configured" and band.min_source == "configured":
        return {}
    return {"max_electrical_power": band.max_kw, "min_electrical_power": band.min_kw}


def _record_manual_release(
    result: "OptimizationResult", override: "ManualOverride | None"
) -> None:
    """Fold the solve's safety releases onto the override it pinned (#1754).

    ``override`` is the one this solve's pins were built from, captured
    before the await and passed by identity; reading the live
    ``self._manual_override`` here let a mid-solve swap inherit them.
    """
    if override is None:
        return
    override.released_space = [
        {"step": i, "reason": "safety"} for i in result.manual_released_space
    ]
    override.released_dhw = [
        {"step": i, "reason": "safety"} for i in result.manual_released_dhw
    ]


def _whatif_banded(state: Any) -> bool:
    """Whether the card's what-if plans with the away setback (R9-UX-5).

    True only while away is in force and recovery has not started, which is
    when the live solve lowers the floor. Otherwise the flag is false and
    the what-if prices the configured band, as it does with no setback.
    """
    return bool(state.active and not state.recovery_active)


def _fold_away(state: away_mode.AwayState, data: Mapping[str, object]) -> AwayFold:
    """The away view, and the floor the plan solved against while away.

    ``min_temperature`` in ``data`` is the configured floor. During a setback
    the solve holds the lower of that and the away target; this publishes
    that floor and names the configured one beside it. With no setback the
    view is the away dict alone, so the payload keeps the key it had.
    """
    view = cast(AwayFold, state.as_dict())
    if not view.get("away_active") or view.get("away_recovery_active"):
        return view
    configured = data.get("min_temperature")
    target = view.get("away_target_temperature")
    if not isinstance(configured, (int, float)) or not isinstance(target, (int, float)):
        return view
    floor = min(float(configured), float(target))
    if floor == float(configured):
        return view
    return {
        **state.as_dict(),
        "min_temperature": floor,
        "configured_min_temperature": float(configured),
    }


def _plan_settings_view(opt: OptimizationConfig) -> PlanSettingsView:
    """The comfort schedule and horizon the plan was actually made against.

    The card's what-if editor pre-fills from these: an editor that started
    from defaults would silently propose a change the user never made. The
    plan sensors publish the horizon, which they read here and nothing wrote
    until R9 D14-s1-02, so every plan claimed 24 h.
    """
    return {
        "comfort_temp_day": opt.comfort_temp_day,
        "comfort_temp_night": opt.comfort_temp_night,
        "day_start_hour": opt.day_start_hour,
        "day_end_hour": opt.day_end_hour,
        "horizon_hours": opt.horizon_hours,
        "min_temperature": opt.min_temp,
        "max_temperature": opt.max_temp,
    }


def _open_loop_plan_value(
    result: OptimizationResult | None, trajectory_attr: str, now: datetime
) -> float | None:
    """The previous plan's own prediction for ``now``, or ``None``.

    Open-loop propagation (R9 D12-s1-01): a plant-state field whose probe is
    omitted must not reach the solver as a never-advanced constant, so the
    cycle seeds it from the previous plan's ``trajectory_attr`` at the step
    covering ``now``. Instants, not wall clocks — the step search is the one
    ``get_current_action`` uses, so a DST transition cannot shift it (R9
    D14-s4-01). No plan, no trajectory or a plan that starts more than a step
    after ``now`` says nothing, and a probe reading always wins over this.
    """
    if result is None:
        return None
    trajectory = getattr(result, trajectory_attr, None) or []
    timestamps = result.timestamps or []
    if not trajectory or not timestamps:
        return None
    now_s = now.timestamp()
    starts = [ts.timestamp() for ts in timestamps]
    if now_s < starts[0]:
        return float(trajectory[0]) if starts[0] - now_s <= 900.0 else None
    # The step covering ``now``; past the plan's last step the plan says
    # nothing (#2229: it seeded a 47 h old prediction as the tank's state).
    index = covering_index(starts, now_s, FORECAST_STEP.total_seconds())
    return None if index is None else float(trajectory[index])


def _seed_store(
    reading: InputReading,
    result: OptimizationResult | None,
    trajectory_attr: str,
    now: datetime,
) -> float | None:
    """A store's level, one seed path for each (R10-BUFFER-OPENLOOP): the probe, else the plan's own."""
    return reading.value if reading.ok else _open_loop_plan_value(result, trajectory_attr, now)


def combi_tank_seed(
    buffer: InputReading,
    dhw: InputReading,
    result: OptimizationResult | None,
    now: datetime,
) -> float | None:
    """The combi store's one level (#3225): a measured tank before any plan.

    One node, so one seed for both fields: the buffer probe, else the hot water
    probe (the same water), else the previous plan's buffer trajectory, which
    equals its DHW trajectory in combi.
    """
    return buffer.value if buffer.ok else _seed_store(dhw, result, "buffer_temp_trajectory", now)


def tank_levels(
    combi: bool,
    dhw: InputReading,
    buffer: InputReading,
    result: OptimizationResult | None,
    now: datetime,
) -> tuple[float | None, float | None]:
    """This cycle's (hot water, buffer) levels; ``None`` leaves a field as it is.

    A combi store is one node, so both carry its one level (carry 6: a measured
    tank wherever either probe reads it); otherwise each tank seeds alone.
    """
    if combi:
        level = combi_tank_seed(buffer, dhw, result, now)
        return level, level
    return (
        _seed_store(dhw, result, "dhw_temp_trajectory", now),
        _seed_store(buffer, result, "buffer_temp_trajectory", now),
    )


def house_level(indoor: InputReading, readings: Sequence[rooms.RoomReading], result: OptimizationResult | None,
                two_zone: bool, now: datetime, held_c: float) -> float:
    """The indoor reading, else ``rooms.house_c`` over the plan's trajectory of the sensor, else ``held_c``."""
    if indoor.ok and indoor.value is not None:
        return indoor.value
    planned_c = _open_loop_plan_value(result, "upper_temp_trajectory" if two_zone else "room_temp_trajectory", now)
    return rooms.house_c(readings, two_zone, held_c if planned_c is None else planned_c)


def _diagnose_payload(coord: "HeatPumpOptimizerCoordinator") -> tuple[Any, ...]:
    """Picklable diagnose args; the coordinator itself is not picklable."""
    record = coord._last_interval_record
    if record is None:
        return None, None
    return record, copy.deepcopy(coord._thermal_params)


def _store_diagnosis(coord: "HeatPumpOptimizerCoordinator", report: DiagnosisReport | None) -> None:
    if report is not None:
        coord._last_diagnosis = report


def _sim_coldest(plan: OptimizationResult) -> float | None:
    """Lowest temperature the plan actually reaches, in either zone."""
    series = [
        s
        for s in (
            plan.upper_temp_trajectory,
            plan.lower_temp_trajectory,
            plan.room_temp_trajectory,
        )
        if s
    ]
    return round(min(min(s) for s in series), 2) if series else None


def _sim_dhw_low(plan: OptimizationResult) -> float | None:
    if not plan.dhw_temp_trajectory:
        return None
    return round(float(min(plan.dhw_temp_trajectory)), 2)


@dataclass(frozen=True)
class CoordinatorContext:
    """The five hubs (#377 S0), immutable: a change is published whole by
    rebinding the coordinator's ``_ctx`` to a new context, never by an edit,
    so a holder of the old one keeps a consistent view. ``_current_action``
    stays mutable.
    """

    _config: EntryConfig
    _thermal_params: ThermalParameters
    hass: HomeAssistant
    _current_state: ThermalState
    _opt_config: OptimizationConfig

    def publish(self, coord: Any, state: ThermalState | None = None, /, **fields: Any) -> None:
        """Publish ``state`` (else this live state) with ``fields`` on ``coord``, whole."""
        new = replace(self._current_state if state is None else state, **fields)
        coord._ctx = replace(self, _current_state=new)

    def publish_config(self, coord: Any, /, **fields: Any) -> None:
        """Publish ``fields`` on ``coord`` in a new optimization config, whole (ADR-003).

        D7-s2-03: the target and comfort-weight writers edited the shared
        config in place, so every context published since setup saw the edit.
        """
        coord._ctx = replace(self, _opt_config=replace(self._opt_config, **fields))


@dataclass(frozen=True)
class CoordinatorDiagnostics:
    """The collaborator view ``diagnostics.py`` publishes about this instance.

    The live counters a bug report needs and the learners' own summaries,
    read here -- inside the class -- so ``diagnostics.py`` names no private
    member (#1739). Fields default ``None`` where the value has no meaning
    yet; a member that cannot be read at all reports the same way.
    """

    tibber_outage_cycles: int | None = None
    tibber_reauth_started: bool | None = None
    solve_failures: int | None = None
    mode: str | None = None
    cop_scale: float | None = None
    cop_samples: int | None = None
    house_heat_loss_scale: float | None = None
    learner_summaries: Mapping[str, Any] = field(default_factory=dict)

    LEARNERS = ("_accuracy", "_comfort_learner", "_curve_learner", "_price_model")

    @classmethod
    def of(cls, coord: Any, mode: str | None = None) -> "CoordinatorDiagnostics":
        """Read ``coord``'s live counters and learner summaries, with the ``mode`` it hands, into a view.

        Lives beside the fields it fills, so a member diagnostics needs and
        a field here go stale together, not apart. A learner whose
        ``summary()`` raises reports ``"summary unavailable"``, as the
        per-field fallback in ``diagnostics.py`` did before the view.
        """
        summaries: dict[str, Any] = {}
        for name in cls.LEARNERS:
            obj = getattr(coord, name, None)
            summary = getattr(obj, "summary", None)
            if not callable(summary):
                continue
            try:
                summaries[name.lstrip("_")] = summary()
            except Exception:  # noqa: BLE001 -- diagnostics never breaks
                _LOGGER.debug("%s summary unavailable", name, exc_info=True)
                summaries[name.lstrip("_")] = "summary unavailable"
        return cls(
            tibber_outage_cycles=getattr(coord, "_tibber_outage_cycles", None),
            tibber_reauth_started=getattr(coord, "_tibber_reauth_started", None),
            solve_failures=getattr(coord, "_solve_failures", None),
            mode=mode,
            cop_scale=getattr(coord, "_cop_scale", None),
            cop_samples=getattr(coord, "_cop_samples", None),
            house_heat_loss_scale=getattr(coord, "_house_heat_loss_scale", None),
            learner_summaries=summaries,
        )


def _ctx_of(coord: Any) -> CoordinatorContext:
    """The five hubs of ``coord``, typed: ``coord`` itself where it has no ``_ctx``.

    A duck-typed harness without ``_ctx`` still resolves (see ``_hub``), and a
    read through the result is checked, which ``getattr(self, "_ctx", self)``
    (``Any``) never was.
    """
    ctx: CoordinatorContext = getattr(coord, "_ctx", coord)
    return ctx


#: Service parameter name -> thermal parameter attribute: a plain assignment
#: in the call's one snapshot. A consequence beyond it is the call's own.
_THERMAL_PARAM_FIELDS = {
    "house_heat_loss_coefficient": "heat_loss_coefficient",
    "house_thermal_mass": "room_thermal_mass",
    "slab_thermal_mass": "slab_thermal_mass",
    "slab_heat_transfer": "slab_heat_transfer",
    "heat_pump_cop_nominal": "cop_nominal",
    "upper_floor_thermal_mass": "upper_floor_thermal_mass",
    "lower_floor_thermal_mass": "lower_floor_thermal_mass",
    "inter_zone_heat_transfer": "inter_zone_transfer",
    "radiator_power_fraction": "radiator_power_fraction",
    "window_area": "window_area",
    "solar_heat_gain_coefficient": "solar_heat_gain_coefficient",
    "dhw_tank_volume": "dhw_tank_volume",
    "dhw_setpoint": "dhw_setpoint",
    "dhw_min_temperature": "dhw_min_temp",
    "dhw_daily_consumption": "dhw_daily_consumption",
    "ecl110_pid_time_constant_hours": "ecl110_pid_time_constant_hours",
    "wind_sensitivity_factor": "wind_sensitivity",
    "rain_heat_loss_multiplier": "rain_heat_loss_multiplier",
    "ecl110_displace_min": "ecl110_displace_min",
    "ecl110_displace_max": "ecl110_displace_max",
}
#: Service keys converted on the way in: (key, attribute, conversion).
_THERMAL_PARAM_CONVERSIONS = (
    (CONF_DHW_SCHEDULE_ENABLED, "dhw_schedule_enabled", bool),
    (CONF_DHW_IDLE_MIN_TEMP, "dhw_idle_min_temp", float),
    (CONF_DHW_LEGIONELLA_ENABLED, "dhw_legionella_enabled", bool),
    (CONF_DHW_LEGIONELLA_TEMP, "dhw_legionella_temp", float),
    (CONF_DHW_LEGIONELLA_INTERVAL_DAYS, "dhw_legionella_interval_days", float),
)


def _thermal_param_changes(params: Mapping[str, Any]) -> dict[str, Any]:
    """The parameter fields a ``set_thermal_parameters`` call assigns, by attribute.

    An invalid window spec is ignored rather than clearing the schedule.
    """
    changes = {attr: params[name] for name, attr in _THERMAL_PARAM_FIELDS.items() if name in params}
    changes.update((attr, convert(params[key])) for key, attr, convert in _THERMAL_PARAM_CONVERSIONS
                   if key in params)
    if CONF_DHW_WINDOWS in params:
        try:
            # One parse gives both views (#3), which can never disagree.
            changes["dhw_windows"] = parse_windows(params[CONF_DHW_WINDOWS])
            changes["dhw_weekly_windows"] = parse_weekly_windows(params[CONF_DHW_WINDOWS])
        except DHWWindowError as err:
            _LOGGER.warning("Ignoring invalid DHW demand windows: %s", err)
    return changes


def _publish_params(coord: Any, /, **fields: Any) -> None:
    """The one writer of ``coord``'s thermal parameters: a new snapshot, never an edit.

    D7-s1-82: a solve's record or a learner mid-await keeps the snapshot it
    read, and ``replace`` re-runs the divisor floor. Published through the
    ``_hub`` facade, which reads the context it replaces at the write --
    never one bound before an await, which would republish that context's
    stale hubs -- and serves a harness with no context alike. The live model
    is the snapshot's one subscriber; every other reader reads the context.
    """
    params = replace(coord._thermal_params, **fields)
    coord._thermal_params = params  # the ``_hub`` facade rebinds the context
    coord._thermal_model.params = params


def _with_quiet_keys(config: EntryConfig, params: Mapping[str, Any]) -> EntryConfig:
    """``config`` with a parameter write's quiet keys folded in (#1910, #1745).

    The configuration is frozen, so the fold lands on a copy and a new parse
    replaces it: the next solve composes from the new windows at once, and
    the options write that persists them then equals the configuration the
    coordinator holds, so the update listener skips the reload (main's live
    apply). Unrelated keys pass through untouched.
    """
    folded = dict(config)
    quiet_windows.apply_config_keys(folded, params)
    return EntryConfig.from_mapping(folded)


def _hub(name: str) -> property:
    """Facade for a hub: a write publishes a new context, never an edit of
    the old one. Tests that ``object.__new__`` a coordinator and duck-typed
    harnesses without ``_ctx`` still resolve."""

    def get(self: Any, n: str = name) -> Any:
        ctx = self.__dict__.get("_ctx")
        if ctx is not None:
            return getattr(ctx, n)
        return self.__dict__[n]

    def set(self: Any, value: Any, n: str = name) -> None:
        ctx = self.__dict__.get("_ctx")
        if ctx is not None:
            self.__dict__["_ctx"] = replace(ctx, **{n: value})
            return
        self.__dict__[n] = value

    return property(get, set)


def _view(name: str) -> property:
    """A read-only public name for a member the entity platforms read.

    The surfaces used to reach the private member itself (#1739), so a rename
    broke an entity only where a test happened to drive it. A view breaks at
    the class instead, and has no setter: what a surface reads it cannot
    write. It resolves through ``getattr``, so a hub resolves through its
    facade and an instance-level patch of the member is still what is read.
    """
    return property(attrgetter(name))


def _grid_fee_entity_value(hass: HomeAssistant, config: Mapping[str, Any]) -> float | None:
    """The live fee entity's value per kWh, in its own unit (#1513)."""
    return _entity_price(hass, EntryConfig.from_mapping(config).grid_fee_entity)


def _entity_price(hass: HomeAssistant, entity_id: Any) -> float | None:
    """A price entity's state in major currency per kWh, or ``None``."""
    state = hass.states.get(entity_id) if entity_id else None
    return None if state is None else price_per_kwh(state.state, state_unit(state))


def _audit_price_units(hass: HomeAssistant, config: Mapping[str, Any]) -> None:
    """Name a price unit the reader cannot parse, once per slot (#1513).

    The reader keeps that entity's raw number, as every install did before
    the unit was read, so the plan is exactly as wrong as it always was --
    but no longer silently. The notice clears when the unit parses, or the
    slot is emptied.
    """
    cfg = EntryConfig.from_mapping(config)
    for slot, entity_id in (
        ("price", cfg.price_entity),
        ("export", cfg.pv_export_price_entity),
        ("grid_fee", cfg.grid_fee_entity),
    ):
        state = hass.states.get(entity_id) if entity_id else None
        unit = state_unit(state)
        if state is None or normalize_price_per_kwh(1.0, unit) is not None:
            ir.async_delete_issue(hass, DOMAIN, f"price_unit_{slot}")
            continue
        _create_issue(
            hass,
            DOMAIN,
            f"price_unit_{slot}",
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="price_unit_unrecognised",
            translation_placeholders={"entity": str(entity_id), "unit": str(unit)},
        )
    # #1657: the feed denominates every money figure, and the sensors say so
    # (``unit_of_measurement`` and the ``currency`` attribute), but the money
    # fields in the options dialog are labelled in the instance currency.
    # Name the disagreement.
    declared = feed_currency(hass, price_feed(cfg))
    if declared is None or declared == resolve_currency(hass):
        ir.async_delete_issue(hass, DOMAIN, "price_currency")
        return
    _create_issue(
        hass,
        DOMAIN,
        "price_currency",
        is_fixable=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key="price_currency_mismatch",
        translation_placeholders={
            "entity": str(price_feed(config)),
            "feed": declared,
            "configured": resolve_currency(hass),
        },
    )


def _dhw_inlet_c(hass: HomeAssistant, entity_id: Any) -> float | None:
    """The live DHW inlet probe in degC, in its own unit (#1513), or ``None``.

    An inlet probe is slow-moving, so a generous day-scale limit -- but a
    probe frozen since last winter would otherwise pin the inlet at winter
    cold forever. Stale or implausible degrades to the seasonal model, which
    is the configured no-sensor behaviour.
    """
    state = hass.states.get(entity_id) if entity_id else None
    age = age_of(state, dt_util.utcnow()) if state is not None else None
    if state is None or age is None or age > timedelta(minutes=DHW_INLET_MAX_AGE_MINUTES):
        return None
    value = temperature_c(state.state, state_unit(state))
    return value if value is not None and -5.0 <= value <= 35.0 else None


def _live_sensor_fields(hass: HomeAssistant, config: EntryConfig, params: ThermalParameters, now: datetime) -> dict[str, Any]:
    """The model's live-sensor corrections, each falling back to its configured value, never a guess.

    The inlet probe wins over the seasonal model (amplitude zero: the configured mean); the
    buffer-room probe, read under the staleness rules, over ``None`` (``buffer_room_temp``'s tank room).
    """
    inlet = _dhw_inlet_c(hass, config.dhw_inlet_entity)
    room = entry_reader(hass, config, now=dt_util.utcnow).read(CONF_BUFFER_ROOM_TEMP_ENTITY)
    return {"dhw_inlet_current": params.seasonal_inlet_temp(now.timetuple().tm_yday) if inlet is None else inlet,
            "buffer_room_current": room.value if room.ok else None}


def _unit_scale_of(state: Any, attribute: str, table: dict[Any, float]) -> float:
    """Factor converting a weather entity's ``attribute`` unit to the model's.

    Home Assistant converts a weather entity's forecast into whichever units
    the user has configured and reports each on the entity (``wind_speed_unit``,
    ``precipitation_unit``). An unrecognised or absent unit falls back to 1.0,
    the Home Assistant metric default.
    """
    unit: Any = (getattr(state, "attributes", None) or {}).get(attribute)
    scale = table.get(unit)
    if scale is None:
        if unit:
            _LOGGER.debug("Unknown %s %r; assuming the metric default", attribute, unit)
        return 1.0
    return scale


def _wind_speed_scale_of(state: Any) -> float:
    """Factor converting a weather entity's wind unit into m/s."""
    return _unit_scale_of(state, "wind_speed_unit", _WIND_UNIT_TO_MS)


def _forecast_in_model_units(state: Any, forecast: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Forecast rows in degC, m/s and mm, by the weather entity's own units (#1513).

    Home Assistant hands a weather entity's forecast over in the entity's
    display units -- degF, mph and inches on a US-customary instance. Converting
    once, where the rows are stored, gives every reader the model's units:
    the horizon arrays, ``forecast_outdoor_now`` and ``_current_weather``,
    whose wind the learners read and which used to see the display unit. A
    degC, m/s and mm entity returns the rows untouched, and a temperature
    that will not parse is kept, so the consumers' own fallbacks still apply.
    Humidity (%) and irradiance (W/m2) carry no unit attribute to honour, and
    pressure, visibility and the other forecast fields are read by nothing.
    """
    unit = (getattr(state, "attributes", None) or {}).get("temperature_unit")
    to_c = TEMPERATURE_UNIT_TO_C.get(str(unit).strip(), (0.0, 1.0)) != (0.0, 1.0)
    wind = _wind_speed_scale_of(state)
    rain = _unit_scale_of(state, "precipitation_unit", _PRECIPITATION_UNIT_TO_MM)
    if not to_c and wind == 1.0 and rain == 1.0:
        return forecast
    rows: list[dict[str, Any]] = []
    for entry in forecast:
        row = dict(entry)
        value = temperature_c(entry.get("temperature"), unit) if to_c else None
        if value is not None:
            row["temperature"] = value
        if wind != 1.0:  # every reader takes a missing wind as 0.0 anyway
            row["wind_speed"] = finite_float(entry.get("wind_speed"), 0.0) * wind
        if rain != 1.0:  # and a missing precipitation as 0.0
            row["precipitation"] = finite_float(entry.get("precipitation"), 0.0) * rain
        rows.append(row)
    return rows


#: The physical window of each numeric forecast field, in the model units
#: ``_forecast_in_model_units`` leaves them in. The weather feed is live
#: external input (round-9 class N-plausibility, D1-s2-02): a finite but
#: absurd row -- ``1e308`` degrees, a negative wind -- reached the solve
#: unbounded and failed plans. The temperature window is the same one the
#: inputs module holds the outdoor *entity* to, so the boundary a forecast
#: row crosses is the boundary a current-conditions reading crosses; a value
#: outside its window is dropped to ``None`` and the consumer's own fallback
#: applies, exactly as for a value that will not parse.
_FORECAST_FIELD_RANGE: Final[dict[str, tuple[float, float]]] = {
    "temperature": OUTDOOR_AIR_RANGE_C,
    "wind_speed": (0.0, 100.0),
    "precipitation": (0.0, 1000.0),
    "humidity": (0.0, 100.0),
    "solar_irradiance": (0.0, 2000.0),
    "native_solar_irradiance": (0.0, 2000.0),
}


def _plausible_forecast_rows(forecast: Any) -> list[dict[str, Any]]:
    """The forecast's dict rows with every out-of-window field value dropped.

    A row that is not a dict -- the string, number, list or ``None`` a broken
    integration or a hostile feed puts among the rows -- is dropped whole:
    every reader of a stored row calls ``.get`` on it, so one such row raised
    on this cycle and, read as entry 0 by the humidity reader on the next,
    wedged every later cycle too. A numeric field outside its window in
    :data:`_FORECAST_FIELD_RANGE` becomes ``None``: the parse consumers'
    fallbacks (a missing temperature is 5.0 C, wind and rain 0.0) already
    exist and stay the reader's own.
    """
    if not isinstance(forecast, list):
        return []
    rows: list[dict[str, Any]] = []
    for entry in forecast:
        if not isinstance(entry, dict):
            continue  # raised on this cycle and wedged the next (D1-s2-02)
        for key, (lo, hi) in _FORECAST_FIELD_RANGE.items():
            raw = entry.get(key)
            if raw is None or isinstance(raw, bool):
                continue
            try:
                value = float(raw)
            except (TypeError, ValueError, OverflowError):
                continue  # a non-numeric field is the parse consumer's problem
            if not math.isfinite(value) or not lo <= value <= hi:
                entry[key] = None
        rows.append(entry)
    return rows


def _aware_instant_iso(values: list[Any]) -> list[str]:
    """The stored-instant rule over a list of leaves: aware ISO strings.

    A naive leaf is read in the loader's zone (Home Assistant's, where the
    coordinator runs), garbage drops, and only the last 20 are kept -- the
    same cap the writer holds. No naive instant is held live, so no consumer
    diff can raise on one (round-9 P1-rca2).
    """
    out: list[str] = []
    for value in values[-20:]:
        when = stored_instant(value, dt_util.DEFAULT_TIME_ZONE)
        if when is not None:
            out.append(when.isoformat())
    return out


async def _stored_fuse_advisor(
    store: QuarantiningStore[dict[str, Any]],
) -> tuple[FuseAdvisor, datetime | None] | None:
    """(advisor, stamp) from the ledger store; ``None`` when it holds neither.

    The stamp loads through the stored-instant rule (F3.1), aware or dropped,
    so the weekly age check never subtracts a naive stamp off an aware now;
    the subtraction itself runs through as_utc on both sides (#1299), so a
    naive stamp kept naive under an unconfigured zone cannot raise either
    (round-9 D14-s1-01). ``None`` -- absent data -- displaces nothing live.
    """
    try:
        stored = await store.async_load() or {}
        if not admitted("ledger", {"fuse_advisor": stored["fuse_advisor"]}):
            return None  # outside its writer's domain (F9.3): absent, not installed
        advisor: FuseAdvisor = stored["fuse_advisor"]
        return {**advisor}, stored_instant(
            stored["fuse_advisor_at"], dt_util.DEFAULT_TIME_ZONE
        )
    except Exception:  # noqa: BLE001
        _LOGGER.debug("Stored fuse advice unreadable; not restored", exc_info=True)
        return None


def _fabricated_forecast(state: Any) -> list[dict[str, Any]]:
    """48 constant hourly rows from a weather entity's current attributes.

    What a failed first fetch plans on, converted like a fetched forecast
    (#1513): the temperature in degC, 5.0 when it will not parse, and the
    wind in m/s. The wind used to be scaled here and again in
    ``_forecast_arrays``, so a km/h entity was planned at 1/3.6 of it.

    Windowed like a fetched forecast too (round-9 D1-s2-02): these rows are
    built from a live entity's attributes, the same class of input, so an
    absurd one drops to ``None`` here and takes the fallback below -- 5.0 C
    for the temperature, the consumers' 0.0 for the wind -- instead of
    reaching the solve.
    """
    attrs = getattr(state, "attributes", None) or {}
    start = dt_util.now()
    rows = _plausible_forecast_rows(_forecast_in_model_units(state, [
        {
            "datetime": (start + timedelta(hours=i)).isoformat(),
            "temperature": temperature_c(attrs.get("temperature"), None),
            "wind_speed": attrs.get("wind_speed"),
            "precipitation": 0.0,
        }
        for i in range(48)
    ]))
    return [r if r["temperature"] is not None else {**r, "temperature": 5.0} for r in rows]


def _liquid_fraction(
    precip_array: np.ndarray, snow_array: np.ndarray
) -> np.ndarray:
    """#30's split: what share of each step's precipitation is rain.

    Open-Meteo's ``precipitation`` already includes the snowfall's
    water equivalent (cm × 1/0.7 mm), so subtracting it leaves the
    liquid share; the clip absorbs cross-source disagreement (entity
    rain vs Open-Meteo snow) and a dry step is defined as fully
    liquid so it multiplies to zero either way.
    """
    snow_water = np.asarray(snow_array, dtype=float) / SNOW_CM_PER_MM_WATER
    precip = np.asarray(precip_array, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(
            precip > 1e-9,
            np.clip((precip - snow_water) / precip, 0.0, 1.0),
            1.0,
        )

def _apply_result_payload(
    data: Payload,
    result: OptimizationResult,
    current_action: CurrentAction,
    plan_views: PlanViews,
) -> None:
    """The solved half of the entity payload, merged into ``data``.

    Split out of ``_build_data_dict`` so the assembler stays a facade over
    the subsystem views; every key here is read off ``result`` or off one
    of the coordinator values passed in. A row carries floor temperatures
    only when the plan has floors: ``zone_trajectories`` on the model's
    ``two_zone_enabled`` the thermal view put in ``data`` (R11-LATE-P2-ZONE-GATE).
    """
    n_steps = len(result.timestamps)
    zones = result.zone_trajectories(bool(data.get("two_zone_enabled")))
    upper_temps = zones[0][1:] if zones is not None else [None] * n_steps
    lower_temps = zones[1][1:] if zones is not None else [None] * n_steps
    # DHW schedule data
    dhw_schedule: list[DhwScheduleStep] = []
    if result.dhw_power_schedule:
        for ts, dp, dt_val in zip(
            result.timestamps,
            result.dhw_power_schedule,
            result.dhw_temp_trajectory[1:] if result.dhw_temp_trajectory else [0.0] * len(result.timestamps),
        ):
            dhw_schedule.append({
                "time": ts.isoformat(),
                "dhw_power": round(dp, 2),
                "dhw_temp": round(dt_val, 1),
            })

    data.update(
        {
            "predicted_cost": result.predicted_cost,
            "baseline_cost": result.baseline_cost,
            "predicted_savings": result.predicted_savings,
            "savings_percentage": result.savings_percentage,
            "deferred_energy_cost": result.deferred_energy_cost,
            "optimization_status": result.status,
            "solve_time_ms": result.solve_time_ms,
            "dhw_heating_cost": result.dhw_heating_cost,
            "dhw_heating_active": current_action.get("dhw_heating_active", False),
            "dhw_schedule": dhw_schedule,
            # Predictive info. Numpy scalars are converted to plain
            # Python types because these values end up in entity
            # attributes, which Home Assistant must serialize.
            "predictive_info": _plain_types(result.predictive_info),
            # Grid-cost and provenance figures (items 7, 8, 10, 9)
            "projected_peak_kw": result.projected_peak_kw,
            "projected_peak_cost": result.peak_cost,
            "compressor_starts": result.compressor_starts,
            "pv_self_consumed_kwh": result.pv_self_consumed_kwh,
            "plan_price_known": result.price_known,
            "space_plan": plan_views["space_plan"],
            "dhw_plan": plan_views["dhw_plan"],
            "schedule": [
                {
                    "time": ts.isoformat(),
                    "power": p,
                    "dhw_power": result.dhw_power_schedule[idx] if result.dhw_power_schedule and idx < len(result.dhw_power_schedule) else 0.0,
                    "setpoint": s,
                    "price": pr,
                    "room_temp": rt,
                    "upper_temp": ut,
                    "lower_temp": lt,
                    "solar_gain": sg,
                    "displace": (
                        result.displace_schedule[idx]
                        if result.displace_schedule and idx < len(result.displace_schedule)
                        else 0.0
                    ),
                    "heat_pump_on": plan_step_runs(result, idx),
                }
                for idx, (ts, p, s, pr, rt, ut, lt, sg) in enumerate(zip(
                    result.timestamps,
                    result.power_schedule,
                    result.optimal_setpoints,
                    result.prices,
                    result.room_temp_trajectory[1:],
                    upper_temps,
                    lower_temps,
                    result.solar_gain_trajectory or [0.0] * n_steps,
                ))
            ],
        }
    )
    # The why-now drivers of the step the action came from; absent when the
    # action carries none, which the card reads as "no data".
    if "why_now" in current_action:
        data["why_now"] = current_action["why_now"]


def _apply_unsolved_payload(data: Payload) -> None:
    """The not-run half: every solved key present and inert.

    The payload keys are frozen, so a solve that never ran publishes the
    same key set rather than a shorter one — an entity reading ``data``
    never has to test for a missing key.
    """
    data.update(
        {
            "predicted_cost": None,
            "baseline_cost": None,
            "predicted_savings": None,
            "savings_percentage": None,
            "deferred_energy_cost": None,
            "optimization_status": "not_run",
            "solve_time_ms": 0,
            "dhw_heating_cost": 0.0,
            "dhw_heating_active": False,
            "dhw_schedule": [],
            "predictive_info": {},
            "schedule": [],
            "space_plan": {},
            "dhw_plan": {},
            "projected_peak_kw": 0.0,
            "projected_peak_cost": 0.0,
            "compressor_starts": 0,
            "pv_self_consumed_kwh": 0.0,
            "plan_price_known": [],
        }
    )


def _effective_house_heat_loss(
    params: ThermalParameters, scale: float
) -> float:
    """Configured heat loss coefficient after the learned correction, kW/°C."""
    return round(params.house_heat_loss_base * scale, 4)


def _watched_cop_buckets(baseline: Mapping[Any, Any]) -> int:
    """COP baseline buckets with enough samples for the health watch (#12).

    The machine grade and the learning view's ``cop_health`` count the same
    buckets through this, so the Health tab and the score agree on whether
    the watch has evidence.
    """
    return sum(
        1
        for entry in baseline.values()
        if np.isfinite(entry[1]) and int(entry[1]) >= COP_BASELINE_MIN_SAMPLES
    )


def _refit_disagrees(advice: Mapping[str, Any], scale: float) -> bool:
    """The drift advisor's heat-loss refit sits outside its own band of ``scale``.

    The refit is the learner's own Newton relation pooled over settled pairs,
    so it attributes a bias to the heat loss; a bias alarm the refit does not
    move the scale for (solar, COP, a sensor) is no reason to doubt the grade.
    """
    refit = advice.get("refit") or {}
    fitted = refit.get("scale")
    if fitted is None:
        return False
    band = float(refit.get("band_percent") or 0.0) / 100.0
    return abs(float(fitted) - scale) > band * scale


def envelope_score(
    params: ThermalParameters,
    samples: int,
    advice: Mapping[str, Any],
    config: Mapping[str, Any],
) -> tuple[float | None, str | None, list[dict[str, Any]]]:
    """The house grade (#65), the code saying why it is None, and its drivers.

    ``presets.house_grade``: the model's own whole-house loss, both zones
    with the learned split -- the one the Health tab publishes (#2239) --
    and the mass the dynamics store, against the configured type and era
    (#2816). The codes, in precedence (#2258):
    nothing to grade; the learner still walking from its prior; a refit
    of settled evidence outside its band of the learned scale.
    """
    # The scale's own writers clamp it; a configured or service-written
    # value does not pass through that clamp, hence the floor.
    scale = max(params.house_heat_loss_scale, 0.1)
    # The loss is rounded to 1e-4 kW/K, so a house with no loss reads 0.0.
    loss = _effective_house_heat_loss(params, scale)
    if loss <= 0.0 or params.envelope_thermal_mass <= 0.0:
        return None, "no_house_model", []
    if not house_loss_converged(samples):
        return None, "heat_loss_learning", []
    if _refit_disagrees(advice, scale):
        return None, "heat_loss_refit_disagrees", []
    grade, drivers = presets.house_grade(params, scale, config)
    return grade, None, drivers


#: Each grade's reference, where its drivers sum to zero (#2816): the house
#: at typical for its type and era, the pump at its own COP history, and
#: driving at buying flat at the day's mean price.
SCORE_REFERENCE: dict[str, float] = {
    "envelope": 50.0, "machine": 100.0, "operation": driving_grade.REFERENCE}


def machine_score(
    baseline: Mapping[Any, Any], cusum_stat: float, measurable: bool
) -> tuple[float | None, str | None, list[dict[str, Any]]]:
    """The heat pump grade (#65), the code saying why it is None, and its drivers.

    100 while the COP watch (#12) accumulates no shortfall; the grade falls
    as the Cusum climbs toward its alarm. No watched bucket is no evidence;
    ``measurable`` False (``InstallCapability.cop_measured``) is no grade ever,
    said so rather than as evidence still to come.
    Its one driver, ``cop_shortfall``, is the grade's distance below 100,
    the pump matching its own COP history (``SCORE_REFERENCE``).
    """
    if not measurable:
        return None, "cop_unmeasurable", []
    if not _watched_cop_buckets(baseline):
        return None, "cop_watch_learning", []
    grade = (1.0 - float(np.clip(cusum_stat / COP_HEALTH_THRESHOLD, 0.0, 1.0))) * 100.0
    return grade, None, [{"code": "cop_shortfall", "points": grade - SCORE_REFERENCE["machine"]}]


def machine_evidence(baseline: Mapping[Any, Any], frozen_refusals: int) -> dict[str, Any]:
    """What the heat pump grade waits on: samples per 3 degC outdoor band.

    Each COP baseline bucket against ``COP_BASELINE_MIN_SAMPLES`` (one bucket
    at it starts the watch, ``_watched_cop_buckets``), most samples first,
    and the intervals a learner freeze refused since start.
    """
    bands = [
        {"outdoor_c": 3 * band, "hot_water": cop_law.hot_water_curve(curve), "samples": int(entry[1])}
        for (band, curve), entry in baseline.items()
        if np.isfinite(entry[1])
    ]
    bands.sort(key=lambda b: (-b["samples"], b["outdoor_c"]))
    return {"required": COP_BASELINE_MIN_SAMPLES, "bands": bands,
            "refused_frozen": int(frozen_refusals)}


def operation_reason(score_day: Mapping[str, Any]) -> str:
    """Why the operation grade is None: a free-price reset, or no day scored yet."""
    free = finite_float(score_day.get("free_streak"), 0.0)
    return "free_price_reset" if free >= SCORE_FREE_SPAN_RESET else "no_scored_day"


def compose_scores(
    envelope: tuple[float | None, str | None, list[dict[str, Any]]],
    machine: tuple[float | None, str | None, list[dict[str, Any]]],
    operation: tuple[float | None, str | None, list[dict[str, Any]]],
    machine_waits_on: dict[str, Any] | None = None,
) -> Scores:
    """#65: envelope, machine and operation on one 0-100 scale, each a (grade, why, drivers).

    Envelope is the house; it stays in the breakdown. Overall is machine and
    operation only -- averaging the house in is how a DHW-only cheap-hour plan
    reads as 5/100. None is no evidence and is never 0: each None carries one
    code in ``reasons`` (#2258), and a grade carries none. Each part's
    drivers ride ``<part>_drivers`` (#2816), signed points summing to the
    grade minus the part's ``SCORE_REFERENCE``, and are empty with no grade;
    a heat pump with none says what it waits on in ``machine_evidence``.
    """
    parts = {"envelope": envelope, "machine": machine, "operation": operation}
    reasons = {key: part[1] for key, part in parts.items() if part[1] is not None}
    available = [part[0] for part in (machine, operation) if part[0] is not None]
    if not available:
        reasons["overall"] = "first_scored_day"
    def drivers(part: tuple[Any, Any, list[dict[str, Any]]]) -> list[dict[str, Any]]:
        return [{"code": d["code"], "points": round(d["points"], 1)} for d in part[2]]

    scores: Scores = {
        "envelope": None if envelope[0] is None else round(envelope[0], 1),
        "machine": None if machine[0] is None else round(machine[0], 1),
        "operation": None if operation[0] is None else round(operation[0], 1),
        "overall": round(float(np.mean(available)), 1) if available else None,
        "reasons": reasons,
        "envelope_drivers": drivers(envelope),
        "machine_drivers": drivers(machine),
        "operation_drivers": drivers(operation),
    }
    if machine[0] is None and machine_waits_on is not None:
        scores["machine_evidence"] = machine_waits_on
    return scores


def _price_entity_state(hass: Any, config: Mapping[str, Any]) -> Any:
    entity_id = EntryConfig.from_mapping(config).price_entity
    if not entity_id:
        return None
    return hass.states.get(entity_id)


def _disinfection_switch(hass: HomeAssistant, config: dict[str, Any]) -> DisinfectionSwitch:
    """The pump's disinfection switch, wired to this Home Assistant (#1067).

    Its writes are ``hass.services.async_call`` and each one is judged by the
    entity's state read immediately before and after it, so the reader is the
    live state machine rather than the cycle's input snapshot.
    """
    return DisinfectionSwitch(
        config,
        hass.services.async_call,
        lambda entity_id: getattr(hass.states.get(entity_id), "state", None),
    )


def _power_windows(coord: Any) -> tuple[list[float], list[float]]:
    """The measured power windows the sensor advisors read (#1460).

    ``(heat_pump_power_series, house_power_series)``. The pump's window is
    one entry per interval `_record_accuracy` settled, from the pump's own
    meter; the house's is the whole-house meter's reading, one per cycle,
    and it is empty on an install with no house meter -- the state the
    sensor-gap advisor's house-power row ranks in, and the honest answer
    rather than the pump's own draw published under the house's name.
    """
    accuracy = getattr(coord, "_accuracy", None)
    tracker = getattr(coord, "_peak_tracker", None)
    pump = (
        [
            float(sample.actual_power_kw)
            for sample in accuracy.samples
            if sample.actual_power_kw is not None
        ]
        if accuracy is not None
        else []
    )
    return pump, list(tracker.house_samples) if tracker is not None else []


def _space_pump_to_drive(coord: Any) -> str | None:
    """The space pump entity to command, or None: none configured, or its writers let go
    (`_space_let_go`, #1449). The VVC is not held: its DHW window schedule cannot go stale."""
    if _space_let_go(coord):
        return None
    entity = getattr(coord, "_ctx", coord)._config.space_circulation_pump_entity
    return str(entity) if entity else None


def _plan_let_go(coord: Any) -> bool:
    """Whether the cycle has stopped actuating: a plan mode whose plan is stale.

    The one let-go predicate: the supply, the space circulation pump, the
    frequency and the valve are all cut from the plan, so all stop being
    written on it, and ``off_restore.async_cycle`` hands them back.
    """
    return coord._mode in (MODE_AUTO, MODE_ECONOMY) and bool(coord._plan_is_stale())


def _space_let_go(coord: Any) -> bool:
    """Whether the space circuit's writers (its pump, the valve, the displace) stop: the plan
    let go, or the pump's mode reads cooling, the user's season (``supply_hold.cycle_pass``)."""
    return _plan_let_go(coord) or pump_arbiter.cooling_mode(coord.arbiter_inputs(), coord._pump_signals) is not None


def _tail_freeze(coord: Any) -> str | None:
    """The early cut-off freeze, then the unmetered-power freeze (#1955).

    A frequency install, a measured-power install and an explicit clamp
    opt-out stay on today's gate. The boost line above this return is
    its own gate and stays the one the ledger pinned. A cut interval never
    ran the commanded power; its reason comes first, in this one function,
    because the slab observer ignores only the unmetered reason and must
    see the cut (live-fix design note A2).
    A held supply write ran other than the plan too (``supply_hold``), and
    so did a pump the frost hold kept on (``frost_hold``).
    """
    if early_cutoff.state_for(coord).interval_cut:
        return early_cutoff.FREEZE_CUT
    return supply_hold.freeze_reason(pump_arbiter.state_for(coord)) or frost_hold.freeze_reason(coord) or learner_unmetered(
        getattr(getattr(coord, "_ctx", coord), "_config", None)
    )


def _freeze_facts(coord: Any) -> learning_freeze.Facts:
    """The cycle's facts for :func:`learning_freeze.reason`, read off ``coord``.

    A reading is unusable only with an entity: a slot never configured reads
    ``not_configured`` with none and must not freeze learning.
    """
    health = coord._input_health
    signals = coord._pump_signals
    away = coord._away_state
    config = getattr(getattr(coord, "_ctx", coord), "_config", None)
    return learning_freeze.Facts(
        external_heat=bool(coord._external_heat_active),
        signals=signals.freeze_reason,
        defrosting=bool(signals.defrosting),
        unusable={} if health is None else {
            key: reading.problem for key, reading in health.readings.items()
            if reading is not None and reading.entity_id and not reading.ok
        },
        ventilation=bool(coord._vent_cusum.tripped),
        boost=boost.FREEZE_REASON if boost.space_learning_frozen(coord) else None,
        tail=_tail_freeze(coord),
        away=bool(away.active),
        away_recovery=bool(away.recovery_active),
        **hybrid_source.freeze_fields(config, hybrid_source.flags_of(coord), cooling=bool(signals.mode.cooling),
                                      reading=(seen := hybrid_source.observed(coord)).reading, interval=seen.interval),
        **room_source.freeze_fields(room_source.states_for(coord), config),
    )


class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
    """Coordinator for Heat Pump Cost Optimizer."""

    config_entry: HeatPumpOptimizerConfigEntry  # the typed entry (D10-s3-02)

    _config = _hub("_config")
    _thermal_params = _hub("_thermal_params")
    _current_state = _hub("_current_state")
    _opt_config = _hub("_opt_config")
    thermal_params = _view("_thermal_params")
    thermal_model = _view("_thermal_model")
    away_state = _view("_away_state")
    mold_floor_series = _view("_mold_floor_series")
    optimization_running = property(lambda self: solve_gate.gate_for(self).solving)
    accuracy = _view("_accuracy")
    measured_cop = _view("_measured_cop")
    solve_failures = _view("_solve_failures")

    def __init__(
        self,
        hass: HomeAssistant,
        entry: HeatPumpOptimizerConfigEntry,
        *,
        skip_first_solve: bool = False,
        reload_handover: Payload | None = None,
    ) -> None:
        """Initialize. ``_init_*`` create state in order; hubs live on ``_ctx``.

        ``skip_first_solve`` and ``reload_handover`` are the setup entry's two
        one-shot writes (#1739): the first refresh must not run the full MPC
        solve inside ``async_setup_entry``, and a plan stashed by an
        in-process reload is handed over here rather than patched on after
        construction -- state arrives initialised, so a
        ``ConfigEntryNotReady`` retry reconstructs cleanly.
        """
        self.entry = entry
        config = EntryConfig.from_mapping({**entry.data, **entry.options})
        # The feed's code where it declares one (#1657), adopted per cycle.
        self.currency = figure_currency(hass, price_feed(config))

        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN, config_entry=entry,
            update_interval=timedelta(
                minutes=config.optimization_interval
            ),
            request_refresh_debouncer=Debouncer(hass, _LOGGER, cooldown=REQUEST_REFRESH_DEFAULT_COOLDOWN, immediate=True, background=True),  # start-up waits on no requested solve
        )

        thermal_params, opt_config = self._init_model(config)
        current_state = ThermalState()
        self.tasks = EntryTasks(hass, entry)
        self._init_runtime_state(skip_first_solve, reload_handover)
        self._ctx = CoordinatorContext(
            config, thermal_params, self.hass, current_state, opt_config)
        self._init_dhw_learning(hass, entry)
        self._init_thermal_learning(hass, entry)
        self._init_measurements()
        self._init_grid(hass, entry)
        self._init_frequency()
        self._init_features(hass, entry)
        self._init_insurance(hass, entry)
        self._init_ecl110()

        # #236: ConfigEntryNotReady runs the entry's unload callbacks and
        # nothing else -- no async_unload_entry, so no async_shutdown -- and
        # the registrations above are already on ``hass``: 1 leak per retry.
        on_unload = getattr(entry, "async_on_unload", None)
        if on_unload is not None:
            on_unload(self._release_failed_setup)
        # Part D: the running signal is heard from construction to release, in
        # every duty mode, by the start counter ``_init_grid`` subscribed.
        running_signal.attach(running_signal.signal_for(self), *running_signal.source(hass, config, lambda: draw_range.meter_on_kw(self._accuracy.draw, self._ctx._thermal_params), lambda kw: (
            self._immersion_active or immersion_over(kw, self._ctx._thermal_params, self._commanded_power()))))

        # Deferred: MQTT may not be up yet, and the stores are on disk.
        # Tracked (D1-02): an untracked task still runs against whatever
        # hass becomes after unload; tracking costs one set entry.
        self.tasks.spawn(self._async_setup_ecl110_state_subscription())
        self.slab_keep = slab_keep.SlabKeep(hass, entry.entry_id)  # #4239; the unload flushes it
        for load in (
            self._dhw_learner.async_load_profile,
            self._dhw_learner.async_load_draws,
            self._legionella.async_load,
            self._async_load_thermal_learning,
            self._async_load_price_model,
            self._async_load_accuracy,
            self._async_load_energy_totals,
            self._async_load_ledger,
            self._async_load_snapshots,
            self._async_setup_peak_guard,
            self._async_setup_defrost_watch,
            self._async_load_manual_plan,
        ):
            self.tasks.spawn(load())
        boost.spawn_restore_session(
            self, self.tasks.spawn, self._adopt_away_override, config, self._entity_state
        )
        scenario_offer.register_backfill_runtime(hass, entry, config, opt_config, self._thermal_model, self.tasks.spawn, self.async_request_refresh)
        away_mode.watch_away_inputs(hass, entry, config, self.async_request_refresh)
        self._input_returns = InputReturnWatch(functools.partial(_track_states, hass), lambda:
            entry.async_create_background_task(hass, self.async_request_refresh(), name=f"{DOMAIN}_refresh"), 60.0 * config.optimization_interval)

    @callback
    def _release_failed_setup(self) -> None:
        """The entry's unload callback: after an unload it finds everything already ended."""
        self._release_registrations()
        self.tasks.end_soon(off_restore.async_close(self.hass, self.entry))

    @callback
    def _release_registrations(self) -> None:
        """Drop every hass-level registration this coordinator holds (#236).

        Idempotent: both the entry's ``async_on_unload`` list and
        ``async_shutdown`` may run it. The latch matters as much as the
        unsubscribes -- a deferred registration task can still be queued when
        setup fails and would otherwise register after this ran -- and it is
        also what every actuation point reads to decline (#237).
        """
        self._entry_released = True
        running_signal.detach(running_signal.signal_for(self))
        # #1755 r1: a released entry drops its worker-fallback latch, so a removed
        # entry cannot hold the shared repair issue or leak a key after it is gone.
        _clear_worker_fallback(self.hass, self.entry.entry_id)
        self._input_returns.release()
        forget_entry(self.hass, self.entry)  # its latches re-warn after a reload; another entry's stay
        for name in ("_unsub_ecl110_state", "_unsub_peak_guard", "_unsub_defrost"):
            unsub = getattr(self, name, None)
            setattr(self, name, None)
            if unsub is not None:
                unsub()

    def _spawn(self, coro: Any) -> Any:
        """Start a store write: awaited at the unload, never cancelled (:mod:`entry_tasks`)."""
        return self.tasks.spawn(coro, save=True)

    def _init_insurance(self, hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
        """The learners' insurance and the drift detectors (v4.0.0 T4a).

        Detection ships default-on because a freeze only stops learning —
        it never moves a plan. Everything that could move one (the comfort
        relaxation, the DHW margin nudge) is gated behind its own flag.
        """
        # #26: an open window shows as a sustained cold CHANGE in the heat-loss
        # replay residual, measured from what it normally reads (#2241).
        self._vent_cusum = Cusum(
            threshold=VENT_CUSUM_THRESHOLD_C,
            drift=VENT_CUSUM_DRIFT_C,
            side=-1,
            clip=VENT_CUSUM_CLIP_C,
            reference_hours=VENT_CUSUM_REFERENCE_HOURS,
        )
        # #11: the immersion element announces itself as measured power
        # beyond what the compressor can draw. 2/2 hysteresis, like every
        # event detector in this integration.
        self._immersion_active: bool = False
        self._immersion_over_count: int = 0
        self._immersion_clear_count: int = 0
        self._immersion_log = EvidenceLog()
        self._immersion_events: list[str] = []
        # #42: the weekly ring of learner snapshots.
        self._snapshot_ring = SnapshotRing()
        self._snapshot_store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
            hass, SNAPSHOT_STORE_VERSION, f"{DOMAIN}_{entry.entry_id}_snapshots"
        )
        self._rollback_done_for_alarm: bool = False
        # The heartbeat must not act before the persisted ring loads, or
        # the first cycle snapshots half-loaded learners into an empty
        # ring and saves that over eight weeks of insurance.
        self._snapshots_loaded: bool = False
        # T4b #30: the roof-snow memory — a decaying accumulator of
        # snowfall and the instant it last crossed "heavy". Weather
        # memory, not learning; persisted so a restart mid-snow does not
        # brighten the roof.
        self._snow_accum_cm: float = 0.0
        self._snow_accum_last: datetime | None = None
        self._last_heavy_snow: datetime | None = None
        # T4b learners (#17 #36 #53 #2), each fully behind its own flag —
        # learning AND application, so a config change never suddenly
        # applies weeks of evidence gathered while nobody was looking.
        #: #17: per-3 °C-bucket upper envelope of delivered thermal kW.
        self._capacity_envelope: dict[int, list[float]] = {}
        #: #36: EWMA regression moments of (modelled Q_solar, implied
        #: residual power) and the scale they currently support.
        self._solar_aperture: dict[str, float] = {
            "n": 0.0, "mx": 0.0, "my": 0.0, "cov": 0.0, "var": 0.0,
            "scale": 1.0,
        }
        #: #53: learned per-hour internal gains, kW; None until first fold.
        self._internal_gains_profile: list[float] | None = None
        #: #2: the standing heat-curve displace bias.
        self._curve_learner = CurveLearner()
        #: #2's evidence: worst (zone − floor) margin seen so far today.
        self._curve_day: str = ""
        self._curve_day_worst: float | None = None

    # -- construction, one concern at a time ---------------------------------

    def _init_model(self, config: EntryConfig) -> tuple[ThermalParameters, OptimizationConfig]:
        """The live thermal model and the configuration; each solve builds its own optimizer."""
        thermal_params = ThermalParameters.from_config(config)
        self._thermal_model = ThermalModel(thermal_params)
        return thermal_params, OptimizationConfig.from_mapping(config)

    def _init_runtime_state(
        self,
        skip_first_solve: bool = False,
        reload_handover: Payload | None = None,
    ) -> None:
        """What the current update cycle is working with.

        ``skip_first_solve`` and ``reload_handover`` arrive from the setup
        entry through the constructor (#1739); everything else starts empty.
        """
        self._mode: str = MODE_AUTO
        # Populated during setup from the manifest so the device registry
        # reports the real integration version.
        self.integration_version: str | None = None
        self._optimization_result: OptimizationResult | None = None
        self._last_optimization: datetime | None = None
        # Consecutive failed solves. A failed solve keeps the last good plan
        # published; this counter is what turns "keeps" into "keeps, and
        # says so" — the staleness flag, the actuation fallback and the
        # repair issue all key off it and off the last success time.
        self._solve_failures: int = 0
        self._next_optimization: datetime | None = None
        self._prices: list[dict[str, Any]] = []
        self._weather_forecast: list[dict[str, Any]] = []
        # Weather staleness (M2): a failed or empty fetch marks the forecast
        # stale from that moment; the payload publishes the age so a plan
        # built on stale weather can say so. None means fresh.
        self._weather_stale_since: datetime | None = None
        self._weather_outage_cycles: int = 0
        self._current_action: CurrentAction = {}
        # Fire-and-forget tasks (store saves, listener registrations), held
        # so shutdown can let them finish instead of orphaning them against
        # a torn-down entry; and the Tibber outage latch (D10-09).
        # The lifecycle seam (#236, #237): one latch for "this entry is gone",
        # and the refresh handle shutdown cancels -- HA cancels an entry's
        # BACKGROUND tasks, and the scheduled refresh may not be one.
        self._entry_released = False
        self._refresh_task: Any = None
        self._tibber_outage_cycles: int = 0
        # One reauth flow per auth outage (D10-08): re-armed on recovery.
        self._tibber_reauth_started: bool = False
        # Solar irradiance and the floor return temperature sensor.
        self._solar_radiation: float = 0.0
        self._floor_return_temp: float | None = None
        self._solar_radiation_forecast: list[float] = []
        self._open_meteo: OpenMeteoSolar | None = None
        # Set by ``async_setup_entry`` -- and by nothing else -- just before the
        # first refresh: that refresh runs inside setup, where a full cold
        # solve stalls the whole instance. Consumed on the next update cycle,
        # so every subsequent refresh (and every direct test call) solves
        # exactly as it always has.
        self._skip_solve_once = skip_first_solve
        # The previous plan, handed over by ``async_unload_entry`` across an
        # in-process reload so the flag-lightened first refresh can republish
        # it instantly, without even a network fetch. Never persisted.
        self._reload_handover = reload_handover

    def _init_dhw_learning(self, hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
        """Hot water: the profile/draw learner, the tank reading and the legionella timer."""
        ctx = getattr(self, "_ctx", self)
        def planned() -> CurrentAction:  # the plan's action, one read for both observers
            return self._current_action or {}
        # DHW state
        self._dhw_temperature: float | None = None
        # W5-G9: the usage profile, day-type profiles, draw statistics and
        # cooling rate live in their own subsystem. It reads the published
        # ThermalParameters, proposes its two fields through their one
        # publisher and observes three coordinator facts through callables;
        # it never holds the coordinator.
        self._dhw_learner = DhwProfileLearner(
            hass,
            entry.entry_id,
            lambda: _ctx_of(self)._thermal_params,
            publish=functools.partial(_publish_params, self),
            frozen=self._learning_frozen,
            heating_active=lambda: bool(planned().get("dhw_heating_active", False)),
            # The live detector, never a solve's copy of it: no solve runs
            # in comfort, boost or off to refresh one (#1736 H4).
            external_heat_active=lambda: bool(self._external_heat_active),
            holidays=lambda now: away_mode.holiday_dates(self.hass, _ctx_of(self)._config.holiday_calendar_entity, now),
        )
        # #193's W5-G10: the disinfection cycle, its ceilings and its three
        # repair notices are their own subsystem. It reads the published
        # parameters and the configuration, observes the planned action
        # through a callable, and never holds the coordinator.
        self._legionella = LegionellaGuard(
            hass,
            entry.entry_id,
            lambda: _ctx_of(self)._thermal_params,
            ctx._config,
            action=lambda: {} if self._mode == MODE_OFF else planned(),  # off writes nothing
            disinfect=_disinfection_switch(hass, ctx._config),
            dhw_blocked=lambda: self._pump_signals.makes_no_dhw,
        )

    def _init_thermal_learning(self, hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
        """House, buffer and COP-health learned state (#193 S5, S8)."""
        ctx = getattr(self, "_ctx", self)
        # Self-learned buffer tank standby cooling, in °C/h at the same
        # reference ΔT as the DHW rate. Only learned when a buffer tank
        # temperature sensor is configured.
        # 0.0 on the parameters means "no rate known yet"; the prior then comes
        # from the tank's own size rather than from a 35 L tank's number.
        self._buffer_cooling_rate: float = float(
            ctx._thermal_params.buffer_cooling_rate
            or default_buffer_cooling_rate(
                ctx._thermal_params.buffer_tank_volume
            )
        )
        self._buffer_cooling_samples: int = 0
        self._last_buffer_temp_sample: float | None = None
        self._last_buffer_sample_time: datetime | None = None
        self._buffer_heating_since_sample: bool = False

        # Self-learned correction to the configured house heat loss
        # coefficients. 1.0 means the configuration is taken at face value.
        self._house_heat_loss_scale: float = float(
            ctx._thermal_params.house_heat_loss_scale
        )
        self._house_heat_loss_samples: int = 0
        self._last_house_sample: ThermalState | None = None
        self._last_house_sample_time: datetime | None = None
        self._lower_floor_loss_ratio: float = DEFAULT_LOWER_FLOOR_LOSS_RATIO
        self._lower_floor_loss_samples: int = 0

        self._thermal_learning_store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
            hass,
            THERMAL_LEARNING_STORE_VERSION,
            f"{DOMAIN}_{entry.entry_id}_thermal_learning",
        )
        # #12: a weeks-scale COP baseline per 3 °C bucket, fed only outside
        # the frost band, and a slow CUSUM on the relative shortfall. Keyed by
        # (bucket, the curve the sample was judged against): a hot-water
        # interval is measured against the DHW curve, priced 8-20 % below the
        # space curve, so one baseline for both reads the gap between the
        # curves as a degraded compressor (the committed ``shoulder`` fixture
        # has 38 of 96 steps space-only and 30 DHW-only).
        self._cop_baseline: dict[tuple[int, bool | str], list[float]] = {}
        self._cop_health_cusum = Cusum(
            threshold=COP_HEALTH_THRESHOLD, drift=COP_HEALTH_DRIFT, side=1
        )
    def _init_measurements(self) -> None:
        """Optional measured inputs and the COP correction they feed."""
        # --- Measured electrical draw (optional) -------------------------
        # Absent on most installs, so every consumer must degrade cleanly.
        self._measured_power: float | None = None
        self._measured_house_power: float | None = None
        self._measured_energy: float | None = None
        # Learned correction to the modelled COP, from measured input against
        # modelled thermal output. Only moves when a power entity exists.
        self._cop_scale: float = getattr(self, "_ctx", self)._config.cop_scale
        self._cop_samples: int = 0
        self._measured_cop = MeasuredCop()
        self._apply_cop_scale(self._cop_scale)

        # --- Input health -------------------------------------------------
        self._input_health: InputHealth | None = None
        self._learner_freezes = FreezeRecord()

    def _init_grid(self, hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
        """Price modelling, the capacity tariff and PV surplus."""
        # --- Unknown price horizon (item 7) --------------------------------
        self._price_learner = PriceShapeLearner()
        self._price_known_steps: int = 0
        self._price_model_store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
            hass,
            PRICE_MODEL_STORE_VERSION,
            f"{DOMAIN}_{entry.entry_id}_price_model",
        )

        # --- Grid transfer fees and the monthly ledger (v4.0.0 T1) ---------
        self._grid_fee_cache: "tuple[Any, GridFeeSchedule] | None" = None
        # The standing configuration warnings (fee magnitude and sign, the
        # modelled lower zone, a contradictory band): raised once per
        # offending value, cleared unconditionally (setpoint_check.ConfigNotices).
        self._config_notices = setpoint_check.ConfigNotices()
        self._ledger = MonthlyLedger()
        self._ledger_store: LedgerStore[dict[str, Any]] = LedgerStore(
            hass,
            LEDGER_STORE_VERSION,
            f"{DOMAIN}_{entry.entry_id}_ledger",
        )

        # --- Insight (v4.0.0 T6) -------------------------------------------
        # #55: the realised compressor-start counter, sharing the ledger's
        # store so counts and the wear SEK they book can never load from
        # different generations of state.
        # Part D: it folds the running signal's edges, a meter's rise held for its
        # refreshes (S7), queued until the ledger restore; ``__init__`` attaches it.
        self._start_counter = StartCounter(hold=None if self._ctx._config.compressor_freq_sensor else RiseHold())
        running_signal.subscribe(running_signal.signal_for(self), lambda edge: self._book_starts(
            self._start_counter.hear(*edge)), lambda read: self._book_starts(self._start_counter.refresh(read)))
        # #40: receipts frozen at month rollover. Frozen rather than
        # recomputed on read, so a receipt never changes after the month it
        # describes has closed.
        self._month_reports: dict[str, dict[str, Any]] = {}
        # #65: the operation score's day book (today's settled kWh, SEK and
        # spot samples) plus the smoothed score, persisted with the ledger.
        self._score_day: dict[str, Any] = {}
        self._operation_score: float | None = None
        # #39: the price tiles, refreshed one per scheduled solve.
        # #52: the last settled interval's (planned, realised, actual)
        # triple, and the latest attribution run over one. In memory only:
        # a diagnosis is about the interval that just happened.
        self._last_interval_record: dict[str, Any] | None = None
        self._last_diagnosis: DiagnosisReport | None = None

        # --- Capacity tariff (item 8) --------------------------------------
        self._peak_tracker = PeakTracker()

        # --- Live peak guard, fuse and outage recovery (v4.0.0 T2) ---------
        self._peak_guard = GuardState(lever=has_lever(self._ctx._config))
        self._unsub_peak_guard: Callable[[], None] | None = None
        self._guard_last_fold: datetime | None = None
        self._fuse_advisor: FuseAdvisor = {}
        self._fuse_advisor_at: datetime | None = None
        self._outage_recovery_until: datetime | None = None
        self._outage_dhw_until: datetime | None = None

        # --- PV self-consumption (item 9) ----------------------------------
        self._pv_surplus: np.ndarray | None = None
        self._pv_summary: Pv = {}

    def _init_frequency(self) -> None:
        """Inverter frequency (#61); #193 S6 split it out of the grid seam."""
        # Observe learns; control actuates only on explicit opt-in, and the
        # watchdog's stand-down latch survives restarts via the thermal
        # learning store.
        self._freq_map = FrequencyMap()
        # #1067's learner rides this init and the same store: it is the
        # other thing read off the machine rather than off the house.
        self._flow_bias = FlowCurveBias()
        self._freq_watchdog = FrequencyWatchdog()
        self._freq_fallback = False
        # Stamped at init rather than None: the rate limit is in-memory,
        # and a crash-looping HA restarting every minute must not get a
        # fresh write per boot. Costs one 5-minute delay after any start.
        self._freq_last_write: datetime | None = dt_util.now()

    def _init_features(self, hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
        """Away mode, accuracy tracking, learning experiments and totals."""
        ctx = getattr(self, "_ctx", self)
        self._external_heat = ExternalHeatDetector(self._external_heat_config())
        self._external_heat_active: bool = False
        # The valve target's write record (smart_write), so identical answers
        # on consecutive cycles do not re-command the device.
        self._valve_target = mixing_valve.ValveTarget(MIXING_VALVE_WRITE_EPSILON)
        number_restore.bind(self.entry, self._freq_watchdog, self._valve_target)
        self._away_state = away_mode.AwayState()

        # --- Closed-loop accuracy (item 11) --------------------------------
        self._accuracy = AccuracyTracker()
        # The same machinery for the hot-water tank: a second instance, not a
        # channel key threaded through AccuracyTracker, so its bucketing,
        # admission window, EWMA and persistence are reused unbranched. Only
        # its lead record is fed: the tank has no realised power or cost to
        # settle, and `trust()`/`temperature_mae()` judge the room model.
        self._dhw_accuracy = AccuracyTracker()
        self._pending_prediction: dict[str, Any] | None = None
        self._accuracy_store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
            hass, ACCURACY_STORE_VERSION, f"{DOMAIN}_{entry.entry_id}_accuracy"
        )  # its promises' dues declare their own lead (store.DOMAINS, D1-s2-01)

        # --- Defrost derate (item 14) --------------------------------------
        self._defrost = DefrostDerate()
        _publish_params(self, defrost_derate=self._defrost)

        # Defrost on-time for the interval being measured (v5.3.0). Fed by
        # the per-cycle read AND by a state listener, because the two see
        # different things — see ``DefrostWindow``.
        self._defrost_window = DefrostWindow()
        self._unsub_defrost: Any = None

        # --- Heat pump signals (v5.3.0) ------------------------------------
        # All four slots are optional and default absent, and absent resolves
        # to full capability with no freeze — so an install that configures
        # none of them behaves exactly as v5.1.5 did.
        self._pump_signals: PumpSignals = PumpSignals()
        # The last operating mode that was actually recognised, kept so a mode
        # entity that drops out falls back to what the pump last said rather
        # than to "it can do everything". None until one is seen.
        self._pump_mode_last_good: ModeCapability | None = None
        # When that mode was actually read. The fallback is bounded by it:
        # see MODE_LAST_GOOD_MAX_AGE_MINUTES for why an unbounded one made
        # the mode entity's freshness horizon do nothing at all.
        self._pump_mode_last_good_at: datetime | None = None
        #: Whether the "your mode entity has gone quiet" notice is raised.
        self._pump_mode_expired_notice: bool = False
        #: Whether the "flue probe has gone quiet" warning has been logged
        #: for the current outage. Cleared when the probe reports again.
        self._external_probe_stale_warned: bool = False

        # --- Energy dashboard statistics (item 15) -------------------------
        # Monotonic accumulators, so Home Assistant's Energy dashboard can pick
        # them up as TOTAL_INCREASING.
        self._energy_totals: dict[str, float] = {
            "space_energy_kwh": 0.0,
            "dhw_energy_kwh": 0.0,
            "total_energy_kwh": 0.0,
            "space_cost": 0.0,
            "dhw_cost": 0.0,
            "total_cost": 0.0,
        }
        #: The date the lifetime accumulators started, restored from the
        #: energy store; set on first publish when the store has none.
        self._energy_totals_since: str | None = None
        self._energy_store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
            hass,
            ENERGY_STORE_VERSION,
            f"{DOMAIN}_{entry.entry_id}_energy",
        )

        # --- Manual plan override -----------------------------------------
        # The active hand-arranged plan, if any. Persisted through its own Store
        # (never config options: an override changes far too often, and writing
        # options reloads the whole entry) so a plan survives a restart within
        # the day it was set for.
        self._manual_override: ManualOverride | None = None
        self._manual_plan_store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
            hass, MANUAL_PLAN_STORE_VERSION, f"{DOMAIN}_{entry.entry_id}_manual_plan",
            lead=timedelta(hours=MANUAL_PLAN_WINDOW_HOURS),  # D1-s2-54: build_override clamps every expiry to this window
        )

        # --- Active system identification (item 18) ------------------------
        self._sysid = SystemIdentification(
            SysIdConfig(
                # The fit's intercept ridge pulls toward these CONFIGURED priors;
                # arm() re-seeds the gains from the learned profile (#1655).
                gains_prior_kw=float(ctx._thermal_params.internal_gains),
                thermal_mass_prior=float(
                    ctx._thermal_params.room_thermal_mass
                ),
            )
        )

        # --- Revealed-preference comfort tuning (item 19) ------------------
        configured_weight = ctx._config.comfort_weight
        self._comfort_learner = ComfortLearner(
            configured_weight=configured_weight,
            learned_weight=configured_weight,
        )

        # --- What-if simulator (item 21) -----------------------------------
    def _init_ecl110(self) -> None:
        """MQTT heat-curve control state."""
        ctx = getattr(self, "_ctx", self)
        self._ecl110_command_topic: str = ctx._config.ecl110_command_topic
        self._ecl110_state_topic: str = ctx._config.ecl110_state_topic
        self._ecl110_qos: int = ctx._config.ecl110_mqtt_qos
        self._ecl110_displace_min: float = ctx._config.ecl110_displace_min
        self._ecl110_displace_max: float = ctx._config.ecl110_displace_max
        self._ecl110_current_displace: float = 0.0
        self._ecl110_last_payload: Ecl110Payload = {}
        self._unsub_ecl110_state: Any = None
    @property
    def mode(self) -> str:
        """Return current operation mode."""
        return self._mode

    # -- collaborator interfaces (#1739) --------------------------------------
    #
    # The collaborators used to reach these private members directly; each
    # write now has its one owner here, and what a collaborator reads it
    # receives as an explicit input or a published view.

    def _fixed_mode_action(self) -> CurrentAction:
        """Comfort, boost or off's fixed-rule action, priced, built whole before adoption.

        ``boost.adopt_plan`` keeps the dict as the overlay's plan base, so a field
        written onto the live action afterwards landed on that base too.
        """
        ctx = _ctx_of(self)
        # Literal dicts: tests/entities.py reads the action sensor's produced modes.
        row: dict[str, Any] = {
            MODE_COMFORT: {"mode": "comfort", "power_normalized": 0.7, "heat_pump_on": True,
                           "setpoint": ctx._opt_config.target_temp,
                           "displace_value": min(4.0, self._ecl110_displace_max),
                           "space_reason": REASON_COMFORT_MODE, "dhw_reason": REASON_COMFORT_MODE},
            MODE_BOOST: {"mode": "boost", "power_normalized": 1.0, "heat_pump_on": True,
                         "setpoint": ctx._opt_config.max_temp, "displace_value": self._ecl110_displace_max,
                         "space_reason": REASON_BOOST, "dhw_reason": REASON_BOOST},
            MODE_OFF: {"mode": "off", "power_normalized": 0.0, "heat_pump_on": False,
                       "setpoint": ctx._opt_config.min_temp, "displace_value": self._ecl110_displace_min,
                       "space_reason": REASON_UNTAGGED, "dhw_reason": REASON_UNTAGGED},
        }[self._mode]
        p_max = self._thermal_model.params.max_electrical_power
        return cast(CurrentAction, {**row, "power": p_max * row["power_normalized"],
                                    "price": self._get_current_price()})

    def adopt_action(self, action: CurrentAction) -> None:
        """Take ``action`` as the running action.

        The one writer of ``_current_action``: the solve, the fixed modes and
        the sysid override adopt their plans through ``boost.adopt_plan``,
        and the boost overlay publishes its rebuilt copy here, so no foreign
        module assigns the slot (#1739).
        """
        self._current_action = action

    def arbiter_inputs(self) -> pump_arbiter.ArbiterInputs:
        """One pass's read-only inputs for the pump arbiter (#1739).

        Built at each arbitration pass -- the cycle, the one-minute tick and
        the entity-change listener all enter through ``pump_arbiter.apply``,
        which asks for a fresh snapshot, so a boost set or a mode change
        between passes is seen by the next one. ``plan_stale`` is the gate
        ``_plan_is_stale`` owns (``ArbiterInputs`` says why the plan rides along).
        """
        ctx = _ctx_of(self)
        return pump_arbiter.ArbiterInputs(
            hass=self.hass,
            entry=self.entry,
            config=ctx._config,
            mode=self._mode,
            plan=self._optimization_result,
            plan_stale=self._plan_is_stale(),
            entry_released=self._entry_released,
            state=ctx._current_state,
            thermal=self._thermal_model,
            params=ctx._thermal_params,
            action=self._current_action,
            measured_power_kw=pump_arbiter.live_power_kw(self.hass, ctx._config),
            defrosting=self._pump_signals.defrosting,
            opt_config=ctx._opt_config,
            draw=self._accuracy.draw,
            disinfecting=self._legionella.disinfect.memo is True,
            outdoor_c=frost_hold.outdoor_reading(self._input_health, lambda: forecast_outdoor_now(self._weather_forecast, dt_util.now()), ctx._config),
            house_measured=self._reading_ok(CONF_INDOOR_TEMP_ENTITY)
            or rooms.measured_c(rooms.readings_of(self), ctx._thermal_params.two_zone_enabled) is not None,
        )

    def diagnostics_state(self) -> CoordinatorDiagnostics:
        """What diagnostics may read about this instance, as one view (#1739)."""
        return CoordinatorDiagnostics.of(self, self.mode)

    async def _async_setup_ecl110_state_subscription(self) -> None:
        """Subscribe to ECL110 MQTT state updates if MQTT integration is available."""
        if not self._ecl110_state_topic:
            return
        try:
            unsub = await mqtt.async_subscribe(
                self.hass,
                self._ecl110_state_topic,
                self._async_handle_ecl110_state_message,
                qos=self._ecl110_qos,
            )
            # #236: the entry can go away across the await, and the state
            # topic defaults on -- the leak neither guard being on can avoid.
            if self._entry_released:
                if unsub is not None:
                    unsub()
                return
            self._unsub_ecl110_state = unsub
            _LOGGER.debug("Subscribed to ECL110 state topic: %s", self._ecl110_state_topic)
        except Exception as err:
            _LOGGER.debug("ECL110 MQTT state subscription not available: %s", err)

    @callback
    def _async_handle_ecl110_state_message(self, msg: Any) -> None:
        """Store an ECL110 state payload; a malformed or non-finite one is logged and dropped whole."""
        ctx = _ctx_of(self)
        try:
            window = self._ecl110_displace_min, self._ecl110_displace_max
            displace, effective = _parse_ecl110_state(msg.payload, window)
        except (TypeError, ValueError, OverflowError, RecursionError) as err:
            _LOGGER.debug("Ignoring malformed ECL110 state payload: %s", err)
            return
        if displace is not None:
            self._ecl110_current_displace = displace
        ctx.publish(self, **{k: v for k, v in (
            ("ecl110_effective_displace", effective), ("ecl110_displace_command", displace)) if v is not None})
    @property
    def device_info(self) -> DeviceInfo:
        """Device registry entry shared by every platform of this entry.

        All three platforms previously declared their own model and version,
        which disagreed with each other and with the manifest; whichever
        entity registered last silently won.

        This integration is a service (a cloud API plus the user's own
        entities), not a physical device, so the registry entry says so:
        ``entry_type=DeviceEntryType.SERVICE`` is what the Gold "devices"
        rule asks for and what makes HA present the entry as a service
        (#305). ``helpers.device_registry`` has carried it since 2024.6.0, so
        it is present at the floor; ``DeviceInfo`` has no ``config_entry``.
        """
        return DeviceInfo(
            identifiers={(DOMAIN, self.entry.entry_id)},
            name="Heat Pump Optimizer",
            manufacturer="tvofi", model="MPC Optimizer",
            sw_version=self.integration_version,
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=f"homeassistant://config/config_entries/entry/{self.entry.entry_id}",
        )

    @property
    def effective_config(self) -> EntryConfig:
        """The merged data and options this coordinator was built from.

        ``async_update_options`` compares a save against it: the options
        flow rewrites the options dict on every page it leaves, so only a
        save that changes the effective config earns a reload.
        """
        config: EntryConfig = getattr(self, "_ctx", self)._config
        return config

    @property
    def target_temperature(self) -> float:
        """The user's configured target: never a solve's away setback (D1-s3-04)."""
        return EntryConfig.from_mapping({**self.entry.data, **self.entry.options}).target_temperature

    async def async_set_target_temperature(self, temperature: float) -> None:
        """Change the comfort target and persist it across restarts.

        Writing it back to the entry options is what makes the change survive
        a reload; updating only the in-memory optimizer config meant the value
        silently reverted the next time the entry was reloaded.

        Checked against the comfort band first (v5.1.7). This is a write to the
        same config entry the options flow guards, and it used to arrive with
        nothing checking it at all — the thermostat's own slider ran to
        ``max_temp + 1``, so its top notch stored a target above the ceiling by
        construction. A band the plan can never satisfy is not rejected
        downstream, because the bounds are priced rather than fenced; it just
        plans in permanent violation.
        """
        ctx = getattr(self, "_ctx", self)
        found = comfort_band.violations(
            {CONF_TARGET_TEMP: float(temperature)}, ctx._config
        )
        if found:
            raise ServiceValidationError(
                comfort_band.describe(found), translation_domain=DOMAIN,
                translation_key=f"comfort_band_{found[0].variant}",
                translation_placeholders=comfort_band.numbers(found))
        CoordinatorContext.publish_config(_ctx_of(self), self, target_temp=temperature)
        self.hass.config_entries.async_update_entry(
            self.entry,
            options={**self.entry.options, CONF_TARGET_TEMP: temperature},
        )
    @property
    def prices(self) -> list[dict[str, Any]]:
        return self._prices

    def _model_corrections(self, now: datetime) -> dict[str, Any]:
        """The learned and measured corrections the model carries (#1736).

        Two consumers take them from here, so they cannot disagree: the live
        model at the end of every state refresh -- the learners judge their
        residuals against its predictions, and #36's aperture regression
        reaches its fixed point only with its own scale applied -- and each
        solve's record when it is built. T4b (#36 #53, gated): 1.0 and None
        are the byte-inert values whenever a flag is off.
        """
        ctx = getattr(self, "_ctx", self)
        aperture_on = ctx._config.solar_aperture_learning_enabled
        gains_on = ctx._config.internal_gains_learning_enabled
        return {
            "solar_aperture_scale": (
                float(self._solar_aperture["scale"])
                if aperture_on
                and self._solar_aperture["n"] >= SOLAR_APERTURE_MIN_SAMPLES
                else 1.0
            ),
            "internal_gains_profile": (
                list(self._internal_gains_profile)
                if gains_on and self._internal_gains_profile is not None
                else None
            ),
            **_live_sensor_fields(self.hass, ctx._config, ctx._thermal_params, now),
            # #1067: what a direct plant's priced flow is read against (inert off).
            "flow_curve_bias": self._flow_bias.bias_k,
            "flow_curve_indoor_target": self.target_temperature,
            **self._flow_bias.charge_fields(charge_offset_priors(bool(ctx._config.heat_pump_supply_temp_entity), ctx._thermal_params.dhw_store.combi, ctx._thermal_params.pump_max_outlet_c)),
        }

    def _dhw_plan_fields(self, now: datetime) -> dict[str, Any]:
        """What only the hot-water plan reads, for one solve's record.

        One chokepoint on purpose: the day-type pattern, the quantile
        targets, the readiness margin and the elastic-legionella ceiling all
        reach the solver from here, so there is exactly one place to look.
        The learner keeps the pooled profile in the parameters (#1736 H3).
        """
        ctx = getattr(self, "_ctx", self)
        params = ctx._thermal_params
        # #18: today's blended pattern. With no day-type evidence this IS
        # the pooled profile, byte for byte.
        fields: dict[str, Any] = {
            "dhw_hourly_draw_pattern": self._dhw_learner.pattern_for(
                now.weekday() >= 5
            ),
            "dhw_window_ready_energy": None,
            # T4a #11 (gated): a recurring immersion rescue asks the plan to
            # arrive a little earlier. 0.0 with the flag off — byte-inert.
            "dhw_ready_margin_c": self._immersion_dhw_margin(now),
            "dhw_legionella_price_ceiling": None,
        }
        # #20: the learned heavy-day targets, only when opted in — and
        # only with CONFIGURED time frames. With none, the optimizer plans
        # against windows derived from the learned profile, whose labels
        # can never match statistics keyed by the configured spec; rather
        # than let the feature silently do nothing, it is explicitly
        # scoped to configured frames (the option text says so too).
        if params.dhw_enabled and params.dhw_windows_active and ctx._config.dhw_quantile_targets_enabled:
            table: dict[str, tuple[float, int]] = {}
            for label in labels_for(params.dhw_demand_windows):
                count = self._dhw_learner.draw_stats.count(label)
                p90 = self._dhw_learner.draw_stats.quantile(label, 0.9)
                if count > 0 and p90 is not None:
                    table[label] = (p90, count)
            fields["dhw_window_ready_energy"] = table or None

        # #47: what a typical remaining day is expected to bottom out at.
        if (
            params.dhw_elastic_legionella_enabled
            and params.legionella_cycle_active
            and self._legionella.last_cycle is not None
            and self._prices
        ):
            deadline = self._legionella.last_cycle + timedelta(
                days=float(params.dhw_legionella_interval_days)
            )
            day_types: list[int] = []
            day = (now + timedelta(days=1)).date()
            while day <= deadline.date():
                day_types.append(1 if day.weekday() >= 5 else 0)
                day = day + timedelta(days=1)
            level = float(
                np.mean([p.get("total", 0.0) for p in self._prices])
            )
            # A near-zero or negative mean (negative spot spells are real
            # in a Nordic spring) makes the scaled ceiling ~0 or negative,
            # which the elastic gate can never see the price dip under —
            # silently deferring the anti-legionella boost to its hard
            # deadline through exactly the cheap spells it should use.
            # None is the configured "no elasticity, run on schedule"
            # answer, which is the fail-safe one for hygiene. Same guard
            # style as ``_record_quiet_comfort_period``.
            if level > 1e-6:
                fields["dhw_legionella_price_ceiling"] = (
                    self._price_model.expected_daily_min(
                        sorted(set(day_types)), level
                    )
                )
        return fields
    def _dhw_mixed_water(self) -> DhwMixed:
        """#28: what the tank actually holds, in shower terms.

        ``V·(T_tank − T_inlet)/(40 − T_inlet)`` litres of 40 °C water — the
        translation between the abstract tank temperature and the only
        quantity anyone showers in.
        """
        ctx = getattr(self, "_ctx", self)
        params = ctx._thermal_params
        tank = ctx._current_state.dhw_temperature
        if not params.dhw_enabled or tank is None:
            return {}
        inlet = params.dhw_inlet_reference
        if 40.0 - inlet < 1.0:
            return {}
        litres = dhw_mixed_litres(params, float(tank), 40.0)
        flow = ctx._config.shower_flow_lpm
        out: DhwMixed = {"litres_40c": round(litres, 1), "tank_temperature": round(float(tank), 1)}
        if flow > 0:
            out["shower_minutes"] = round(litres / flow, 1)
        return out
    def _dhw_setpoint_sweep(self, kwh_price: float | None = None) -> DhwAdvisor:
        """#9: replay candidate setpoints against everything learned.

        Read-only. For each candidate: a day of standby loss at that
        temperature through the LEARNED cooling rate, the fixed daily draw
        energy from the learned consumption and the current inlet, both
        priced at the learned COP for that tank temperature and the recent
        mean price. The recommendation is the cheapest candidate that
        still covers the heaviest learned window demand.

        ``kwh_price`` is the grid view's recent kWh price: the card scales a
        day of this sweep to a month, so the price feed's own window made the
        row swing with each day's price level (#2257 item 6). That window
        prices a fresh install, which has none.
        """
        ctx = getattr(self, "_ctx", self)
        params = ctx._thermal_params
        if not params.dhw_enabled or not self._prices:
            return {}
        c_dhw = params.dhw_store.capacity_kwh_per_c
        outdoor = float(ctx._current_state.outdoor_temperature)
        mean_price = _sweep_price(kwh_price, self._prices)
        # The heaviest ready energy any window needs, learned where
        # evidence exists, profile-mean otherwise. Without the fallback a
        # fresh install has a 0 kWh "heaviest window", every candidate
        # trivially covers it, and the advisor recommends the sweep bottom
        # regardless of how the household actually lives.
        heaviest = 0.0
        pattern = params.effective_dhw_draw_pattern()
        windows = params.dhw_demand_windows
        for window, label in zip(windows, labels_for(windows)):
            p90 = self._dhw_learner.draw_stats.quantile(label, 0.9)
            if p90 is None:
                p90 = sum(
                    params.dhw_draw_power
                    * pattern[hour]
                    * overlap_fraction(float(hour), float(hour) + 1.0, [window])
                    for hour in range(24)
                )
            heaviest = max(heaviest, p90)
        # The model's own daily draw, not a re-derivation: the inline
        # `volume · cp · ΔT` this replaces omitted the greywater-recovery
        # factor the simulation applies, so the advisor priced a heavier
        # draw than the model ever runs and every candidate's absolute cost
        # sat high. `dhw_draw_power` carries the recovery and the shared
        # inlet reference. The draw is still referenced to the *configured*
        # setpoint, deliberately: the tank delivers at the tap mix whatever
        # the candidate stores at, so the term is candidate-independent and
        # cannot disturb the ranking.
        draw_day_kwh = params.dhw_draw_power * 24.0
        candidates: list[DhwCandidate] = []
        best: DhwCandidate | None = None
        for setpoint in range(48, 61, 2):
            t = float(setpoint)
            standby_kwh = (
                params.dhw_store.ua_kw_per_c
                * max(0.5 * (t + params.dhw_min_temp) - params.dhw_store.ambient_c, 0.0)
                * 24.0
            )
            cop = max(float(self._thermal_model.marginal_cop(outdoor, "dhw", t)), 0.5)
            cost_day = mean_price * power_for_heat_per_cop_kw(
                params, (standby_kwh + draw_day_kwh) / cop, hours=24.0)
            # Can a tank at this setpoint cover the heaviest window from
            # its usable band at all?
            usable_kwh = c_dhw * max(t - params.dhw_min_temp, 0.0)
            meets = usable_kwh >= heaviest
            entry: DhwCandidate = {
                "setpoint": setpoint,
                "cost_per_day": round(cost_day, 2),
                "meets_heaviest_window": meets,
            }
            candidates.append(entry)
            if meets and (best is None or cost_day < best["cost_per_day"]):
                best = entry
        # A tank too small to hold its heaviest window in the usable band
        # at ANY setpoint gets the advice a plumber would give — run it as
        # hot as allowed — flagged honestly rather than answered with
        # nothing. In-window reheat covers the remainder in practice; the
        # storage band is simply the margin.
        covers = best is not None
        if best is None and candidates:
            best = candidates[-1]
        return {
            "current_setpoint": params.dhw_setpoint,
            "recommended_setpoint": best["setpoint"] if best else None,
            "covers_heaviest_window": covers,
            "heaviest_window_kwh": round(heaviest, 2),
            "candidates": candidates,
        }
    async def _async_drive_pumps(self) -> None:
        """#6: follow the plan with the circulation pumps, transitions only.

        Only entities the user explicitly configured are ever touched, and
        each is commanded exactly once per state change (``circulation``
        owns the write, its record and its restore). Off writes nothing.
        """
        ctx = getattr(self, "_ctx", self)
        vvc_entity = ctx._config.vvc_pump_entity
        space_entity = _space_pump_to_drive(self)
        if self._mode == MODE_OFF:
            return
        now = dt_util.now()
        params = ctx._thermal_params

        if vvc_entity:
            # With hot water disabled (or no schedule) there is no frame to
            # exploit and the loop is simply left on — never abandoned in
            # whatever state the last schedule-driven command left it.
            scheduled = params.dhw_enabled and params.dhw_windows_active
            on, reason = pump_schedule.vvc_should_run_at(
                now, params if scheduled else None, ctx._config.vvc_lead_minutes,
                away_mode.holiday_dates(self.hass, ctx._config.holiday_calendar_entity, now),
            )
            await circulation.command(self.hass, self.entry, ctx._config, circulation.DHW, on, reason)

        if space_entity:
            result = self._optimization_result
            idx = 0
            schedule = None
            if result is not None and result.power_schedule:
                schedule = channel_heating_steps(result.power_schedule, result.dhw_power_schedule)
                dt_hours = max(ctx._opt_config.dt_hours, 1e-6)
                if result.timestamps:
                    # #1299: the plan walks real instants, not wall clocks.
                    since0 = _utc_age_seconds(now, result.timestamps[0])
                    idx = int(max(0.0, since0 / 3600.0 / dt_hours))
            heat_now, heat_next = pump_schedule.plan_commands_heat(
                schedule, idx
            )
            action = self._current_action or {}
            curve_driven = bool(action.get("heat_pump_on")) or (
                abs(finite_float(action.get("displace_value"), 0.0)) > 0.01
            )
            state = _ctx_of(self)._current_state  # after the await above
            on, reason = pump_schedule.space_pump_should_run(
                plan_heat_now=heat_now,
                plan_heat_next=heat_next,
                curve_driven=curve_driven,
                zone_temps=pump_schedule.zone_temps(state, params.two_zone_enabled),
                floor_temp=self._delivered_floor(now),
                outdoor_temp=state.outdoor_temperature,
            )
            await circulation.command(self.hass, self.entry, ctx._config, circulation.SPACE, on, reason)

    # ------------------------------------------------------------------
    # Buffer tank and building fabric learning
    # ------------------------------------------------------------------

    async def _async_load_thermal_learning(self) -> None:
        """Load the learned buffer cooling rate and house heat loss scale."""
        try:
            stored = dict(await self._thermal_learning_store.async_load() or {})
        except Exception as err:
            _LOGGER.debug("Could not load learned thermal parameters: %s", err)
            return

        self._load_scalar_learners(stored)
        # Re-anchored before anything solves; gated write, last: `updated_at` defeats the hash skip.
        save = self._reanchor_house_heat_loss_scale(stored) or not all(  # a moved COP law is written once, under its anchor
            k in stored for k in _HEAT_LOSS_ANCHOR_KEYS) or cop_law.law_moved(stored, getattr(self, "_ctx", self)._thermal_params.cop_map)
        self._measured_cop = MeasuredCop.from_dict(stored.get("measured_cop") if _COP_BASELINE_KEY in stored else None)

        # v4.0.0 T4a — the detectors' memory. Absent from every pre-T4
        # payload, and each loader tolerates garbage on its own.
        self._vent_cusum.load(stored.get("vent_cusum"))
        self._cop_health_cusum.load(stored.get(_COP_HEALTH_CUSUM_KEY))
        raw_baseline = stored.get(_COP_BASELINE_KEY)
        if isinstance(raw_baseline, dict):
            for key, entry in raw_baseline.items():
                try:
                    self._cop_baseline[cop_law.baseline_bucket(key)] = _learned_pair(entry)
                except (TypeError, ValueError, OverflowError, IndexError, KeyError):
                    continue
        raw_events = stored.get("immersion_events")
        if isinstance(raw_events, list):
            self._immersion_events = _aware_instant_iso(raw_events)
        self._snow_accum_cm = max(0.0, finite_float(stored.get("snow_accum_cm"), 0.0))
        self._last_heavy_snow = _stored_isoformat(stored.get("last_heavy_snow"), self._last_heavy_snow)
        # The accumulator's clock persists too: without it a restart after
        # a multi-day outage skipped the decay and stale accumulation
        # could re-trip the roof-snow damping.
        self._snow_accum_last = _stored_isoformat(stored.get("snow_accum_last"), self._snow_accum_last)
        # T7 #61: the watchdog's stand-down latch, parsed HERE and not in
        # the shared learner parser on purpose — a learner rollback must
        # not re-arm a controller that stood down over a hardware fault;
        # only the user re-arms it. Strict
        # `is True`, not truthiness: corrupt store garbage silently
        # latching a stand-down that never happened would disable control
        # with no repair issue and no visible cause.
        self._freq_fallback = stored.get("freq_fallback") is True
        if self._freq_fallback and (
            getattr(self, "_ctx", self)._config.freq_control_mode
            == FREQ_MODE_CONTROL
        ):
            _LOGGER.warning(
                "Frequency control is standing down from an earlier "
                "watchdog trip; switch the frequency mode to observe and "
                "back to control to re-arm it"
            )
        self._load_t4b_learners(stored)
        # Last: the store's read fence is every save's and restore's load barrier only while nothing between
        # the read and here awaits; mid-load, this save wrote the COP and T4b defaults (R10-LEARNED-STORE-LOAD).
        if save:
            await self._async_save_thermal_learning()

    def _load_scalar_learners(self, stored: Mapping[str, Any]) -> None:
        """The four scalar learners and their sample counts: the store loader's and the snapshot restore's one parser
        (a COP scale learned on another law than the one in force is not loaded: ``cop_law.scale_key``, nor one turned off)."""
        n = [_stored_learner(stored, key, samples, apply) for key, samples, apply in (
            ("buffer_cooling_rate", "buffer_cooling_samples", self._apply_buffer_cooling_rate),
            ("house_heat_loss_scale", "house_heat_loss_samples", self._apply_house_heat_loss_scale),
            ("lower_floor_loss_ratio", "lower_floor_loss_samples", self._apply_lower_floor_loss_ratio),
            (learns_cop(getattr(self, "_ctx", self)._config)
             and cop_law.scale_key(stored, getattr(self, "_ctx", self)._thermal_params.cop_map, _COP_STORE_KEY) or None,
             "cop_samples", self._apply_cop_scale))]
        cur = (self._buffer_cooling_samples, self._house_heat_loss_samples, self._lower_floor_loss_samples, self._cop_samples)
        (self._buffer_cooling_samples, self._house_heat_loss_samples, self._lower_floor_loss_samples,
         self._cop_samples) = (c if v is None else v for v, c in zip(n, cur))

    def _load_t4b_learners(self, stored: dict[str, Any]) -> None:
        """Parse the T4b learners' additive keys (#17 #36 #53 #2).

        One parser for the store loader and the snapshot restore, so the
        two cannot drift apart.
        """
        raw_env = stored.get("capacity_envelope")
        if isinstance(raw_env, dict):
            for key, entry in raw_env.items():
                try:
                    self._capacity_envelope[int(key)] = _learned_pair(entry, least=0)
                except (TypeError, ValueError, OverflowError, IndexError, KeyError):
                    continue
        raw_ap = stored.get("solar_aperture")
        if isinstance(raw_ap, dict):
            for key, lo in (("n", 0.0), ("mx", 0.0), ("my", -np.inf), ("cov", -np.inf), ("var", 0.0), ("scale", -np.inf)):
                self._solar_aperture[key] = _at_least(raw_ap.get(key), lo, self._solar_aperture[key])
            self._solar_aperture["scale"] = float(
                np.clip(
                    self._solar_aperture["scale"],
                    SOLAR_APERTURE_MIN,
                    SOLAR_APERTURE_MAX,
                )
            )
        raw_gains = stored.get("internal_gains_profile")
        if isinstance(raw_gains, list) and len(raw_gains) == 24:
            try:
                self._internal_gains_profile = [max(0.0, float(g)) for g in raw_gains]
            except (TypeError, ValueError, OverflowError):
                self._internal_gains_profile = None
        raw_curve = stored.get("curve_learner")
        if isinstance(raw_curve, dict) and heat_curve.commanded(getattr(self, "_ctx", self)._config):
            self._curve_learner = CurveLearner.from_dict(raw_curve)
        # T7 #61: the kW-per-Hz map is a learner like the envelope above —
        # snapshots carry it and rollbacks restore it through this same
        # parser (from_dict is its own corruption barrier).
        raw_freq = stored.get("freq_map")
        if isinstance(raw_freq, dict):
            self._freq_map = FrequencyMap.from_dict(raw_freq)
        # #1067: the supply-vs-curve bias, through the same one parser, so
        # the store load and the snapshot restore cannot drift apart.
        raw_flow = stored.get("flow_bias")
        if isinstance(raw_flow, dict):
            self._flow_bias = FlowCurveBias.from_dict(raw_flow)

    def _thermal_learning_payload(self) -> dict[str, Any]:
        """The thermal-learning store's exact save shape.

        One producer for both the store and the weekly snapshot (#42):
        serialising learned state by any second path is how formats drift.
        """
        return {
            "buffer_cooling_rate": self._buffer_cooling_rate,
            "buffer_cooling_samples": self._buffer_cooling_samples,
            # What the learners were fitted against, read back on load (_reanchor_house_heat_loss_scale).
            **self._heat_loss_anchors(),
            "house_heat_loss_scale": self._house_heat_loss_scale,
            "house_heat_loss_samples": self._house_heat_loss_samples,
            "lower_floor_loss_ratio": self._lower_floor_loss_ratio,
            "lower_floor_loss_samples": self._lower_floor_loss_samples,
            # Every plan is priced through the COP curve, so a learned
            # correction that evaporated on restart silently re-based
            # all costs on the nameplate figure.
            _COP_STORE_KEY: self._cop_scale,
            "cop_samples": self._cop_samples,
            **cop_law.anchor_entry(getattr(self, "_ctx", self)._thermal_params.cop_map),
            "measured_cop": self._measured_cop.as_dict(),  # the sensor's value, kept across a restart
            # v4.0.0 T4a — the detectors' memory, all additive keys.
            "vent_cusum": self._vent_cusum.as_dict(),
            # Under _COP_BASELINE_KEY, so a downgrade reads no baseline and
            # starts afresh, never one mixing measured and inferred samples.
            _COP_BASELINE_KEY: {
                cop_law.baseline_key(k): [
                    round(v[0], 4),
                    int(v[1]),
                ]
                for k, v in self._cop_baseline.items()
            },
            _COP_HEALTH_CUSUM_KEY: self._cop_health_cusum.as_dict(),
            "immersion_events": list(self._immersion_events),
            # T4b #30: roof-snow memory, so a restart mid-snow does not
            # brighten the roof. Weather memory riding the nearest store.
            "snow_accum_cm": round(self._snow_accum_cm, 3),
            "snow_accum_last": (
                self._snow_accum_last.isoformat()
                if self._snow_accum_last is not None
                else None
            ),
            "last_heavy_snow": (
                self._last_heavy_snow.isoformat()
                if self._last_heavy_snow is not None
                else None
            ),
            # T4b learners (#17 #36 #53 #2) — all additive keys, so this
            # payload (and every weekly snapshot of it) stays loadable by
            # any earlier version.
            "capacity_envelope": {
                str(k): [round(float(v[0]), 3), int(v[1])]
                for k, v in self._capacity_envelope.items()
            },
            "solar_aperture": {
                k: round(float(v), 6) for k, v in self._solar_aperture.items()
            },
            "internal_gains_profile": (
                [round(float(g), 4) for g in self._internal_gains_profile]
                if self._internal_gains_profile is not None
                else None
            ),
            "curve_learner": self._curve_learner.as_dict(),
            # T7 #61 — the kW-per-Hz map (a learner) and the watchdog's
            # stand-down latch (a safety fact, exempt from rollback).
            "freq_map": self._freq_map.as_dict(),
            "freq_fallback": bool(self._freq_fallback),
            # #1067 — the supply-vs-curve bias. ADDITIVE, which is why the
            # store version is NOT bumped: an older build ignores the key and
            # this build finds it absent and stays inert, so a version bump
            # would be a migration for a key that needs none.
            "flow_bias": self._flow_bias.as_dict(),
            "updated_at": dt_util.now().isoformat(),
        }

    async def _async_save_thermal_learning(self) -> None:
        """Persist the learned buffer and building parameters."""
        async def save() -> None:
            # D1-s2-52: wait before the payload; one built in flight is stale.
            await self._thermal_learning_store.async_wait_for_read()
            await self._thermal_learning_store.async_save(
                self._thermal_learning_payload()
            )
        await save_held(self._thermal_learning_store, "learned thermal parameters", save)

    def _dhw_confidence_band(
        self, dhw_temp: list[float | None], dt_hours: float
    ) -> tuple[list[float | None], list[float | None]]:
        """``dhw_temp`` ∓ the tank record's expected error, per step.

        ``None`` at every step until the record has actually scored a pair.
        ``sigma`` answers 0.0 with no evidence, and publishing
        ``dhw_temp ± 0`` would lay two dashed lines exactly on the curve —
        a fresh install claiming perfect foresight, which is the opposite
        of what the band is for. Nothing beats a lie here, so the card gets
        nulls and draws nothing at all.

        Step ``i`` holds trajectory index ``i + 1``, so its promise is
        ``(i + 1) * dt_hours`` ahead — the same lead convention
        ``_confidence_margins`` uses for the comfort floor, and the same one
        the promises were filed under.
        """
        n = len(dhw_temp)
        if not self._dhw_accuracy.has_lead_history():
            return [None] * n, [None] * n
        lo: list[float | None] = []
        hi: list[float | None] = []
        for i, value in enumerate(dhw_temp):
            if value is None:
                # A step past the end of the trajectory has no centre to
                # put a band around; nulls here break the dashed line
                # exactly where the solid one already ends.
                lo.append(None)
                hi.append(None)
                continue
            sigma = self._dhw_accuracy.sigma((i + 1) * dt_hours)
            # Two decimals, as `series()` rounds `dhw_temp` itself: the
            # band and the curve it brackets must not disagree in the
            # last digit.
            lo.append(round(float(value) - sigma, 2))
            hi.append(round(float(value) + sigma, 2))
        return lo, hi

    def _build_plan_views(
        self, result: OptimizationResult, action: CurrentAction | None = None, cooling: bool = False,
    ) -> PlanViews:
        """Full-resolution space heating and DHW plans for the plan sensors; ``active_now`` is ``action``'s,
        and no row carries a heat price while ``cooling`` (the pump's mode reads cooling).

        Same horizon as ``schedule`` / ``dhw_schedule`` (those keys used to
        stop at 24 steps / 6 h). Charting the plan needs slots and a
        full-horizon forecast, which those keys do not group.
        The legacy sensors still publish the raw step list, not the slots.
        """
        dt_hours = _ctx_of(self)._opt_config.dt_hours
        timestamps = result.timestamps
        n = len(timestamps)
        if not n:
            return {"space_plan": {}, "dhw_plan": {}}

        def series(values: Any, offset: int = 0, fill: float | None = None) -> list[float | None]:
            out: list[float | None] = []
            for i in range(n):
                idx = i + offset
                if values and idx < len(values):
                    out.append(round(float(values[idx]), 2))
                else:
                    out.append(fill)
            return out

        prices = series(result.prices)
        outdoor = series(result.outdoor_temps)
        space_power = series(result.power_schedule)
        # Trajectories carry the initial state at index 0, so the value that
        # belongs to step i is at i + 1.
        room = series(result.room_temp_trajectory, offset=1)
        zones = result.zone_trajectories(_ctx_of(self)._thermal_params.two_zone_enabled)
        upper = series(zones[0], offset=1) if zones is not None else [None] * n
        lower = series(zones[1], offset=1) if zones is not None else [None] * n
        dhw_power = series(result.dhw_power_schedule)
        dhw_temp = series(result.dhw_temp_trajectory, offset=1)
        # v5.2.0: how far the tank curve has historically been out, at each
        # step's own distance ahead. Deliberately NOT the same kind of thing
        # as the room's `upper`/`lower`, which are two real predicted floor
        # temperatures — this is an expected-error envelope, and the card
        # labels the two differently for exactly that reason.
        dhw_temp_lo, dhw_temp_hi = self._dhw_confidence_band(
            dhw_temp, dt_hours
        )

        raw_prices = [p if p is not None else 0.0 for p in prices]
        raw_space = [p if p is not None else 0.0 for p in space_power]
        raw_dhw = [p if p is not None else 0.0 for p in dhw_power]

        space_slots = plan_slots(
            timestamps,
            raw_space,
            raw_prices,
            dt_hours,
            reasons=result.space_reasons,
            other_powers=raw_dhw,
        )
        dhw_slots = plan_slots(
            timestamps,
            raw_dhw,
            raw_prices,
            dt_hours,
            reasons=result.dhw_reasons,
            other_powers=raw_space,
        )

        def at(values: Any, index: int, fill: Any = None) -> Any:
            return values[index] if values and index < len(values) else fill

        source_field = hybrid_source.step_price_field(getattr(_ctx_of(self), "_config", None), hybrid_source.flags_of(self), getattr(self, "hass", None), entry_reader, dt_util.utcnow, cooling=cooling)
        space_heat, dhw_heat = (heat_price.heat_prices(result.prices, c, n, cooling) for c in (cops(result, _ctx_of(self)._thermal_params, partload_factor) for cops in (heat_price.space_heat_cops, heat_price.dhw_heat_cops)))
        space_forecast: list[SpaceForecastStep] = [
            {
                "t": timestamps[i].isoformat(),
                "price": prices[i],
                # Marks where the plan rests on the learned diurnal prior
                # rather than on published market data.
                "price_known": bool(at(result.price_known, i, True)),
                "outdoor": outdoor[i],
                "space_power": space_power[i],
                "room": room[i],
                "upper": upper[i],
                "lower": lower[i],
                "reason": at(result.space_reasons, i),
                "pv_surplus": at(result.pv_surplus, i),
                "heat_price": space_heat[i],
                **source_field,
            }
            for i in range(n)
        ]
        dhw_forecast: list[DhwForecastStep] = [
            {
                "t": timestamps[i].isoformat(),
                "price": prices[i],
                "price_known": bool(at(result.price_known, i, True)),
                "outdoor": outdoor[i],
                "dhw_power": dhw_power[i],
                "dhw_temp": dhw_temp[i],
                "dhw_temp_lo": dhw_temp_lo[i],
                "dhw_temp_hi": dhw_temp_hi[i],
                "reason": at(result.dhw_reasons, i),
                "heat_price": dhw_heat[i],
            }
            for i in range(n)
        ]

        space_plan: SpacePlan = {
            "forecast": space_forecast,
            "slots": space_slots,
            "total_energy_kwh": round(sum(raw_space) * dt_hours, 2),
            "total_cost": round(
                sum(p * pr for p, pr in zip(raw_space, raw_prices)) * dt_hours, 2
            ),
            "active_now": action_heating_channels(action)[0],
        }
        # Only when a hold schedule was adopted (smart_write), so every
        # existing capture of the plan view stays byte-for-byte identical.
        if result.valve_target_schedule:
            space_plan["valve_target_schedule"] = [
                round(v, 1) for v in result.valve_target_schedule
            ]
        return {
            "space_plan": space_plan,
            "dhw_plan": {
                "forecast": dhw_forecast,
                "slots": dhw_slots,
                "total_energy_kwh": round(sum(raw_dhw) * dt_hours, 2),
                "total_cost": round(
                    sum(p * pr for p, pr in zip(raw_dhw, raw_prices)) * dt_hours, 2
                ),
                "active_now": action_heating_channels(action)[1],
            },
        }

    # ------------------------------------------------------------------
    # Measured power, COP learning and external heat detection
    # ------------------------------------------------------------------

    def _commanded_split(self) -> tuple[float, float]:
        """The plan's (space, hot water) allocation as the pump can serve it.

        The split the plan wrote, with any channel the *observed* operating
        mode cannot deliver zeroed. A pump switched to ``heat`` will not make
        hot water however much the plan allocated to it, and the meter will
        never show that kilowatt; leaving it in the commanded figure books the
        difference as the pump failing to track its plan.

        Gated on ``mode_observed``, not on the capability flags: with no mode
        entity the capability is the full-capability fallback and both
        channels pass through untouched, so an install without one is
        bit-identical to v5.1.5.
        """
        action = self._current_action
        space = float(action.get("power", 0.0))
        dhw = float(action.get("dhw_power", 0.0))
        signals = self._pump_signals
        if signals.mode_observed:
            if not signals.mode.space_heat:
                space = 0.0
            if not signals.mode.dhw:
                dhw = 0.0
        return space, dhw

    def _commanded_power(self) -> float:
        """Total electrical draw the plan is asking of the heat pump, kW.

        ``current_action["power"]`` is the *space heating* allocation and
        ``dhw_power`` is the hot water one; a meter sees only their sum.
        Comparing the space figure alone against a measured total makes a
        planned hot-water charge look like the pump drawing power it was never
        asked for — which reads as an external heat source, as a collapsed
        COP, and as a defrost derate, all at once.

        The sum is right whether or not the compressor serves the two duties
        concurrently — and on this hardware ``HEATDHW`` and ``COOLDHW`` do run
        both at once, which the comment here used to deny (see
        ``pump_mode.ModeCapability.concurrent``). What the sum is *not* right
        about is a channel the pump is not serving at all, which is what
        ``_commanded_split`` removes.
        """
        space, dhw = self._commanded_split()
        return space + dhw

    def _interval_space_power(self) -> float | None:
        """Electrical power that actually heated the house last interval, kW.

        The interval learners replay the elapsed period through the model, and
        what the model needs is what the pump really drew — a delivery
        shortfall replayed as if the commanded power had flowed gets blamed on
        the heat loss coefficient (v4.0.5). With a power entity the measured
        total wins, minus the plan's hot-water allocation, because the meter
        sees one sum; while the immersion element is latched the reading is a
        different appliance's and the interval carries no usable space figure.
        ``None`` means "skip this sample": the entity is configured but stale
        (`read_power_kw`'s ok=False contract) or contaminated. Without any
        power entity the commanded draw is the only electrical estimate; a
        flow meter measures the interval's heat, power or not (#2016). The hot
        water subtracted is ``_commanded_split``'s, which zeroes a channel the
        observed mode cannot serve: a phantom allocation would bias every
        sample low, in one direction (v5.3.0). A dwell that saw hot water, or an
        unplanned charge (#3760), leaves the reading and the ask no space figure.
        """
        commanded_space, dhw_share = self._commanded_split()
        if heat_energy.ran_hot_water((m := heat_energy.meter_of(self)).attribution(split := (commanded_space, dhw_share))) or m.unplanned_charge(split):
            return None
        if not getattr(self, "_ctx", self)._config.heat_pump_power_entity:
            return commanded_space
        # #1067: the pump's own heaters join the immersion latch, for the
        # reason the latch exists. ``capacity_limited`` deliberately does
        # NOT — a frequency-capped compressor draws exactly what the meter
        # says, so the measured figure is still the right input here, and
        # skipping those intervals would starve the heat-loss learner of
        # every night for nothing.
        if (
            self._measured_power is None
            or self._immersion_active
            or self._pump_signals.electric_heat.resistive_heat
        ):
            return None
        if self._pump_signals.mode_observed and not self._pump_signals.space_heat:
            # v5.3.0: a mode heating no rooms sent the reading elsewhere; a
            # 0 kW sample would be a confident claim the house got nothing.
            return None
        # The subtraction only splits the meter correctly while the pump is
        # plausibly running the plan: a deferred DHW start, or a
        # controller-initiated boost the plan never commanded, lands the
        # whole gap on the space figure — and the floor at zero then
        # fabricates a confident 0 kW sample. Same gate, same reasoning as
        # the COP fold: a large total gap is tracking, not measurement, so
        # the interval carries no usable split (v4.0.5 review).
        commanded_total = draw_range.inside_approach(self._accuracy.draw) or commanded_space + dhw_share  # inside a run's learned approach, the expected draw
        if (
            abs(float(self._measured_power) - commanded_total)
            / max(commanded_total, 0.5)
            > COP_TRACKING_ERROR_GATE
        ):
            return None
        return max(0.0, float(self._measured_power) - dhw_share)

    def _external_heat_config(self) -> ExternalHeatConfig:
        """Build the detector configuration from the config entry."""
        ctx = getattr(self, "_ctx", self)
        interval_hours = (
            ctx._config.optimization_interval
            / 60.0
        )
        return ExternalHeatConfig(
            enabled=wood_furnace_on(ctx._config) and ctx._config.external_heat_detection_enabled,
            min_rise_c_per_h=ctx._config.external_heat_min_rise,
            decay_minutes=ctx._config.external_heat_decay_minutes,
            # Samples arrive once per update cycle, so the window has to
            # outlast the interval or every pair is rejected and the detector
            # is blind at exactly the 60-minute setting it appears to support.
            max_sample_hours=max(1.0, 1.5 * interval_hours),
            wood_tank_volume_l=ctx._config.wood_tank_volume,
        )
    @_refuses_non_finite
    def _apply_cop_scale(self, scale: float) -> None:
        """Clamp the learned COP correction and push it to the model."""
        self._cop_scale = float(np.clip(scale, COP_SCALE_MIN, COP_SCALE_MAX))
        _publish_params(self, cop_scale=self._cop_scale)

    def _max_pump_rise(self, tank: str) -> float | None:
        """Fastest the heat pump alone could warm a tank, °C/h.

        Used to recognise an external source even while the compressor runs:
        no heat pump can outrun its own thermal output into a known volume.
        """
        ctx = getattr(self, "_ctx", self)
        params = ctx._thermal_params
        cop = self._thermal_model.compute_cop(
            ctx._current_state.outdoor_temperature
        )
        thermal_kw = params.max_electrical_power * max(cop, 1.0)
        if tank == "dhw":
            capacity = params.dhw_store.capacity_kwh_per_c
        else:
            capacity = params.buffer_tank_thermal_mass
        if capacity <= 1e-6:
            return None
        return float(thermal_kw / capacity)
    def _external_heat_override(self, reader: InputReader) -> bool | None:
        """State of a user-provided stove/flue entity, if one is configured.

        v5.3.0: read through the same guarded reader as the wood-side probes
        beside it, rather than straight out of ``hass.states``. The override
        is the strongest single input in the integration: while it says "yes"
        the detector suppresses and the optimizer stops planning heat it
        believes the fire is supplying, and while it says "no" it overrules
        the inference outright.

        **The freshness horizon applies to numbers only, and that asymmetry is
        the whole point.** The argument for ageing this input out is an
        argument about a *measurement*: a flue probe with a flat battery
        stuck at 400 °C looks like an indefinite free fire, which is the
        expensive failure direction, and it is the same failure the
        neighbouring wood probes have been gated against since v3.x. A probe
        re-reports every poll, so its age is real evidence about whether
        anything is still watching the flue.

        None of that holds for a flag. This slot is offered as
        ``binary_sensor``/``switch``/``input_boolean``/``sensor``, and the two
        the documentation recommends first are helpers that are written
        *only when they change*: an ``input_boolean``, or a template
        ``binary_sensor`` fed by one, has ``last_reported`` equal to the
        moment the user last flipped it and never moves again. Ageing that
        out does not catch a broken sensor; it discards a deliberate setting
        an hour after it was made, in both directions at once — the "yes"
        that suppresses and the "no" that overrules the detector alike — for
        a household that may well leave the switch on for a fortnight of
        wood-burning. So a flag is read with no horizon, exactly as it was
        before v5.3.0.

        The boolean vocabulary is shared (``inputs.parse_bool``); the numeric
        rule is NOT, and numbers are therefore tested FIRST. A flue
        temperature above 30 °C means a fire is burning, which is a heuristic
        about this one sensor. The shared rule reads any non-zero number as
        "yes" — right for a fault code, and quite wrong for a probe reading
        20 °C in a cold room — so it must never see a number here.
        """
        # A numeric read applies the horizon from INPUT_MAX_AGE_MINUTES and
        # rejects a word as ``not_numeric``, so this one call both classifies
        # the entity and gates the probe case.
        probe = reader.read(CONF_EXTERNAL_HEAT_ENTITY)
        if probe.ok and probe.value is not None:
            self._external_probe_stale_warned = False
            return extheat.reading_of(probe.value, probe.unit)
        if probe.stale:
            # Warned once per outage, not once per cycle: a probe that has
            # gone quiet stays quiet, and a line every five minutes for days
            # is how a log stops being read. Re-armed when it reports again.
            if not self._external_probe_stale_warned:
                self._external_probe_stale_warned = True
                _LOGGER.warning(
                    "External heat override %s has not reported for %.0f min "
                    "(limit %.0f); ignoring it until it does. A flue probe "
                    "that stops reporting would otherwise hold heating back "
                    "forever",
                    probe.entity_id,
                    probe.age_minutes if probe.age_minutes is not None else -1.0,
                    probe.max_age_minutes
                    if probe.max_age_minutes is not None
                    else -1.0,
                )
            return None
        self._external_probe_stale_warned = False
        if probe.problem != "not_numeric":
            # not_configured, missing_entity or unavailable: nothing to read.
            return None
        reading = reader.read_state(
            CONF_EXTERNAL_HEAT_ENTITY, max_age_minutes=UNBOUNDED
        )
        if not reading.ok or reading.text is None:
            return None
        return parse_bool(reading.text)

    def _space_demand_kw(self) -> float:
        """Current space-heating standing loss, kW thermal, on the learned split."""
        ctx = getattr(self, "_ctx", self)
        params = ctx._thermal_params
        state = ctx._current_state
        if params.two_zone_enabled:
            u = float(params.upper_floor_heat_loss + params.lower_floor_heat_loss_learned)
        else:
            u = float(params.heat_loss_coefficient)
        return max(0.0, float(u * params.house_heat_loss_scale * (state.room_temperature - state.outdoor_temperature)))
    def _update_external_heat_detection(self) -> None:
        """Fold this interval's observation into the external-heat detector."""
        ctx = getattr(self, "_ctx", self)
        self._external_heat.config = self._external_heat_config()
        # The wood-furnace sensors go through the stale-aware reader: a
        # stalled hot probe would look like an indefinite free fire, which is
        # the expensive failure direction, so staleness maps to absence.
        reader = entry_reader(self.hass, ctx._config, now=dt_util.utcnow)
        # The probes alone: an open-loop seed's planned rise is no outside heat, and its level
        # no measured mix (D12 G1); the two-tank model's own plan state is the one level kept.
        dhw = reader.read(CONF_DHW_TEMP_ENTITY)
        buffer = reader.read(CONF_BUFFER_TANK_TEMP_ENTITY)
        now = dt_util.now()
        room_source.observe_cycle(room_source.states_for(self), reader, now, ctx._current_state.room_temperature, ctx._config)
        observation = ExternalHeatObservation(
            now=now, dhw_temp=dhw.ok_value, buffer_temp=buffer.ok_value,
            commanded_power_kw=self._commanded_power(), measured_power_kw=self._measured_power,
            dhw_max_rise_c_per_h=self._max_pump_rise("dhw"), buffer_max_rise_c_per_h=self._max_pump_rise("buffer"),
            override=self._external_heat_override(reader),
            outlet_temp=reader.read(CONF_VALVE_OUTLET_TEMP_ENTITY).ok_value,
            wood_top=reader.read(CONF_WOOD_TANK_TOP_ENTITY).ok_value,
            wood_bottom=reader.read(CONF_WOOD_TANK_BOTTOM_ENTITY).ok_value,
            hp_tank_temp=tank_levels(ctx._thermal_params.combi_tank_active, dhw, buffer, self._optimization_result
                                     if ctx._thermal_params.two_tank_modelled else None, now)[1],
            space_demand_kw=self._space_demand_kw(), plant=ctx._thermal_params,
            pump_heat_kw=pump_heat_now_kw(self._thermal_model, _interval_measured_heat_kw(self),
                                          ctx._current_state.outdoor_temperature, self._measured_power),
            # The pump's own heat and a cooling mode move a tank with the compressor off (W6).
            **extheat.refused_rises(self._pump_signals, reader.read_bool(
                CONF_DHW_DISINFECTION_SWITCH_ENTITY, max_age_minutes=UNBOUNDED).flag),
        )
        state = self._external_heat.update(observation)
        self._external_heat_active = self._external_heat.suppressing
        if state.active:
            _LOGGER.debug("External heat source active (%s): %s", state.source, "; ".join(state.evidence))
    def _external_heat_forecast(self, n_steps: int) -> np.ndarray | None:
        """Free-heat forecast for the solve, or None when there is nothing.

        The detector's own bounds do the safety work (a hard two-hour
        horizon, a fade, and the measured wood-tank energy); this only turns
        its answer into the array the optimizer takes.
        """
        ctx = getattr(self, "_ctx", self)
        if not extheat.blocking(self._external_heat, boost.extheat_block_ignored(self)):
            return None
        forecast = self._external_heat.forecast_free_heat(
            n_steps,
            ctx._opt_config.time_step_minutes / 60.0,
            # With the wood tank modelled its stored energy is initial state
            # in the solve; budgeting the forecast against it as well would
            # count the same heat twice (issue #40).
            tank_modelled=ctx._thermal_params.two_tank_modelled,
        )
        arr = np.asarray(forecast, dtype=float)
        return arr if bool(np.any(arr > 0.0)) else None
    #: How lopsided the commanded split has to be before one curve owns the
    #: interval. Below it the other channel is a rounding error; between the
    #: two the interval belongs to neither and is dropped.
    _COP_CURVE_SHARE = 0.15

    def _cop_reference_curve(
        self, span: tuple[float | None, heat_energy.Attribution] | None = None
    ) -> tuple[float | None, bool, float | None]:
        """The modelled COP this interval should be judged against, or None.

        Returns ``(cop, dhw_curve, dhw_tank_temp)``, *returned* rather than
        stored: guards sit between this call and ``MeasuredCop.record``, which
        writes all three together, so a stored choice re-pointed the residual
        on every cycle that then folded nothing.

        A hot-water interval is judged against the tank's own lift law, not
        the space curve (v5.3.0, D2-s2-01): against the space curve a healthy
        pump read less efficient on every hot-water interval, a persistent
        shortfall the COP health watch is built to flag. The duty is
        ``heat_energy.cop_duty`` on the interval's attribution, the mode dwell
        where observed, else the commanded split as the pump can serve it, and
        only when the mode was observed, so an install without a mode entity
        stays bit-identical to v5.1.5. ``None`` for a genuine blend
        (``HEATDHW``, ``COOLDHW``): one ratio cannot be attributed to two
        curves. ``span``: a counter span's ``(heat kW, attribution)``, in
        place of this cycle's (#2261).

        #1067: without a measured heat the space reference is the COP the
        plan priced: the commanded inference already carries a harder lift in
        the draw, and lifting the reference too counts it twice. A measured
        heat, or a COP sensor's reading, is judged at the supply it ran at (``flow_meter.space_reference_cop``).
        """
        ctx = getattr(self, "_ctx", self)
        outdoor = ctx._current_state.outdoor_temperature
        bias = self._flow_bias
        heat_kw, a = span or (bias.heat_output_kw, heat_energy.meter_of(self).attribution(self._commanded_split()))
        observed = heat_kw is not None or bias.cop_reading is not None
        space_ref = (space_reference_cop(self._thermal_model, outdoor, observed, bias.last_supply_c), False, None)
        if not self._pump_signals.mode_observed:
            return space_ref
        duty = heat_energy.cop_duty(a, self._COP_CURVE_SHARE)
        if duty == heat_energy.SPACE:
            return space_ref
        if duty == heat_energy.DHW:
            at = dhw_reference_temp(self._thermal_model.params, float(ctx._current_state.dhw_temperature),
                                    observed, bias.last_supply_c)
            return self._thermal_model.compute_cop_dhw(outdoor, at), True, at
        return None, False, None
    def _learn_measured_cop(self, draw: draw_range.DrawRange | None = None) -> None:
        """Fold this interval into the COP learner (``draw``: the running-draw evidence), unless it is turned
        off: then no cycle leaves a counter span clean for it either, so no span folds (#4002)."""
        self._measured_cop.refusal = (self._fold_measured_cop(draw) if learns_cop(getattr(self, "_ctx", self)._config)
                                      else COP_REFUSED_LEARNING_OFF)
    def _fold_measured_cop(self, draw: draw_range.DrawRange | None) -> str | None:
        """Compare measured electrical input with modelled thermal output.

        Without a power entity or a heat counter the COP is a curve fitted to
        a nameplate figure every plan's cost runs through. With either the COP
        scale learns; a measured COP needs metered heat too (``cop_sample``).

        Only intervals where the pump is genuinely running carry information;
        at low duty the measured average is dominated by standby draw.
        Returns the code of the guard that refused the interval, or ``None``
        when it folded.
        """
        ctx = getattr(self, "_ctx", self)
        # #2261: a heat counter folds its COP at the span close, on the two
        # counters' deltas, so a counter is exempt here; its floor is judged there.
        if self._measured_power is None and not heat_energy.meter_of(self).counter:
            return COP_REFUSED_NO_POWER
        bias = self._flow_bias  # read first: an open window moves no measured heat
        heat_kw, cop, observed = bias.heat_output_kw, bias.cop_reading, bias.observed
        if self._learning_frozen(CONF_POWER_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_THERMAL_POWER_ENTITY, CONF_COP_ENTITY,
                                 sample=learning_freeze.space_heat(observed or heat_energy.meter_of(self).counter),
                                 evidence=_space_evidence(self, self._commanded_split(), room_heat=learning_freeze.ROOM_HEAT_EXCLUDED)):
            self._measured_cop.frozen_refusals += 1  # machine_evidence's tally
            return COP_REFUSED_FROZEN

        commanded = self._commanded_power()
        params, measured_heat, priced = ctx._thermal_params, probe_install(ctx._config).reads_cop, self._cop_scale
        # Past the freeze gate (a frozen cycle moves no scale), two things happen. First the held intervals
        # ``MeasuredCop.release`` lets out. Then the scale its heat-ask probe owes this cycle (``owed_scale``;
        # owner ruling D4). An experiment's cycle reads as no interval: its row is never admitted.
        experiment = self._current_action.get("mode") == "system_identification"
        for row in self._measured_cop.release(draw, params, dt_util.now(), measured_heat):
            self._fold_cop_evidence(row.asked_kw, row.drawn_kw, None, row.reference, row.cop_scale)
        if (owed := self._measured_cop.owed_scale(lambda: ctx._config.cop_scale, dt_util.now(), not experiment)) is not None:
            self._apply_cop_scale(owed)
        if refusal := MeasuredCop.judge_floor(commanded, self._measured_power, params, draw, experiment, draw_range.inside_approach(draw) is not None):
            return refusal

        # In the frosting band the shortfall belongs to the defrost derate,
        # which learns from the same signal (defrost.in_frost_band). The
        # shared gate refuses a live defrost (#944); this refuses one that
        # ended earlier in the window, and the whole band when the flag is
        # not observed (none, unreadable, or past its horizon).
        if in_frost_band(ctx._current_state.outdoor_temperature):
            window = self._defrost_window.peek(dt_util.now())
            if not window.observed or window.any_defrost:
                return COP_REFUSED_FROST_BAND

        # #11, extended by #1067: a resistive kW is not the compressor
        # being inefficient, and neither is a capped one. One predicate
        # (``_cop_fold_blocked``), inherited by everything on this tail.
        if _cop_fold_blocked(self):
            return COP_REFUSED_DISTORTED
        if heat_energy.meter_of(self).counter:
            return COP_REFUSED_SPAN_OPEN

        # v4.0.5: without a heat reading this ratio trains the scale only while the pump
        # plausibly runs the plan: outliers are judged against a walking ratio EWMA (a fixed gate
        # deadlocks past it), a draw off the ask on draw_range's evidence; heat skips both.
        row = CopInterval(commanded, cast(float, self._measured_power), self._cop_reference_curve(), priced, dt_util.now())
        ewma = self._measured_cop.walk_ratio(row.ratio)
        if not observed and (refusal := self._measured_cop.judge_ratio(ewma, row, params, draw, measured_heat)):
            return refusal
        return self._fold_cop_evidence(commanded, row.drawn_kw, heat_kw, row.reference, observed_cop=cop)

    def _fold_cop_evidence(
        self, commanded: float, electrical_kw: float, heat_kw: float | None,
        reference: tuple[float | None, bool, float | None], read_scale: float | None = None,
        *, observed_cop: float | None = None,
    ) -> str | None:
        """The COP fold's tail on one interval's evidence: a cycle's, a counter span's, or a held one's read at ``read_scale``;
        ``observed_cop``, a COP sensor's figure for it, which answers alone where one is configured (#4002)."""
        install = probe_install(_ctx_of(self)._config)
        modelled_cop, cop_curve_dhw, cop_dhw_temp = reference
        if modelled_cop is None:
            # A genuinely blended interval: one ratio cannot be attributed to
            # either curve, and guessing puts a DHW-shaped error into the
            # space multiplier every plan's cost runs through.
            return COP_REFUSED_BLENDED
        if modelled_cop <= 0.1:
            return COP_REFUSED_MODELLED
        if (measured := install.cop_sample(observed_cop if install.cop_sensor else heat_kw, bool(cop_curve_dhw))) is None:
            return COP_REFUSED_NO_COP if install.cop_sensor else COP_REFUSED_NO_HEAT

        # ``cop_scale`` multiplies the *nameplate* curve and ``modelled_cop``
        # already carries it, so the target is the current scale times the
        # observed correction; the correction alone makes 1.0 the only fixed
        # point. ``cop_evidence`` owns both inferences.
        observed_cop, target_scale = cop_evidence(
            modelled_cop, commanded, electrical_kw, heat_kw, self._cop_scale if read_scale is None else read_scale, observed_cop
        )
        if not np.isfinite(observed_cop) or observed_cop <= 0.1:
            return COP_REFUSED_OBSERVED

        self._apply_cop_scale(cop_scale_step(self._cop_scale, target_scale, COP_LEARNING_ALPHA, COP_LEARNING_MAX_STEP))
        self._cop_samples += 1
        _LOGGER.debug(
            "Learned COP: commanded %.2f kW drew %.2f kW, implying COP %.2f "
            "against a modelled %.2f; scale now %.3f (%d samples)",
            commanded, electrical_kw, observed_cop, modelled_cop, self._cop_scale, self._cop_samples,
        )
        if read_scale is not None:
            return None  # a held interval trains the scale alone: the tail below reads THIS cycle's draw, ask and outdoor
        # #12: a measured sample, vetted on this path for frost, immersion, freezes and
        # low duty, feeds the health watch; an inference or estimate trains the scale alone.
        if measured:
            self._measured_cop.record(observed_cop, cop_curve_dhw, cop_dhw_temp, dt_util.now())
            self._observe_cop_health(float(observed_cop), cop_curve_dhw, install.cop_sensor)
        # #17 (gated): and the capacity envelope, for the same reason.
        self._fold_capacity_envelope(float(observed_cop), heat_kw)
        return None
    def _input_health_view(self) -> InputHealthView:
        """Diagnostics for the input watchdog, published as entity attributes."""
        health = self._input_health
        if health is None:
            return {
                "input_health": "unknown",
                "stale_inputs": [],
                "input_problems": [],
                "problem_inputs": [],
                "problem_messages": [],
                "input_ages_minutes": {},
                "learners_frozen": False,
                "learner_freeze_reason": None,
            }
        reason = self._learner_freezes.last
        return {
            "input_health": stale_summary(health),
            "stale_inputs": health.stale_keys,
            "input_problems": health.details(),
            "problem_inputs": health.problem_entity_ids,
            "problem_messages": health.problem_messages(),
            "input_ages_minutes": health.ages(),
            "input_ages_at": health.read_at,
            "learners_frozen": reason is not None,
            "learner_freeze_reason": reason,
        }

    def _current_weather(self) -> tuple[float, float]:
        """Current wind speed (m/s) and precipitation (mm/h) for simulation."""
        now = dt_util.utcnow()
        return current_weather(self._weather_forecast, now)

    def _buffer_cooling_bounds(self) -> tuple[float, float]:
        """Plausible cooling-rate range for *this* tank, C/h.

        Volume-dependent, because UA follows surface area while the rate is
        UA/C: a big accumulator loses proportionally far less than a small
        buffer. The flat bounds this replaced floored a 750 L tank around
        17 W/K when a real one is nearer 2, so the learner could never reach
        the truth however long it ran.
        """
        return buffer_cooling_rate_bounds(
            getattr(self, "_ctx", self)._thermal_params.buffer_tank_volume
        )

    @_refuses_non_finite
    def _apply_buffer_cooling_rate(self, rate: float) -> None:
        """Clamp a buffer cooling rate to a plausible range and push it out."""
        low, high = self._buffer_cooling_bounds()
        self._buffer_cooling_rate = float(np.clip(rate, low, high))
        _publish_params(self, buffer_cooling_rate=self._buffer_cooling_rate)

    @_refuses_non_finite
    def _apply_house_heat_loss_scale(self, scale: float) -> None:
        """Clamp the house heat loss correction and push it to the model."""
        self._house_heat_loss_scale = float(np.clip(scale, HOUSE_HEAT_LOSS_SCALE_MIN, HOUSE_HEAT_LOSS_SCALE_MAX))
        _publish_params(self, house_heat_loss_scale=self._house_heat_loss_scale)

    @_refuses_non_finite
    def _apply_lower_floor_loss_ratio(self, ratio: float) -> None:
        """Clamp the learned zone split and push it to the model."""
        self._lower_floor_loss_ratio = float(np.clip(ratio, LOWER_FLOOR_LOSS_RATIO_MIN, LOWER_FLOOR_LOSS_RATIO_MAX))
        _publish_params(self, lower_floor_loss_ratio=self._lower_floor_loss_ratio)

    def _void_heat_loss_learners(self, learners: Sequence[str], why: str) -> bool:
        """The one void path (a zone-sensor swap, the reset action): each named learner to 1.0, no samples."""
        if HEAT_LOSS_LEARNERS[0] in learners:
            self._apply_house_heat_loss_scale(DEFAULT_HOUSE_HEAT_LOSS_SCALE)
            self._house_heat_loss_samples = 0
            reset_joint_gains_moments(self)
        if HEAT_LOSS_LEARNERS[1] in learners:
            self._apply_lower_floor_loss_ratio(DEFAULT_LOWER_FLOOR_LOSS_RATIO)
            self._lower_floor_loss_samples = 0
        for learner in learners:
            _LOGGER.warning("Learned %s reset to the configuration: %s", learner, why)
        return bool(learners)

    async def async_reset_heat_loss_learners(self, learners: Sequence[str] = HEAT_LOSS_LEARNERS) -> None:
        """The reset action: void ``learners`` and save; the button and the service refresh."""
        await self._thermal_learning_store.async_wait_for_read()
        self._void_heat_loss_learners(learners, "reset on request")
        await self._async_save_thermal_learning()

    def _heat_loss_anchors(self) -> dict[str, Any]:
        """The ``_HEAT_LOSS_ANCHOR_KEYS`` as the configuration in force writes them."""
        ctx = getattr(self, "_ctx", self)
        return heat_loss_anchors(
            ctx._thermal_params, ctx._config, heat_energy.meter_of(self).earned, self._lower_floor_loss_ratio
        )

    def _reanchor_house_heat_loss_scale(self, stored: Mapping[str, Any]) -> bool:
        """Re-express the learned scale and ratio against the UA now configured.

        Restoring corrections fitted against other nameplates verbatim left
        the model up to 1.94x wrong (#86), re-expressing the scale alone
        mis-split the zones (#2239). The law is ``reanchor_heat_loss``'s, on
        the nameplates ``heat_loss_anchor_pair`` reads from the stored anchors:

        * **Threshold gate.** Below a ``fabric_learning.HOUSE_LOSS_MAX_STEP`` change of the
          total and of the nameplate split the store is kept verbatim: below
          convergence the law is a measured regression against today's
          behaviour on exactly that path (the 30-hop walk), and the learner's
          EWMA closes a small edit on its own.
        * **Clamp means reset.** A re-anchored value outside its bounds
          cannot be expressed against the new nameplate: reset that learner
          explicitly and log it. Clipping onto a bound instead lets the next
          edit read that bound as the learner's own signal.

        A basis earlier than the one in force (G-ID-3: a power meter added, or
        a measured heat earned, ``_async_earn_heat_basis``) voids both
        learners' evidence, so the law runs at zero confidence. A stored
        ``measured_heat`` restores the earned basis first. A changed zone
        sensor voids its learner (``heat_loss_entity_voids``) first, the stored total
        re-expressed at the voided ratio so the law cannot write it back. Returns
        whether the stored state changed, so callers can gate the one write."""
        heat_energy.meter_of(self).restore_basis(stored.get("house_heat_loss_basis"))
        ratio_was, lower_then = self._lower_floor_loss_ratio, finite_float(stored.get("lower_floor_loss_anchor"), 0.0)
        swapped = self._void_heat_loss_learners(heat_loss_entity_voids(stored, self._heat_loss_anchors()), "its zone sensor changed")
        anchor = finite_float(stored.get("house_heat_loss_anchor"), 0.0) - lower_then * (ratio_was - self._lower_floor_loss_ratio)
        learned = reanchor_learned(
            HeatLossLearned(self._house_heat_loss_scale, self._house_heat_loss_samples,
                            self._lower_floor_loss_ratio, self._lower_floor_loss_samples),
            (anchor, lower_then), stored.get("house_heat_loss_basis"), self._heat_loss_anchors(),
        )
        if learned is None:
            # Below the gate, or a pre-fix store with no anchor to re-express,
            # which the caller adopts on its next save.
            return swapped
        self._house_heat_loss_samples, self._lower_floor_loss_samples = learned.scale_samples, learned.ratio_samples
        self._apply_house_heat_loss_scale(learned.scale)
        self._apply_lower_floor_loss_ratio(learned.ratio)
        return True

    async def _async_learn_buffer_cooling(self, buffer_temp: float) -> None:
        """Refine the buffer tank standby loss from quiet decay.

        Identical in form to the DHW cooling learner: an idle interval pins the
        time constant through ``UA/C = -ln(ΔT_end / ΔT_start) / Δt``, and the
        result is folded in as a lower envelope because every contaminating
        effect (a space heating call drawing from the tank) can only make the
        tank look leakier than it is.
        """
        now = dt_util.now()
        heating = planned_draw_runs(float(self._current_action.get("power", 0.0)))

        previous_temp = self._last_buffer_temp_sample
        previous_time = self._last_buffer_sample_time
        heated = self._buffer_heating_since_sample or heating

        self._last_buffer_temp_sample = buffer_temp
        self._last_buffer_sample_time = now
        self._buffer_heating_since_sample = heating

        # An interval that is only *partly* externally heated does not look
        # like an outlier — it looks like a tank that cooled unusually slowly,
        # and BUFFER_COOLING_ALPHA_UP absorbs it rather than rejecting it. So
        # this learner in particular has to be told, not left to infer.
        frozen = self._learning_frozen(CONF_BUFFER_TANK_TEMP_ENTITY, evidence=learning_freeze.EXCLUDED_ROOM_EVIDENCE)
        if frozen:
            self._learner_freezes.note_freeze("buffer", frozen)
            return

        # With a mixing valve the tank is a store the house draws on while the
        # pump is off — that is the feature — so a pump-off interval is not
        # quiet decay, and reading the draw as standby loss would creep the
        # learned rate toward its ceiling and quietly price storage off the
        # table. There is no interval this learner can trust in a throttling
        # mode; the volume-derived prior (or an explicitly configured rate)
        # stands instead.
        if mixing_valve.is_throttling(getattr(self, "_ctx", self)._thermal_params.mixing_valve_mode):
            return

        if previous_temp is None or previous_time is None or heated:
            return

        dt_h = utc_elapsed_seconds(now, previous_time) / 3600.0
        fold = fold_buffer_cooling(
            self._buffer_cooling_rate, previous_temp, buffer_temp, dt_h, self._buffer_cooling_bounds(),
            getattr(self, "_ctx", self)._thermal_params.buffer_room_temp)
        if fold is None:
            return
        observed, rate = fold
        self._apply_buffer_cooling_rate(rate)
        self._buffer_cooling_samples += 1

        _LOGGER.debug(
            "Learned buffer cooling: %.2f°C→%.2f°C over %.2fh gives %.2f °C/h, "
            "model now %.2f °C/h (%d samples)",
            previous_temp,
            buffer_temp,
            dt_h,
            observed,
            self._buffer_cooling_rate,
            self._buffer_cooling_samples,
        )
        await self._async_save_thermal_learning()

    def _close_fabric_interval(self) -> FabricInterval | None:
        """Close the elapsed interval for both fabric learners; advance the baseline.

        The one place it moves (``FabricInterval``). ``None`` -- no sample this cycle
        for either -- without a baseline or a trustworthy power, or outside the interval bounds.

        The action that governed the elapsed interval is the one in
        ``_current_action`` *right now*: the learners run before this cycle's
        optimization replaces it, so it still holds what the pump was told at
        the previous cycle -- exactly the interval being replayed. The old
        snapshot taken a cycle earlier was one action further back, and under
        bang-bang price scheduling that off-by-one injected a spurious residual
        an order of magnitude above the learning signal. The power is
        ``_interval_space_power``'s (v4.0.5), whose ``None`` skips the interval:
        a skipped one loses convergence, a wrong power replayed corrupts a persisted parameter.
        """
        now = dt_util.now()
        previous_state, previous_time = self._last_house_sample, self._last_house_sample_time
        power = self._interval_space_power()
        # Snapshot for the next interval before any early return, so a rejected
        # sample does not poison the following one with a stale baseline.
        self._last_house_sample = replace(_ctx_of(self)._current_state)
        self._last_house_sample_time = now
        rooms.advance(self, _ctx_of(self)._thermal_params.two_zone_enabled)  # with the baseline, F1
        if previous_state is None or previous_time is None or power is None:
            return None
        dt_h = utc_elapsed_seconds(now, previous_time) / 3600.0
        if dt_h < HOUSE_LOSS_MIN_SAMPLE_HOURS or dt_h > HOUSE_LOSS_MAX_SAMPLE_HOURS:
            return None
        return FabricInterval(previous_state, previous_time, now, dt_h, power)

    async def _async_learn_house_heat_loss(
        self, interval: FabricInterval | None, span_heat_kw: float | None = None
    ) -> bool:
        """Correct the house heat loss coefficient from prediction error.

        A heated house rarely coasts, so this replays the elapsed interval
        through the model the optimizer uses, on the power actually drawn or
        the heat a meter measured, and attributes what the model does not
        explain (slab, sun, internal gains, wind and rain included) to the
        heat loss. Dark intervals only (#2223): a sunlit residual would settle
        the aperture's error into the heat loss, at a value that looks
        converged.

        The Newton step is :func:`fold_house_heat_loss`'s, a multiplicative scale on
        the configured coefficient: the right shape for two zones with one indoor
        sensor. ``interval`` is the one ``_close_fabric_interval`` closed for
        both fabric learners, or a closed counter span with its measured
        ``span_heat_kw``, whose gates held on every cycle
        (``_async_learn_heat_span``). Returns whether this cycle's gates leave
        a span clean (:func:`_replay_gate`).
        """
        ctx = getattr(self, "_ctx", self)
        observed = ctx._current_state.room_temperature
        # #2508: no room entity is the raw freeze, so it ranks before the
        # ventilation pass-through below and leaves no counter span clean.
        raw = learner_room_unread(ctx._config, rooms.whole_since(self, ctx._thermal_params.two_zone_enabled)) or self._learning_frozen(
            CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_THERMAL_POWER_ENTITY,
            sample=learning_freeze.Sample.SPACE_HEAT,
            evidence=_space_evidence(self, self._commanded_split(), room_heat=learning_freeze.ROOM_HEAT_ACCOUNTED))
        heat_kw, clean, frozen, fold = _replay_gate(self, interval, span_heat_kw, raw)
        # "ventilation" is the one reason to look past: the detector below
        # clears it and needs the residual to see the window close. Any other
        # reason makes the residual untrustworthy, detector included.
        vent_only = frozen == "ventilation"
        if frozen and not vent_only:
            self._learner_freezes.note_freeze("house", frozen)
            return log_skip(clean, "house heat loss", "frozen (%s)", frozen)

        if interval is None or observed is None:
            return log_skip(clean, "house heat loss", "%s", "no room reading" if interval else "no space interval (hot water, heater or power unread)")
        previous_state, previous_time, now, dt_h, previous_power = interval

        outdoor = previous_state.outdoor_temperature
        # Same zone as the residual, or the Newton step is taken about a temperature
        # difference the residual does not describe; one params read spans the await.
        params = ctx._thermal_params
        driving_temp = _learned_zone_temperature(previous_state, params)
        delta_t = driving_temp - outdoor
        if delta_t < HOUSE_LOSS_MIN_DELTA:
            return log_skip(clean, "house heat loss", "indoor-outdoor %.1f K below %s K", delta_t, HOUSE_LOSS_MIN_DELTA)

        predicted_state = await _replay_fabric(self, interval, heat_kw, "House heat loss")
        if predicted_state is None:
            return log_skip(clean, "house heat loss", "the replay failed")

        # Compare like with like: in two-zone mode the indoor sensor is the upper floor, not the
        # area-weighted average (+0.53 K systematic residual at a 1.5 K split).
        predicted_room = _learned_zone_temperature(predicted_state, params)
        residual = observed - predicted_room
        if not np.isfinite(residual):
            return clean

        # #26, #2241, #2261: feed the open-window detector per cycle before rejection guards, with heat and sun.
        vent_changed = span_heat_kw is None and self._vent_cusum.update(now, float(residual), (
            previous_power * dt_h, (previous_state.solar_radiation or 0.0) * dt_h / 1000.0))
        if vent_changed:
            _LOGGER.info(
                "Open-window detector %s (stat %.2f)",
                "tripped" if self._vent_cusum.tripped else "released",
                self._vent_cusum.stat,
            )
            await self._async_save_thermal_learning()
        if vent_only:
            # The detector has been fed; the learner itself stays frozen
            # until the window closes.
            self._learner_freezes.note_freeze("house", "ventilation")
            return clean
        if not fold:
            return clean
        if _loss_residual_rejected(residual, "house heat loss"):
            return clean

        # T4b (#36 #53): sunny intervals inform solar aperture; dark ones (#2223) feed internal gains.
        self._fold_solar_aperture(previous_state, residual, dt_h)
        if is_sunlit_interval(previous_state.solar_radiation):
            return log_skip(clean, "house heat loss", "sunlit interval")
        step = fold_house_heat_loss_step(
            joint_gains_moments(self), self._house_heat_loss_scale, self._internal_gains_profile,
            params, previous_time, residual, delta_t, dt_h,
            joint_enabled=ctx._config.internal_gains_learning_enabled and self._learning_frozen(
                CONF_INDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.OCCUPANCY,
                evidence=room_source.occupancy_evidence(room_source.states_for(self))) is None,
            fallback=(lambda: self._fold_internal_gains(previous_time, previous_state, residual, dt_h),
                      lambda: self._internal_gains_profile),
        )
        if step is None:
            return clean
        target_scale, new_scale, self._internal_gains_profile = step
        self._apply_house_heat_loss_scale(new_scale)
        self._house_heat_loss_samples += 1
        room_source.fold_coefficient(room_source.states_for(self), ctx._config, params, residual, _zone_capacity(params), dt_h)

        _LOGGER.debug(
            "Learned house heat loss: residual %.3f°C over %.2fh at ΔT=%.1f°C "
            "suggests scale %.3f, model now %.3f (%d samples)",
            residual,
            dt_h,
            delta_t,
            target_scale,
            self._house_heat_loss_scale,
            self._house_heat_loss_samples,
        )
        if self._house_heat_loss_samples % 10 == 0:
            await self._async_save_thermal_learning()
        return clean
    async def _async_learn_interval(self, prior: ThermalState, *, slab_unsensed: bool) -> float | None:
        """The elapsed interval's learners; the slab seed.

        The interval is closed once, before either fabric learner (``FabricInterval``,
        #2249); closing it advances the baseline, so its time is read first.
        ``slab_unsensed``: the slab advanced from ``prior`` (`_propagated_slab`), else
        ``None``. A heat counter's span folds last, on every learner's gates (#2261).
        """
        prior_at, opening = self._last_house_sample_time, self._last_house_sample
        interval = await _closed_carrying_lower_zone(self)
        await _observe_hybrid_interval(self, interval, opening, prior_at)
        clean = {"lower": await self._async_learn_lower_floor_loss(interval)}
        clean["house"] = await self._async_learn_house_heat_loss(interval)

        # Observed COP (a power entity only), saved on the house learner's
        # every-10-samples cadence: both share the thermal learning store.
        cop_samples_before = self._cop_samples
        self._learn_measured_cop(self._accuracy.draw)
        clean["cop"] = self._measured_cop.refusal == COP_REFUSED_SPAN_OPEN
        await _async_learn_heat_span(self, clean)
        if self._cop_samples // 10 != cop_samples_before // 10:  # a release can fold several
            await self._async_save_thermal_learning()
        await boost.persist_room_source(self, self.effective_config, throttle=True)
        return await _propagated_slab(self, prior, prior_at, interval) if slab_unsensed else None

    async def _async_learn_lower_floor_loss(
        self, interval: FabricInterval | None, span_heat_kw: float | None = None
    ) -> bool:
        """Redistribute the heat loss between the two zones (item 31).

        Only reachable with a real lower-floor sensor: without one the lower zone is
        the floor return-water estimate, derived from the slab's own sensor, so it
        would fit the model's own prior. Frozen with no indoor entity, as the house
        learner is (``learner_room_unread``): the replay couples the lower zone to an
        upper one started at the house state, the 21.0 stand-in. Item 30 makes it measurable.

        The split, not the level. ``house_heat_loss_scale`` multiplies both zones
        and is fitted from the upper one; this ratio multiplies only the lower.
        Two parameters against two independent measurements, so neither can
        absorb the other's error and drift.

        Same Newton step as the house learner, taken about the lower zone:
        predicted lower-zone change is linear in its own U with slope
        ``-(T_lower - T_out)·Δt / C_lower``, over the house learner's ``interval``,
        or its counter span with ``span_heat_kw`` (the house learner's contract).
        """
        ctx = getattr(self, "_ctx", self)
        params = ctx._thermal_params
        observed = ctx._current_state.lower_floor_temperature

        if not params.two_zone_enabled or not ctx._config.lower_floor_temp_entity:
            return False
        heat_kw, clean, frozen, fold = _replay_gate(self, interval, span_heat_kw, learner_room_unread(
            ctx._config, rooms.whole_since(self, params.two_zone_enabled)) or self._learning_frozen(
            CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_LOWER_FLOOR_TEMP_ENTITY, CONF_THERMAL_POWER_ENTITY,
            sample=learning_freeze.Sample.SPACE_HEAT,
            evidence=_space_evidence(self, self._commanded_split(), room_heat=learning_freeze.ROOM_HEAT_ACCOUNTED),
        ))
        if frozen:
            self._learner_freezes.note_freeze("lower", frozen)
            return clean
        if interval is None or observed is None or not fold:
            return clean
        previous_state, dt_h = interval.state, interval.dt_h
        delta_t = previous_state.lower_floor_temperature - previous_state.outdoor_temperature
        # #2223: the same dark gate; the lower replay carries the same sun term.
        if delta_t < HOUSE_LOSS_MIN_DELTA or is_sunlit_interval(previous_state.solar_radiation):
            return clean

        # Same physics as the solve when #53 is on; inert when off.
        predicted_state = await _replay_fabric(self, interval, heat_kw, "Lower floor loss")
        if predicted_state is None:
            return clean

        residual = observed - predicted_state.lower_floor_temperature
        if not np.isfinite(residual):
            return clean
        if _loss_residual_rejected(residual, "lower floor loss"):
            return clean

        base_u = params.lower_floor_heat_loss * self._house_heat_loss_scale
        capacity = params.lower_floor_thermal_mass
        step = learner_newton_step(
            self._lower_floor_loss_ratio,
            base_u, capacity, residual, delta_t, dt_h,
            trust_region=_LEARNER_TRUST_REGION,
            alpha=HOUSE_LOSS_ALPHA,
        )
        if step is None:
            return clean
        target_ratio, new_ratio = step
        self._apply_lower_floor_loss_ratio(new_ratio)
        self._lower_floor_loss_samples += 1

        _LOGGER.debug(
            "Learned lower floor loss split: residual %.3f°C over %.2fh at "
            "ΔT=%.1f°C suggests ratio %.3f, model now %.3f (%d samples)",
            residual,
            dt_h,
            delta_t,
            target_ratio,
            self._lower_floor_loss_ratio,
            self._lower_floor_loss_samples,
        )
        if self._lower_floor_loss_samples % 10 == 0:
            await self._async_save_thermal_learning()
        return clean

    def _check_pump_mode_expired(self) -> None:
        """Say so when the mode entity has gone quiet long enough to stop acting.

        The expiry itself is the safety fix -- an unbounded ``last_good`` left
        a dead mode entity suppressing a channel for the life of the install.
        But expiring silently trades one invisible state for another: the
        integration would go back to planning heat while the pump may well
        still be in the mode it was last seen in. This is the half the user
        can act on, by fixing or clearing the entity.
        """
        expired = (
            self._pump_signals.mode_source == pump_signals.MODE_SOURCE_EXPIRED
        )
        if expired == self._pump_mode_expired_notice:
            return
        self._pump_mode_expired_notice = expired
        if not expired:
            try:
                ir.async_delete_issue(self.hass, DOMAIN, "pump_mode_unreadable")
            except Exception as err:  # noqa: BLE001 - clearing is best-effort
                _LOGGER.debug("Could not clear the mode notice: %s", err)
            return
        _LOGGER.warning(
            "The heat pump's operating mode entity has been unreadable for "
            "over %.0f min; the mode it last reported (%s) has stopped "
            "acting and the plan is back to assuming full capability",
            MODE_LAST_GOOD_MAX_AGE_MINUTES,
            self._pump_mode_last_good.label
            if self._pump_mode_last_good is not None
            else "unknown",
        )
        _create_issue(
            self.hass,
            DOMAIN,
            "pump_mode_unreadable",
            is_fixable=False,
            # Derived from the live reading, so it is re-raised for as long
            # as the entity stays unreadable and clears the moment it returns.
            severity=ir.IssueSeverity.WARNING,
            # One text per mode: the label is English (``ModeCapability.text_key``).
            translation_key=f"pump_mode_unreadable_{(self._pump_mode_last_good or FULL_CAPABILITY).text_key}",
            translation_placeholders={"hours": f"{MODE_LAST_GOOD_MAX_AGE_MINUTES / 60.0:.0f}"},
        )

    def _dhw_effective_windows(self, days: int = 0) -> list[Any]:
        """Demand windows the optimizer plans against, today or ``days`` on, as it binds them (#4242)."""
        ctx, now = getattr(self, "_ctx", self), dt_util.now()
        holidays = away_mode.holiday_dates(self.hass, ctx._config.holiday_calendar_entity, now)
        return windows_in_force(ctx._thermal_params, self._optimization_result, now, holidays, days, binding=True)

    def _dhw_in_demand_window(self) -> bool:
        """Whether hot water is required right now."""
        return hour_in_windows(
            _dhw_current_hour(), self._dhw_effective_windows()
        )

    def _dhw_next_window_in_hours(self) -> float | None:
        """Hours until the next DHW demand window opens (0 if inside one)."""
        hours = hours_until_next_window(
            dt_util.now(), self._dhw_effective_windows(), self._dhw_effective_windows(1)
        )
        return round(hours, 2) if hours is not None else None

    async def _async_update_data(self) -> Payload:
        """Fetch data and run optimization."""
        if self._skip_solve_once:
            # Consume the flag FIRST: no exception below may leave it
            # latched, or every later cycle would skip its solve too.
            self._skip_solve_once = False
            return await self._async_first_refresh_light()
        # #237: the handle ``async_shutdown`` cancels; dropped in the finally
        # below, because on the inline path it is the CALLER's task (#533).
        self._refresh_task = asyncio.current_task()
        try:
            await self._async_read_inputs()

            if self._mode in (MODE_AUTO, MODE_ECONOMY):
                if solve_gate.reads_ahead(self.data, self._thermal_view()["reading_ok"]):
                    await _publish_uncycled(self)  # THE READS AHEAD (solve_gate)
                solve_gate.gate_for(self).reason = await self.async_run_optimization()
            elif self._mode in (MODE_COMFORT, MODE_BOOST, MODE_OFF):
                boost.adopt_plan(self, self._fixed_mode_action())

            # #237: everything below writes to the world, and a plan cut
            # before a reload must not land on the instance that replaced us.
            if self._entry_released:
                _LOGGER.debug("Shutdown requested mid-cycle; not actuating")
                return self._build_data_dict()

            await self._actuate_plan()

            # #3616 phase 3a, before the pairing replaces the settled interval's split.
            await _best_effort_cycle_step(lambda: room_record.async_note_and_refresh(self, dt_util.now(), rooms.readings_of(self), room_record.House(_ctx_of(self)._current_state.outdoor_temperature, self._floor_return_temp,
                self._measured_power, heat_energy.meter_of(self).served_space_alone((self._pending_prediction or {}).get("split"))), lambda history: _await_off_loop(self.hass, room_record.identifiability_report, history)), "Room history skipped: %s")
            # Close the loop: pair the previous interval's prediction with what
            # actually happened, accumulate energy, and train the derate.
            # #1644 (D1-s2-91): each step owns its own failure.
            await _best_effort_cycle_step(self._record_accuracy, "Accuracy pairing skipped: %s")
            await _best_effort_cycle_step(
                self._track_realised_peak, "Realised-peak tracking skipped: %s"
            )
            await _best_effort_cycle_step(
                self._async_save_accuracy, "Accuracy save skipped: %s"
            )
            await _best_effort_cycle_step(
                self._async_save_energy_totals, "Energy-total save skipped: %s"
            )

            # T4a #42: the learners' insurance — weekly snapshot, daily
            # bias check, and the rollback when drift proves itself on
            # healthy inputs. Never allowed to break the cycle.
            await _best_effort_cycle_step(
                self._async_watch_learning_drift, "Snapshot heartbeat skipped: %s")

            self._next_optimization = utc_shift(dt_util.now(), timedelta(
                minutes=_ctx_of(self)._config.optimization_interval
            ))

            return await _with_sensor_advisor(self, self._build_data_dict())
        except (UpdateFailed, ConfigEntryAuthFailed):
            # #216 (D10-09): the raiser — the Tibber outage latch — already
            # logged this failure once, at the severity its state machine
            # chose (ERROR on the transition, DEBUG after). Re-logging it
            # here, with a traceback, on every poll defeated the latch: a
            # day-long outage printed the same ERROR on every cycle.
            raise
        except Exception as err:
            _fail_update_held(err)
        finally:
            self._refresh_task = None
            if not self._entry_released:  # a cycle that raised before its step tail still follows (#3897)
                await _best_effort_cycle_step(functools.partial(self._legionella.follower.async_follow_missed, pump_arbiter.state_for(self).tail_lock), "Disinfection follower skipped: %s")
            if solve_gate.take_trailing(solve_gate.gate_for(self)) and not self._entry_released:
                self.entry.async_create_background_task(self.hass, self.async_refresh(), name=f"{DOMAIN}_refresh", eager_start=False)  # direct, once this returns: a debouncer running it holds its lock till then

    async def _actuate_plan(self) -> None:
        """The cycle's and the duty toggle's writes: overlay on the plan base, action, then the step tail."""
        self._overlay_boost()
        await self._apply_action()
        # After _apply_action, so a failed write never blocks the primary actuation.
        async with pump_arbiter.state_for(self).tail_lock:
            await self._async_step_tail()

    async def async_apply_held(self) -> None:
        """A timed duty switch's toggle: actuate and publish the plan in hand (N-solve-recompute)."""
        if self._entry_released or not solve_gate.overlay_only(solve_gate.gate_for(self), self._refresh_task is not None, boost.plan_base(self)):
            return await self.async_request_refresh()
        await self._actuate_plan()
        await _publish_uncycled(self)

    async def async_request_refresh(self) -> None:
        """Request a refresh; one landing on a running solve or refresh follows it (D1-s1-03)."""
        if not solve_gate.absorb_request(solve_gate.gate_for(self), self._refresh_task is not None):
            await super().async_request_refresh()

    async def _async_read_inputs(self) -> None:
        """Every refresh's reads, in order: sensors, prices, weather, irradiance, price shape."""
        await self._update_current_state()
        # Raises UpdateFailed once no published price covers now -- see _fetch_tibber_prices.
        recovered = await self._fetch_tibber_prices()
        issues.log_price_recovered(recovered, self.last_update_success)
        await self._fetch_weather_forecast()
        # Open-Meteo irradiance, if selected. Deliberately after the weather
        # fetch: it overrides whatever irradiance the weather entity supplied.
        await self._fetch_solar_forecast()
        # Fold any newly complete price day into the learned diurnal shape,
        # which is what fills the horizon past the published data.
        await self._async_learn_price_shape()

    async def _async_first_refresh_light(self) -> Payload:
        """The setup-time refresh: publish something valid without solving.

        Runs once per setup, when ``async_setup_entry`` set ``_skip_solve_once``,
        after the session restore; the background refresh setup schedules solves.

        * After an in-process reload, the plan the unload handler passed through
          ``_reload_handover``, its ages recomputed and nothing fetched (an options
          save must not wait on Tibber) -- unless it was published under another
          away override than the restored one: the reload cancelled that solve.
        * Otherwise the cheap reads run (sensors, prices, weather) and the payload
          is built without a plan, so the solve's dependents (actuation, accuracy
          pairing, drift heartbeat) wait for the background refresh. It carries
          the first-solve marker, bounded by one update interval (``solve_gate``).
        """
        handover, self._reload_handover = self._reload_handover, None
        await boost.session_restored(self)
        if handover is not None and away_mode.published_under(self._away_state, handover):
            _LOGGER.debug(
                "First refresh republishes the pre-reload plan; the real "
                "solve follows in the background"
            )
            return _republish_handover_ages(self, handover)

        try:
            await self._async_read_inputs()
            _LOGGER.debug(
                "First refresh completed without a solve; the real solve "
                "follows in the background"
            )
            return solve_gate.mark_first_solve_pending(self._build_data_dict(), self.update_interval)
        except (UpdateFailed, ConfigEntryAuthFailed):
            raise  # #216, as in _async_update_data: the price latch logged it once
        except Exception as err:
            _fail_update_held(err)

    def _solve_hubs(
        self, n_steps: int, *, banded: bool, band: draw_range.SolveBand | None = None
    ) -> tuple[OptimizationConfig, ThermalParameters, ThermalState]:
        """Private copies of the three hubs with this moment's solve values.

        The hubs keep what the user configured and the sensors read; every
        value a solve plans with on top of that -- the grid-cost settings
        an options change or a live entity can move, the learned comfort
        weight and corrections, the holiday calendar, the hot-water plan's
        inputs, the burn and the peak guard -- goes into the copies (#1736).
        ``banded`` adds the away setback and economy's and an open window's
        widened floor. The card's what-if passes it only while away, so a
        setback is in the price and a house that is not away is unchanged.
        Deep copies, so the process worker and the in-process fallback alike
        share no mutable state with the event loop (#240).
        """
        ctx = getattr(self, "_ctx", self)
        now = dt_util.now()
        tariff = self._capacity_tariff()
        threshold = self._peak_tracker.threshold_kw(tariff)
        # Post-outage recovery (#22): every neighbour restarts at once, so
        # the fresh-month "no reference yet" free pass is exactly wrong now.
        # Force the peak term active by pricing from zero when the threshold
        # would otherwise be infinite.
        if self._outage_recovery_active(now) and not np.isfinite(threshold):
            threshold = 0.0
        config_bands: dict[str, float] = {}
        dhw_bands: dict[str, float] = {}
        if banded:
            config_bands, dhw_bands = away_mode.solve_bands(
                ctx._opt_config, ctx._thermal_params, self._away_state,
                self._floor_widening(),
            )
        config = replace(
            copy.deepcopy(ctx._opt_config),
            **_tariff_fields(tariff, threshold),
            price_risk_lambda=ctx._config.price_risk_lambda,
            baseline_load_kw=self._baseline_house_load(n_steps),
            cycling_cost=self._effective_cycling_cost(),
            **duty_switch.planner_fields(self, ctx._config),
            # The optimizer prices surplus consumption at this; an
            # entity-supplied compensation can change between runs.
            pv_export_price=self._pv_export_price(),
            comfort_weight=self._comfort_weight(),
            holiday_dates=away_mode.holiday_dates(
                self.hass, ctx._config.holiday_calendar_entity, now,
            ),
            **config_bands,
        )
        params = replace(
            copy.deepcopy(ctx._thermal_params),
            **dhw_bands,
            **self._model_corrections(now),
            **self._dhw_plan_fields(now),
            **_band_fields(band or _solve_band(self._accuracy.draw, ctx._thermal_params, ctx._config)),
        )
        state = replace(
            copy.deepcopy(ctx._current_state),
            external_heat_active=self._external_heat_active and not extheat.ignore_effective(
                self._external_heat, boost.extheat_block_ignored(self)),
            # T2: the live guard's suppression and the post-outage DHW queue
            # both ride the same discretionary-DHW gate in the solve (#7/#22).
            peak_guard_active=self._peak_guard.suppressing
            or self._outage_dhw_hold(now, params.dhw_min_temp),
        )
        return config, params, state

    def _floor_widening(self) -> tuple[float, ...]:
        """Economy's wider band, then #26's (gated) open-window relax: while
        a window is detected open, holding the comfort floor heats the street."""
        relax = self._vent_cusum.tripped and _ctx_of(self)._config.open_window_relax_enabled
        return tuple(by for on, by in (
            (self._mode == MODE_ECONOMY, ECONOMY_MIN_TEMP_WIDENING),
            (relax, OPEN_WINDOW_RELAX_C),
        ) if on)

    def _solve_record(self, solve_now: datetime, horizon: Any) -> SolveRecord:
        """Everything one scheduled solve plans with, built on the loop.

        ``solve_now`` is the quarter anchor the horizon was built at, so the
        manual pins land on the same grid as the price array and the
        timestamps the optimizer will publish. Hass state is read here, never
        in the worker.
        """
        ctx = getattr(self, "_ctx", self)
        n = len(horizon.prices)
        band = _solve_band(self._accuracy.draw, ctx._thermal_params, ctx._config)
        config, params, state = self._solve_hubs(n, banded=True, band=band)
        space_pins, dhw_pins = self._manual_pins(solve_now, n)
        # The opt-in fuse guard (#3): a hard per-step ceiling on heat pump
        # power at what the fuse leaves after the rest of the house.
        caps, cap_reasons = quiet_windows.tighten_caps(
            np.clip(fuse_kw - self._baseline_house_load(n), 0.0, None)
            if ctx._config.fuse_guard_enabled and (fuse_kw := self._fuse_kw()) is not None else None,
            None,
            self._capacity_caps(
                horizon.outdoor_temps, horizon.humidity, ThermalModel(params),
                params.min_electrical_power if config.clamp_planned_levels else None),
            REASON_IDLE_CAPACITY,
        )
        source, reading = hybrid_source.forecast(
            ctx._config, hybrid_source.flags_of(self), entry_reader(self.hass, ctx._config, now=dt_util.utcnow),
            n, cooling=bool(self._pump_signals.mode.cooling))
        hybrid_source.observe(self, reading=reading)
        quiet = quiet_windows.compose_with_silent(
            caps, ctx._config, ctx.hass.states.get, solve_now, n, config.dt_hours,
            params.max_electrical_power, optimizer_active=self._mode != MODE_OFF, cap_reasons=cap_reasons)
        room_heat_forecast = room_source.forecast(room_source.states_for(self), ctx._config, params, n, config.dt_hours, cooling=bool(self._pump_signals.mode.cooling))
        return SolveRecord(config, params, SolveInputs(
            **duty_switch.solve_fields(duty_switch.record_for(self), state, self._pump_signals, self._current_action, pump_signals.observed_duty(self._pump_signals.duty, self._pump_signals.duty_since, params.dhw_enabled)),
            start_time=solve_now,
            approach=draw_range.solve_approach(self._accuracy.draw, params, solve_now.timestamp()),
            forecast=horizon.series(self._external_heat_forecast(n), {WOOD_SOURCE: wood_fuel_sek_per_kwh(ctx._config)}, source, room_heat_forecast),
            limits=SolveLimits(
                space_pins=space_pins, dhw_pins=dhw_pins, power_caps_extra=quiet.caps, power_caps_reasons=quiet.cap_reasons,
                # T5 (#16 #54): the comfort floor's gated adjustments; None is byte-inert.
                **rooms.floor_limits(rooms.hold(self, rooms.resolve(  # #3616: plus a short room's lift
                    rooms.readings_of(self), rooms.lift_of(self), rooms.gate(enabled=ctx._config.room_lift_enabled, economy=self._mode == MODE_ECONOMY, open_window=self._vent_cusum.tripped, away=self._away_state.active, manual_pin=space_pins is not None, two_zone=params.two_zone_enabled),
                    config, state.room_temperature, solve_now)), self._confidence_margins(n), config, solve_now, n),
                min_temp_floors=self._mold_floor_series(horizon.outdoor_temps),
                away_floor_drop_c=away_mode.floor_drop_c(ctx._opt_config, self._away_state),
                # v5.3.0: never promise heat the pump's current mode cannot
                # deliver — symmetrically. Both default False, so an install
                # with no mode entity plans exactly as before.
                space_blocked=self._pump_signals.space_blocked,
                dhw_blocked=self._pump_signals.dhw_blocked,
                off_steps=quiet.off_steps,
                quiet_actions=quiet.actions,
            ),
        ), band)

    async def async_run_optimization(self) -> str | None:
        """Run the MPC optimization.

        Returns ``None`` when a solve ran to completion. When one was already
        in flight it records a re-run the in-flight solve's ``finally`` honours
        (#1754), so a mid-solve input change is actuated this cycle, not dropped
        until the next; otherwise a short reason code (``"no_prices"``,
        ``"solve_failed"``) says it could not run. The scheduled cycle ignores
        the answer, but the service handler cannot: its body is fenced by the
        ``except Exception`` below, so an exception never reaches the caller and
        the status is the one channel through which the handler learns the run
        did not happen and raises ``HomeAssistantError`` not success (#294).
        """
        ctx = getattr(self, "_ctx", self)
        _LOGGER.info("Running heat pump optimization (predictive MPC)")

        if not solve_gate.begin_solve(solve_gate.gate_for(self), self._mode):
            # #1754: a re-run is recorded; the in-flight solve's finally honours it.
            _LOGGER.debug("An optimization is already in flight; recording a re-run")
            return None

        try:
            # Announce the flip (the Optimize Now button disables itself off it),
            # inside the try: a listener loop with no per-listener fence lets one
            # entity's raise out here, and the finally must still free the gate (#4360).
            self.async_update_listeners()
            # One clock reading for the whole solve. The snapped anchor and
            # the forecast grid must derive from the same instant: two
            # separate ``dt_util.now()`` calls straddling a quarter boundary
            # would shift every array one step against the plan's own
            # timestamps — silently, and only a few times a day.
            now = dt_util.now()
            solve_now = plan_step_start(now)
            horizon = self._forecast_arrays(now)
            prices = horizon.prices

            if len(prices) < 4:
                # DEBUG: `_price_series` already said why, latched (#2226).
                _LOGGER.debug("Not enough price data for optimization (got %d steps)",
                              len(prices))
                return "no_prices"

            _LOGGER.debug(
                "Forecast data: %d steps (%d from published prices), wind "
                "range=%.1f-%.1f m/s, precip range=%.1f-%.1f mm/h, solar "
                "range=%.0f-%.0f W/m²",
                len(prices),
                int(np.sum(horizon.price_known)),
                float(np.min(horizon.wind_speeds)),
                float(np.max(horizon.wind_speeds)),
                float(np.min(horizon.precipitation)),
                float(np.max(horizon.precipitation)),
                float(np.min(horizon.solar_radiation)),
                float(np.max(horizon.solar_radiation)),
            )

            # Away mode resolves before the record reads it.
            await self._resolve_away()
            # #1754: the override the pins come from, by identity (release write).
            pinned_override = self._manual_override
            record = self._solve_record(solve_now, horizon)
            limits = record.inputs.limits
            # A suppressed channel's comfort floor is deliberately left UNMET
            # rather than quietly relaxed: the plan then shows the shortfall
            # and labels the slots ``pump_mode``, so the user can see that the
            # mode selection is costing them comfort.
            if limits.space_blocked or limits.dhw_blocked:
                _LOGGER.info(
                    "Heat pump reports mode %s: planning without %s for this "
                    "horizon",
                    self._pump_signals.mode.label,
                    " and ".join(
                        name
                        for name, blocked in (
                            ("space heating", limits.space_blocked),
                            ("hot water", limits.dhw_blocked),
                        )
                        if blocked
                    ),
                )
            self._legionella.check_mode_block(limits.dhw_blocked)
            solve_optimizer = _warm_seeded(self, record.optimizer())
            # Process pool: a thread still shares this interpreter's GIL.
            _CURRENT_ENTRY_ID.set(self.entry.entry_id)  # #1755: per-entry fallback key
            result = await _await_optimize(
                self.hass, solve_optimizer, record.inputs
            )

            # #237: the executor await above is seconds wide, and an options
            # save inside it unloads the entry.
            if self._entry_released:
                _LOGGER.debug("Solve finished after shutdown; discarding it")
                return "shutdown"
            if solve_gate.mode_superseded(solve_gate.gate_for(self), self._mode):
                # D1-s1-02: a fixed mode set during the await outranks this plan.
                boost.adopt_plan(self, self._fixed_mode_action())
                return None

            # #1644 (D1-s4-02): the optimizer's guard returns a blown solve
            # as a plan whose status says "failed (...)"; publishing it
            # counted the cycle a success, so the failure branch below sees
            # it instead.
            if str(result.status).startswith("failed"):
                raise RuntimeError(
                    f"solver returned a failed plan: {result.status}"
                )

            _record_manual_release(result, pinned_override)

            self._optimization_result = replace(result, solve_band=record.band.as_dict())
            self._last_optimization = dt_util.now()
            ir.async_delete_issue(self.hass, DOMAIN, "solve_failures")  # a restored one too
            self._solve_failures = 0
            log_held(self, "solve_failure", False)  # a later failure spell warns again
            # T5 #16: file this plan's promises at each lead bucket, to be
            # scored when their moment arrives. Anchored to the instant
            # the trajectory was built from, not to "after the solve".
            self._file_lead_predictions(result, solve_now)

            self._cut_action(solve_optimizer)

            # A step-response experiment overrides the plan for its duration.
            await self._run_system_identification(prices)
            self._adopt_system_identification()

            # The monthly fuse right-sizing what-if (#3); rate-limited to
            # weekly inside, and never allowed to break the cycle.
            await _best_effort_cycle_step(
                functools.partial(self._maybe_run_fuse_advisor, record),
                "Fuse advisor skipped: %s")

            # T6 #39 (gated): one price tile per scheduled solve, and only
            # here — the tiles must never run on demand.
            await _best_effort_cycle_step(
                functools.partial(self._maybe_refresh_price_tile, record),
                "Price tile skipped: %s")

            # #1644 (D1-s2-51): the quiet learner is the solve's own
            # best-effort tail, not a failed solve.
            await _best_effort_cycle_step(
                self._record_quiet_comfort_period,
                "Quiet comfort learning skipped: %s",
            )

            _LOGGER.info(
                "Optimization complete: savings=%.1f%%, cost=%.2f, status=%s, "
                "dhw_enabled=%s, starts=%d, peak=%.1f kW",
                result.savings_percentage,
                result.predicted_cost,
                result.status,
                ctx._thermal_params.dhw_enabled,
                result.compressor_starts,
                result.projected_peak_kw,
            )
            return None

        except Exception as err:
            if solve_gate.worker_stopping(self.hass):
                return "shutdown"  # the stop killed the worker; not a solve failure
            _note_solve_failure(self, err)
            return "solve_failed"
        finally:
            rerun = solve_gate.end_solve(solve_gate.gate_for(self))
            if not self._entry_released:
                self.async_update_listeners()
                # #1754: a request during the solve re-runs it ONCE; skipped once the
                # entry is released, dropped where a fixed mode superseded it (D1-s1-02).
                if rerun and not solve_gate.mode_superseded(solve_gate.gate_for(self), self._mode):
                    await self.async_run_optimization()
        async def async_set_mode(self, mode: str, *, refresh: bool = True) -> None:
            """Set the operation mode, once a startup load has landed (R6)."""
            await self._accuracy_store.async_wait_for_read()
            boost.note_mode_change(self, self._mode, mode)  # #1935: the mode's settling tail
            await off_restore.async_mode_change(self.hass, self.entry, _ctx_of(self)._config, self._mode, mode)
            self._mode = mode
            if mode not in (MODE_AUTO, MODE_ECONOMY):
                # The plan stops being what runs, so its unmatured promises
                # (T5 #16) are void: scoring them against a room now driven by
                # fixed-rule comfort/boost/off would charge the model with
                # errors it never made. The tank's promises are void likewise.
                self._accuracy.void_pending()
                self._dhw_accuracy.void_pending()
            _LOGGER.info("Operation mode set to: %s", mode)
            await self._async_save_accuracy()
            if refresh:
                await self.async_request_refresh()
    
        async def async_update_thermal_params(self, params: dict[str, Any]) -> None:
            """Apply a runtime parameter change from the service call.
    
            The call is one snapshot (D7-s1-82), published with the learned
            corrections it resets before anything is awaited, so no reader sees
            half of it. A store it resets is read first (ls-r1): a write before
            its startup read lands is overwritten by that read.
            """
            resets_fabric = "house_heat_loss_coefficient" in params or CONF_BUFFER_COOLING_RATE in params
            if resets_fabric:
                await self._thermal_learning_store.async_wait_for_read()
            if CONF_DHW_COOLING_RATE in params:
                await self._dhw_learner.async_wait_for_read()
    
            _publish_params(self, **_thermal_param_changes(params))
            # The displace limits are mirrored for the MQTT publisher, which
            # clamps against them without going through the model.
            if "ecl110_displace_min" in params:
                self._ecl110_displace_min = params["ecl110_displace_min"]
            if "ecl110_displace_max" in params:
                self._ecl110_displace_max = params["ecl110_displace_max"]
            if "house_heat_loss_coefficient" in params:
                # A new nameplate invalidates the learned correction: start
                # over from "trust the configuration". The save below records
                # the anchor just applied, so the restart pairs this reset with
                # the options (#86: 0.80x wrong from an in-memory-only change).
                self._apply_house_heat_loss_scale(DEFAULT_HOUSE_HEAT_LOSS_SCALE)
                self._house_heat_loss_samples = 0
            if CONF_BUFFER_COOLING_RATE in params:
                self._apply_buffer_cooling_rate(float(params[CONF_BUFFER_COOLING_RATE]))
                self._buffer_cooling_samples = 0
            if CONF_DHW_COOLING_RATE in params:
                # An explicit value replaces the learned one and resets its
                # sample count, so the learner starts from it again.
                self._dhw_learner.standby.reset(float(params[CONF_DHW_COOLING_RATE]))
            ctx = _ctx_of(self)
            self._ctx = replace(ctx, _config=_with_quiet_keys(ctx._config, params))  # #1910
    
            # D1-s2-53: entry options persist the call; the write reloads the entry.
            self.hass.config_entries.async_update_entry(
                self.entry, options={**self.entry.options, **params})
    
            # One write for either reset: a call with both used to save twice.
            if resets_fabric:
                await self._async_save_thermal_learning()
            if CONF_DHW_COOLING_RATE in params:
                await self._dhw_learner.async_save_profile()
    
            _LOGGER.info("Thermal parameters updated, re-running optimization")
            await self.async_request_refresh()
        async def async_shutdown(self, restore: Callable[[], Awaitable[None]] | None = None) -> None:
            """Shut down the coordinator.
    
            The latch is set before anything is awaited, so every point that
            would command the pump or write a store declines from here on (#237).
            The base class's shutdown cancels the timer and the debouncer
            (D10-06), and our own listeners go. Then the entry's work ends
            (:meth:`~.entry_tasks.EntryTasks.end`): armed writes land, the running
            refresh and the rest are cancelled and awaited, saves are awaited.
            Only then is ``restore``, the unload's hand-back, written.
            """
            refresh, self._refresh_task = self._refresh_task, None
            self._entry_released = True
            await super().async_shutdown()
            self._release_registrations()
            await self.tasks.end(off_restore.async_close(self.hass, self.entry), refresh)
            if restore is not None:
                await restore()
            await self._legionella.async_release_switch()
            await pump_arbiter.release(self)
    
        async def _update_current_state(self) -> None:
            """Update current thermal state from HA entities.
    
            Every read goes through :class:`InputReader`, which rejects values that
            are too old as well as ones that are unavailable. That distinction
            matters: a sensor that has silently stopped updating still returns a
            plausible number, and feeding that to the learners corrupts parameters
            that are then persisted.
            """
            ctx = getattr(self, "_ctx", self)
            reader = entry_reader(self.hass, ctx._config, now=dt_util.utcnow)
            self.currency = figure_currency(self.hass, price_feed(ctx._config), self.currency)
            # Read onto a copy, published whole before the first reader below;
            # ``prior`` is the state the interval started from (the slab seed).
            prior = ctx._current_state
            state = replace(prior)
            indoor = reader.read(CONF_INDOOR_TEMP_ENTITY)
            rooms.record(self, read_rooms(reader, ctx._config.room_temperature_entities))
            # For two-zone: indoor sensor is typically upper floor
            state.room_temperature = state.upper_floor_temperature = house_level(
                indoor, rooms.readings_of(self), self._optimization_result,
                _ctx_of(self)._thermal_params.two_zone_enabled, dt_util.now(), state.room_temperature)
    
            outdoor = reader.read(CONF_OUTDOOR_TEMP_ENTITY)
            if outdoor.ok:
                state.outdoor_temperature = outdoor.value
            elif (forecast_outdoor := forecast_outdoor_now(
                    self._weather_forecast, dt_util.now())) is not None:
                # D2-s1-51: this write feeds every reader of the outdoor
                # state; firing only under ``if outdoor.ok`` left them all on
                # the 5.0 default beside a plan solved on the forecast (#282).
                # None (no forecast) keeps the default: the honest horizon.
                state.outdoor_temperature = forecast_outdoor
    
            floor_return = reader.read(CONF_FLOOR_RETURN_TEMP_ENTITY)
            loop_stopped = slab_seed.loop_stopped(reader)
            if floor_return.ok:
                self._floor_return_temp = floor_return.value
                slab_seed.seed(self._thermal_model, state, floor_return.value, self._pump_signals, loop_stopped)
    
            # The lower zone: only a thermometer carries information about it (the floor return is
            # WATER, 3-9 K above the air, and seeds the slab above). Without one the room temperature
            # stands in (the last-resort seed below; a repair issue says so), and on two zones the
            # learners' baseline carries the model's (``_closed_carrying_lower_zone``).
            lower_floor = reader.read(CONF_LOWER_FLOOR_TEMP_ENTITY)
            if lower_floor.ok:
                state.lower_floor_temperature = lower_floor.value
            else:
                state.lower_floor_temperature = state.room_temperature
            self._audit_lower_floor_sensor()
            self._audit_comfort_band()
    
            # A smart valve's target, when the integration can see it: where the
            # valve regulates to is what tells the model whether it is throttling
            # — and so whether surplus heat can reach the tank at all.
            valve_target = reader.read(CONF_MIXING_VALVE_TARGET_ENTITY)
            if valve_target.ok and (valve_value := valve_target.value) is not None:
                _publish_params(self, mixing_valve_target=float(valve_value))
    
            # Measured electrical draw. Optional, and everything downstream has to
            # degrade cleanly without it, because most installs will not have one.
            self._measured_power = reader.read_power_kw(CONF_POWER_ENTITY).ok_value
            self._measured_house_power = reader.read_power_kw(CONF_HOUSE_POWER_ENTITY).ok_value
            # #11: draw beyond what the compressor can pull means the immersion
            # element is running — a different appliance wearing the pump's meter.
            self._detect_immersion()
            # Part D: the latch and the commanded draw move here with no meter event.
            running_signal.refresh(running_signal.signal_for(self), dt_util.now())
            self._measured_energy = reader.read(CONF_ENERGY_ENTITY).ok_value
    
            # Solar radiation: a local pyranometer measures this house, so it
            # wins over any remote estimate; Open-Meteo fills in when no sensor
            # is configured or the sensor is not reporting.
            solar = reader.read(CONF_SOLAR_RADIATION_ENTITY)
            solar_from_sensor = False
            if solar.ok and (solar_value := solar.value) is not None:
                self._solar_radiation = solar_value
                state.solar_radiation = solar_value
                solar_from_sensor = True
    
            if not solar_from_sensor and self._open_meteo is not None:
                observed = self._open_meteo.current_irradiance(dt_util.utcnow())
                if observed is not None:
                    self._solar_radiation = observed
                    state.solar_radiation = observed
    
            # The tank levels (``tank_levels``): a never-advanced default (55 °C
            # DHW, 40 °C buffer) reached every solve otherwise (D12-s1-01).
            dhw = reader.read(CONF_DHW_TEMP_ENTITY)
            buffer_reading = reader.read(CONF_BUFFER_TANK_TEMP_ENTITY)
            if dhw.ok:
                self._dhw_temperature = dhw.value
            combi = _ctx_of(self)._thermal_params.combi_tank_active
            level, buffer_level = tank_levels(combi, dhw, buffer_reading, self._optimization_result, dt_util.now())
            state.dhw_temperature = state.dhw_temperature if level is None else level
            state.buffer_tank_temperature = state.buffer_tank_temperature if buffer_level is None else buffer_level
            read_start_hysteresis(state, self.hass, self.effective_config)
    
            # Wood tank temperature (issue #40): re-read from the physical tank
            # each cycle through the same stale-aware reader — the model never
            # extrapolates yesterday's fire. Staleness maps to absence, which
            # falls back to the single-tank abstraction (free heat into the HP
            # tank) rather than a stalled hot probe; logged per transition.
            if _ctx_of(self)._thermal_params.two_tank_modelled:
                wood_mean = wood_mean_temperature(
                    reader.read(CONF_WOOD_TANK_TOP_ENTITY).ok_value, reader.read(CONF_WOOD_TANK_BOTTOM_ENTITY).ok_value)
                had = state.wood_tank_temperature is not None
                if wood_mean is None and had:
                    _LOGGER.warning(
                        "Wood tank probe stale or missing; falling back to the "
                        "single-tank abstraction until it recovers"
                    )
                elif wood_mean is not None and not had:
                    _LOGGER.info(
                        "Two-tank model active: wood tank at %.1f °C", wood_mean
                    )
                state.wood_tank_temperature = wood_mean
            elif state.wood_tank_temperature is not None:
                # Reconfigured away mid-session: drop the state so nothing
                # simulates a tank the parameters no longer model.
                state.wood_tank_temperature = None
            _ctx_of(self).publish(self, state)
    
            # The four heat-pump signals (v5.3.0), read through the same reader
            # as everything else, so all four appear in this cycle's health with
            # their entity id and problem — a mode entity nobody can read is
            # *visible* in the diagnostics, it just does not act — and read
            # before the health snapshot, because every learner below consults
            # ``_learning_frozen``, which consults these.
            _mode_now = dt_util.now()
            _last_good_age = (
                # #1299: UTC instants — a shared ZoneInfo subtracts as wall clocks.
                _utc_age_seconds(_mode_now, self._pump_mode_last_good_at) / 60.0
                if self._pump_mode_last_good_at is not None
                else None
            )
            await supply_hold.cycle_pass(self.entry, pump_arbiter.state_for(self), self.arbiter_inputs(), self._pump_signals)  # before the read
            # ``previous``: this attribute still holds last cycle's result
            # until the assignment lands, which is all the rising edge needs.
            self._pump_signals = pump_arbiter.own(self, pump_signals.read(
                reader,
                last_good=self._pump_mode_last_good,
                last_good_age_minutes=_last_good_age,
                previous=self._pump_signals,
            ))
            if self._pump_signals.mode_source == pump_signals.MODE_SOURCE_LIVE:
                self._pump_mode_last_good = self._pump_signals.mode
                self._pump_mode_last_good_at = _mode_now
            _observe_heat_energy(self, reader, _mode_now)
            # The pump's own water (#1067; ``flow_meter.observe_water``), after the
            # mode read its run state reads. Written every cycle INCLUDING the
            # unreadable case: ``observe_temps`` clears what it is not given.
            observe_water(self._flow_bias, reader, self.effective_config, running_signal.running_now(running_signal.signal_for(self)), self._pump_signals,
                          heat_energy.meter_of(self), self._measured_power, pump_arbiter.cooling_mode(self.arbiter_inputs(), self._pump_signals) is not None)
            self._check_pump_mode_expired()
            # The arbiter's own gate, wired here: the coordinator owns both
            # sides of the seam, so setpoint_check needs no import-time hook
            # back into pump_arbiter (#1739).
            setpoint_check.evaluate(
                self, gated=lambda pump: pump_arbiter.dhw_gated(self, pump)
            )
            # Flag level once per cycle; the listener only sees transitions.
            self._defrost_window.observe(dt_util.now(), self._pump_signals.defrosting)
    
            # The health snapshot has to be complete before any learner runs, since
            # each one consults it to decide whether to freeze.
            self._input_health = reader.health
            self._input_returns.arm(reader.health)
            self._learner_freezes = FreezeRecord()
    
            # The defrost derate's humidity bucket is resolved from this, so it has
            # to be current before anything calls compute_cop.
            _publish_params(self, ambient_humidity=self._current_humidity())
    
            # Detect external heat before the learners run: while one is active,
            # every thermal observation is contaminated, and they must know.
            self._update_external_heat_detection()
    
            # #2 (gated): the curve learner's daily comfort evidence. Moved here,
            # after the pump signals its ``_learning_frozen`` consult reads (#1331).
            self._track_curve_comfort(dt_util.now())
    
            tank = dhw.value if dhw.ok else None
            # A combi store's probe (#3225) also moves with the space side's draw.
            if tank is not None and not combi and (frozen := await self._dhw_learner.async_learn_dynamics(tank, heat_energy.meter_of(self).dhw_heat_step(self._commanded_split()))):
                self._learner_freezes.note_freeze("dhw", frozen)
            hours = await self._legionella.async_observe(tank, reader)
            _ctx_of(self).publish(self, dhw_hours_since_legionella=hours)
    
            if buffer_reading.ok and (buffer_value := buffer_reading.value) is not None:
                await self._async_learn_buffer_cooling(buffer_value)
    
            slab_sensed = slab_seed.judge(self._config_notices, self.hass, floor_return,
                                          _ctx_of(self)._current_state.room_temperature, self._pump_signals, loop_stopped)
            # Seed Cycle 0 before _async_learn_interval snapshots _last_house_sample (#4239, R11-D12-TWOZONE-LEARNER-P2).
            if not slab_sensed and self.slab_keep.noted is None:
                _ctx_of(self).publish(self, slab_temperature=await self.slab_keep.async_first_seed(
                    dt_util.now(), _ctx_of(self)._current_state, _ctx_of(self)._thermal_params))
            # The fabric model refined by how the interval went: last, on the full state.
            seed = await self._async_learn_interval(prior, slab_unsensed=not slab_sensed)
    
            state = replace(_ctx_of(self)._current_state)
            # Update ECL110 effective displace state (PID/PI lag approximation)
            if (displace_cmd := self._current_action.get("displace_value")) is not None:
                self._thermal_model.update_ecl110_displace_state(state, float(displace_cmd), _ctx_of(self)._opt_config.dt_hours)
                self._ecl110_current_displace = state.ecl110_displace_command
    
            if not slab_sensed and seed is not None:
                state.slab_temperature = seed
            await self.slab_keep.async_note_cycle(state.slab_temperature, dt_util.now())
            _ctx_of(self).publish(self, state)
            self._refresh_model_corrections()
    
        def _refresh_model_corrections(self) -> None:
            """Carry this cycle's corrections on the live model (#1736).
    
            After the learners, so their next residuals are judged against the
            scale they just learned. A solve takes its own copy into its record
            and writes none of them here.
            """
            _publish_params(self, **self._model_corrections(dt_util.now()))
    
        def _learning_frozen(
            self,
            *keys: str,
            sample: learning_freeze.Sample = learning_freeze.Sample.ROOM_AIR,
            evidence: learning_freeze.Evidence = learning_freeze.NO_EVIDENCE,
        ) -> str | None:
            """Why a ``sample`` over ``keys`` should be skipped this interval, or ``None``.
    
            The facts of this cycle, handed to the one predicate
            (:func:`learning_freeze.reason`), which owns the reasons and their order.
            """
            return learning_freeze.reason(_freeze_facts(self), keys, sample, evidence)
    
        async def _fetch_tibber_prices(self) -> int | None:
            """Fetch electricity prices (Tibber or a price entity).
    
            A failed fetch raises :class:`UpdateFailed` (D10-07) only once the
            last published prices no longer cover now; entity sources never
            start reauthentication. Returns the cleared outage cycle count, if any.
            """
            cfg = getattr(self, "_ctx", self)._config
            hass = self.hass
            _audit_price_units(hass, cfg)
            try:
                session = (
                    None
                    if entity_priced(cfg)
                    else async_get_clientsession(hass)
                )
                verdict, payload = await pull_prices(
                    session, cfg, _price_entity_state(hass, cfg)
                )
                if verdict != "ok":
                    self._tibber_fetch_failed(payload, auth=verdict == "reauth")
                else:
                    self._prices = payload
                    _LOGGER.debug("Fetched %d price entries", len(payload))
                    return self._tibber_fetch_recovered()
            except (UpdateFailed, ConfigEntryAuthFailed):
                raise
            except aiohttp.ClientError as err:
                self._tibber_fetch_failed(fetch_error(err, f"Error fetching Tibber prices: {err}"))
            except Exception as err:
                self._tibber_fetch_failed(
                    fetch_error(err, f"Unexpected error fetching prices: {err}"), exc_info=True
                )
            return None
    
        def _tibber_fetch_failed(self, reason: PriceFailure, *, exc_info: bool = False, auth: bool = False) -> None:
            """Record a failed price fetch: ``issues.note_price_outage`` logs and bridges it, else its error is raised."""
            self._tibber_outage_cycles += 1
            if not issues.note_price_outage(self.hass, reason, self._tibber_outage_cycles, exc_info,
                                            not auth and self._known_prices_for([plan_step_start(dt_util.now())]),
                                            (f"price_feed_stale{reason.price_suffix}", reason.price_placeholders())):
                if auth:  # D10-s1-03: Home Assistant stops retrying and asks for a token
                    self._tibber_start_reauth()
                _raise_price_failed(reason, auth)
    
        def _tibber_fetch_recovered(self) -> int:
            """Clear the outage latch after a successful fetch; return the failed cycle count."""
            cycles = self._tibber_outage_cycles
            if cycles:
                issues.clear_issue(self.hass, "price_feed_stale")
            self._tibber_outage_cycles = 0
            self._tibber_reauth_started = False
            return cycles
    
        def _tibber_start_reauth(self) -> None:
            """Offer the reauthentication flow once per refused token (D10-08).
    
            Home Assistant raises the Repairs item and walks the user through
            replacing the credential; without it, a rotated or revoked token
            meant deleting and recreating the whole entry. Idempotent-guarded
            because a refused token fails every cycle until fixed: the flow
            is only started once per auth outage.
            """
            if self._tibber_reauth_started:
                return
            entry = getattr(self, "config_entry", None)
            if entry is None or not hasattr(entry, "async_start_reauth"):
                return
            self._tibber_reauth_started = True
            entry.async_start_reauth(self.hass)
            _LOGGER.debug(
                "Tibber refused the configured token; reauthentication is "
                "required (Home Assistant will offer it under Repairs)"
            )
    
        async def _fetch_weather_forecast(self) -> None:
            """Fetch full 24-hour weather forecast from Home Assistant weather entity.
    
            Extracts per-hour forecasts for:
            - Temperature (°C)
            - Wind speed (m/s)
            - Precipitation (mm/h)
            - Solar radiation / irradiance (W/m²)
    
            These FORECAST values (not current conditions) are what enable
            true predictive/anticipative control in the MPC optimizer.
    
            A failed or empty fetch is never silently papered over (M2): a
            48 h flat forecast fabricated from the current temperature read
            as real data and cost +41.9 % realized on the verification
            panel's cold-front scenario, and an empty result used to keep a
            stale forecast forever with no signal at all. Failures now mark
            the forecast stale (``_weather_stale_since``, published as
            ``weather_forecast_stale_hours``) and the outage logs once, not
            per cycle. The fabricated constant trajectory is only built when
            nothing better exists -- a first fetch failure with no prior
            forecast -- and it is stale from birth.
            """
            weather_entity = getattr(self, "_ctx", self)._config.weather_entity
            if not weather_entity:
                self._weather_fetch_failed("No weather entity configured")
                return
    
            try:
                result = await self.hass.services.async_call(
                    "weather",
                    "get_forecasts",
                    {"entity_id": weather_entity, "type": "hourly"},
                    blocking=True,
                    return_response=True,
                )
    
                if result and weather_entity in result:
                    # #2233: rows that all fail plausibility are an empty result,
                    # never a successful fetch replacing the held forecast.
                    forecast_data = _plausible_forecast_rows(_forecast_in_model_units(
                        self.hass.states.get(weather_entity),
                        result[weather_entity].get("forecast", [])))
                    now = dt_util.utcnow()
                    problem = forecast_reply_problem(forecast_data, now, weather_entity)
                    if problem:
                        self._weather_fetch_failed(problem)
                    else:
                        self._weather_forecast = forecast_data
    
                        # The solar forecast, if present; a non-numeric irradiance is
                        # refused by finite_float, not thrown (R5-D1-07).
                        self._solar_radiation_forecast = [finite_float(
                            fc.get("solar_irradiance") or fc.get("native_solar_irradiance", 0.0), 0.0
                        ) for fc in self._weather_forecast]
    
                        self._weather_fetch_recovered()
                        _LOGGER.debug(
                            "Fetched %d weather forecast entries (full 24h+ "
                            "trajectory: temp, wind, rain, solar)",
                            len(forecast_data),
                        )
                else:
                    self._weather_fetch_failed(
                        f"No forecast data returned for {weather_entity}"
                    )
    
            except Exception as err:
                self._weather_fetch_failed(f"Error fetching weather forecast: {err}")
                state = self.hass.states.get(weather_entity)
                if state and not self._weather_forecast:
                    # Nothing better exists: fabricate the constant trajectory,
                    # already marked stale by the failure above -- a plan built
                    # on it discloses what it is standing on.
                    try:
                        self._weather_forecast = _fabricated_forecast(state)
                        self._solar_radiation_forecast = [0.0] * 48
                    except (ValueError, TypeError):
                        pass
    
        def _weather_fetch_failed(self, reason: str) -> None:
            """Latch one failed weather fetch: log once, mark the data stale."""
            if not self._weather_outage_cycles:
                _LOGGER.warning(
                    "%s. Plans continue on the last forecast, marked stale.", reason
                )
            else:
                _LOGGER.debug("Weather forecast still failing (%s)", reason)
            self._weather_outage_cycles += 1
            if self._weather_stale_since is None:
                self._weather_stale_since = dt_util.now()
    
        def _weather_fetch_recovered(self) -> None:
            """Clear the outage and the staleness after a successful fetch."""
            if self._weather_outage_cycles:
                _LOGGER.info(
                    "Weather forecast recovered after %d failed cycle(s)",
                    self._weather_outage_cycles,
                )
            self._weather_outage_cycles = 0
            self._weather_stale_since = None
    
        def weather_stale_hours(self) -> float | None:
            """How long the forecast has been stale, in hours; None when fresh.
    
            Published in the data dict so the card, sensors and diagnostics
            can disclose it -- the whole point of M2 is that a plan built on
            stale weather must be able to say so.
            """
            if self._weather_stale_since is None:
                return None
            stale_s = _utc_age_seconds(dt_util.now(), self._weather_stale_since)
            return max(0.0, round(stale_s / 3600.0, 1))
    
        def _solar_forecast_source(self) -> str:
            """Configured irradiance source."""
            return self.effective_config.solar_forecast_source
    
        def _solar_location(self) -> tuple[float, float] | None:
            """Coordinate to request irradiance for.
    
            Falls back to the Home Assistant home location so the option works
            without picking a point on the map; a heat pump is nearly always at
            the same place as the installation it belongs to.
            """
            location = getattr(self, "_ctx", self)._config.solar_location
            if isinstance(location, dict):
                lat = location.get("latitude")
                lon = location.get("longitude")
                if lat is not None and lon is not None:
                    try:
                        return float(lat), float(lon)
                    except (TypeError, ValueError):
                        log_held(self, "solar_location", True,
                                  "Ignoring malformed solar location %s", location)
    
            lat = getattr(self.hass.config, "latitude", None)
            lon = getattr(self.hass.config, "longitude", None)
            if lat is None or lon is None:
                return None
            return float(lat), float(lon)
    
        async def _fetch_solar_forecast(self) -> None:
            """Refresh Open-Meteo irradiance when that source is selected."""
            if self._solar_forecast_source() != SOLAR_SOURCE_OPEN_METEO:
                self._open_meteo = None
                return
    
            location = self._solar_location()
            log_held(self, "solar_coordinate", location is None,
                      "Open-Meteo solar is selected but no coordinate is available; "
                      "set one in the integration options or configure the Home "
                      "Assistant home location")
            if location is None:
                self._open_meteo = None
                return
    
            latitude, longitude = location
            # Rebuild on a coordinate change so an edited location takes effect
            # instead of serving cached irradiance for the previous place.
            if self._open_meteo is None or not self._open_meteo.matches(
                latitude, longitude
            ):
                self._open_meteo = OpenMeteoSolar(self.hass, latitude, longitude)
    
            await self._open_meteo.async_refresh(dt_util.utcnow())
    
        def _solar_forecast_view(self, hours: int = 48) -> list[SolarForecastStep]:
            """Upcoming irradiance as timestamped points, for sensor attributes."""
            if self._open_meteo is None or not self._open_meteo.forecast:
                return []
    
            series = self._open_meteo.forecast
            now = dt_util.utcnow()
            horizon = now + timedelta(hours=hours)
            points: list[SolarForecastStep] = []
            for t, value in zip(series.times, series.values):
                if t < now or t > horizon:
                    continue
                points.append(
                    {
                        # Timestamps mark the end of each averaging interval, so
                        # report the interval start, which is what a chart wants.
                        "t": (t - series.resolution).isoformat(),
                        "ghi": round(value, 1),
                    }
                )
            return points
    
        def _price_series(
            self, n_steps: int, midnight: datetime, step_offset: int
        ) -> tuple[np.ndarray, np.ndarray, np.ndarray] | None:
            """Per-step prices, and a mask of which came from published data.
    
            Returns ``None`` when there are no prices at all. Inventing a flat
            curve there used to let the optimizer run and report a savings figure
            that no price data supported, so the caller skips the run instead.
            """
            if log_held(self, "no_prices", not self._prices,
                         "No electricity price data available; skipping optimization "
                         "until prices can be fetched"):
                return None
    
            step_starts = utc_step_starts(midnight, n_steps, FORECAST_STEP, step_offset)
    
            # Align by each entry's own timestamp, not by its position. Position
            # assumed the first entry is *today's* midnight, which breaks two real
            # ways: a stale list (fetch failing since yesterday) shifts the whole
            # horizon a day, and quarter-hour entries — Tibber's 15-minute pricing
            # — would each be stretched to a full hour. An entry covers from its
            # start to the next entry's start; the last covers its predecessor's
            # span. The known series stops at the first step no entry covers, and
            # the learned prior fills the rest below.
            known = self._known_prices_for(step_starts)
            if log_held(self, "prices_uncovered", not known,  # #239
                         "No published prices cover the planning horizon; skipping"):
                return None
    
            # Past the published horizon, model the shape rather than repeating the
            # last price. A flat tail has no trough, so the optimizer cannot see a
            # cheap period ahead worth waiting for. The mask records which steps
            # rest on the learned prior so that stays visible downstream.
            prices, price_known, price_sigma = extend_price_series(
                known, n_steps, step_starts, self._price_prior()
            )
            self._price_known_steps = int(np.sum(price_known))
    
            # The fee chokepoint (#1): DSO transfer fees join the planning prices
            # here, strictly AFTER the prior has both learned from and filled the
            # spot series — a fee folded in earlier would contaminate the learned
            # shape and mis-scale the level calibration (`observe_day` reads the
            # raw Tibber entries and is fee-free by construction). Tibber's
            # `total` includes tax and VAT but not the DSO transfer fee, so this
            # is additive, never double-counted.
            schedule = self._grid_fee_schedule()
            if schedule.active:
                prices = prices + self._fee_series(step_starts)
            return prices, price_known, price_sigma
    
        def _known_prices_for(self, step_starts: list[datetime]) -> list[float]:
            """Published prices covering a leading run of the step grid.
    
            Only rows with a timestamp and a finite price count: ingress drops
            any other (#2236), so no positional placement is left to guess.
            """
            entries = sorted((
                (ts, value)
                for entry in self._prices
                if step_starts
                and (ts := _comparable_ts(entry.get("starts_at"), step_starts[0])) is not None
                and (value := _raw_value(entry)) is not None
            ), key=lambda item: item[0])
            starts = [ts for ts, _ in entries]
            known: list[float] = []
            for step_start in step_starts:
                idx = covering_index(starts, step_start, timedelta(hours=1))
                if idx is None:
                    break
                known.append(entries[idx][1])
            return known
    
        def _weather_series(
            self, n_steps: int, midnight: datetime, step_offset: int
        ) -> tuple[
            list[float], list[float], list[float], list[float], list[float]
        ]:
            """Per-step outdoor temperature, wind, precipitation, irradiance
            and relative humidity (NaN where the entry offers none, #21).
    
            These are *forecast trajectories*, not current conditions: using the
            whole horizon is what makes the control anticipatory rather than
            reactive. Entries are matched to steps by their own timestamps where
            they carry one — assuming the first entry is the current hour breaks
            as soon as the forecast is stale or starts at the *next* hour, and
            the whole horizon then reads a few hours out of phase.
            """
            if log_held(self, "no_weather_forecast", not self._weather_forecast,
                         "No weather forecast available — using current conditions. "
                         "Predictive optimization will be limited."):
                return (
                    [getattr(self, "_ctx", self)._current_state.outdoor_temperature] * n_steps,
                    [0.0] * n_steps,
                    [0.0] * n_steps,
                    [self._solar_radiation] * n_steps,
                    [float("nan")] * n_steps,
                )
    
            # The rows are already in m/s (`_forecast_in_model_units`, #1513):
            # guessing from the magnitude misreads a moderate 20 km/h breeze as
            # a 20 m/s storm and doubles the predicted heat loss.
            step_starts = utc_step_starts(midnight, n_steps, FORECAST_STEP, step_offset)
    
            parsed: list[
                tuple[datetime | None, tuple[float, float, float, float, float]]
            ] = []
            for idx, entry in enumerate(self._weather_forecast):
                temp = finite_float(entry.get("temperature"), 5.0)
                gust = max(0.0, finite_float(entry.get("wind_speed"), 0.0))
                rain = max(0.0, finite_float(entry.get("precipitation"), 0.0))
                # NaN, not a guess: the model reads NaN as "use the ambient
                # value", while any invented number would select a real
                # defrost bucket (#21).
                rh = finite_float(entry.get("humidity"), float("nan"))
    
                irradiance = 0.0
                if idx < len(self._solar_radiation_forecast):
                    irradiance = finite_float(self._solar_radiation_forecast[idx], 0.0)
                if irradiance == 0.0:
                    irradiance = finite_float(
                        entry.get("solar_irradiance")
                        or entry.get("native_solar_irradiance"),
                        0.0,
                    )
                irradiance = max(0.0, irradiance)
    
                ts = (
                    _comparable_ts(entry.get("datetime"), step_starts[0])
                    if step_starts
                    else None
                )
                parsed.append((ts, (temp, gust, rain, irradiance, rh)))
    
            datable = [(ts, values) for ts, values in parsed if ts is not None]
            timed = sorted(datable, key=lambda item: item[0])
            rows: list[tuple[float, float, float, float, float]] = []
            if timed:
                starts = [ts for ts, _ in timed]
                for step_start in step_starts:
                    # Each entry holds until the next one begins; before the first
                    # entry the first is the best information there is, and past
                    # the last the caller pads flat anyway.
                    idx = max(0, bisect_right(starts, step_start) - 1)
                    rows.append(timed[idx][1])
            else:
                # No timestamps at all: the old positional assumption, hourly
                # entries starting now.
                for _, row in parsed:
                    rows.extend((row,) * 4)
            outdoor: list[float] = []
            wind: list[float] = []
            precipitation: list[float] = []
            solar: list[float] = []
            humidity: list[float] = []
            for temp, gust, rain, irradiance, rh in rows:
                outdoor.append(temp)
                wind.append(gust)
                precipitation.append(rain)
                solar.append(irradiance)
                humidity.append(rh)
    
            health = getattr(self, "_input_health", None)
            outdoor = hold_current_hour(
                outdoor, step_starts, health.live(CONF_OUTDOOR_TEMP_ENTITY) if health else None
            )
            return outdoor, wind, precipitation, solar, humidity
    
        def _apply_open_meteo(
            self,
            solar: list[float],
            n_steps: int,
            midnight: datetime,
            step_offset: int,
        ) -> list[float]:
            """Overlay Open-Meteo irradiance, aligned by wall-clock time.
    
            The weather-entity path above aligns by *position*, which assumes its
            first forecast entry is the current hour — not guaranteed. An
            irradiance series carries its own timestamps, so match on those.
            """
            if self._open_meteo is None or not self._open_meteo.available:
                return solar
    
            step = timedelta(minutes=PLAN_STEP_MINUTES)
            aligned: list[float] = []
            missing = 0
            for i, step_start in enumerate(
                utc_step_starts(midnight, n_steps, FORECAST_STEP, step_offset)
            ):
                value = self._open_meteo.irradiance_for(step_start, step)
                if value is None:
                    # Past the end of the published horizon: keep whatever the
                    # weather entity offered rather than asserting darkness.
                    missing += 1
                    value = solar[i] if i < len(solar) else 0.0
                aligned.append(max(0.0, value))
    
            if missing:
                _LOGGER.debug(
                    "Open-Meteo irradiance covered %d/%d steps; the rest fell back "
                    "to the weather entity",
                    n_steps - missing,
                    n_steps,
                )
            return aligned
    
        def _pv_surplus_series(self, solar: np.ndarray, n_steps: int, midnight: datetime | None = None, step_offset: int = 0) -> np.ndarray:
            """Forecast PV surplus per step, for the optimizer to price against.
    
            The prices themselves stay the raw import prices: the optimizer
            charges consumption piecewise against this surplus (up to it at the
            export compensation, beyond it at the import price), which is what an
            extra kWh actually costs. Substituting the export price into the
            series here — the old approach — repriced a whole step on any surplus
            at all, however trivial.
            """
            surplus, _ = self._pv_forecast(solar, n_steps, midnight=midnight, step_offset=step_offset)
            self._pv_surplus = surplus
            return surplus
    
        def _forecast_arrays(self, now: datetime | None = None) -> ForecastArrays:
            """Everything the optimizer needs to know about the horizon.
    
            Assembled in one place because the pieces depend on each other: the PV
            surplus is derived from the irradiance series the weather assembly
            produced. Computing them elsewhere is how they would drift apart.
    
            ``now`` is accepted from the caller so the solve anchor and this
            grid come from one clock reading; left ``None`` for consumers with
            no anchor of their own (the plain forecast property).
            """
            ctx = getattr(self, "_ctx", self)
            n_steps = ctx._opt_config.n_steps
            if now is None:
                now = dt_util.now()
            midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
            step_offset = int(
                _utc_age_seconds(now, midnight) / 60 / PLAN_STEP_MINUTES
            )
    
            priced = self._price_series(n_steps, midnight, step_offset)
            if priced is None:
                return ForecastArrays.empty()
            prices, price_known, price_sigma = priced
    
            outdoor, wind, precipitation, solar, humidity = self._weather_series(
                n_steps, midnight, step_offset
            )
            solar = self._apply_open_meteo(solar, n_steps, midnight, step_offset)
    
            # A forecast shorter than the horizon is held flat at its last value.
            for series in (outdoor, wind, precipitation, solar, humidity):
                while len(series) < n_steps:
                    series.append(series[-1] if series else 0.0)
    
            # Open-Meteo's hourly humidity and snowfall overlay the weather
            # entity by wall-clock time, exactly like the irradiance above.
            # Humidity keeps the entity's value where Open-Meteo has none;
            # snowfall has no entity fallback — no data reads as no snow.
            snowfall = [0.0] * n_steps
            if self._open_meteo is not None and self._open_meteo.available:
                step = timedelta(minutes=PLAN_STEP_MINUTES)
                for i, step_start in enumerate(
                    utc_step_starts(midnight, n_steps, FORECAST_STEP, step_offset)
                ):
                    rh = self._open_meteo.humidity_for(step_start, step)
                    if rh is not None:
                        humidity[i] = float(np.clip(rh, 0.0, 100.0))
                    snow = self._open_meteo.snowfall_for(step_start, step)
                    if snow is not None:
                        snowfall[i] = max(0.0, float(snow))
    
            precip_array = np.array(precipitation[:n_steps], dtype=float)
            snow_array = np.array(snowfall[:n_steps], dtype=float)
            # #30 (gated): weight the rain heat-loss effect by the liquid
            # fraction — snow does not wet the building envelope. The array the
            # optimizer sees is what carries the physics, so with the flag off
            # it is byte-for-byte the raw precipitation.
            if ctx._config.precip_type_enabled and np.any(snow_array > 0.0):
                precip_array = precip_array * _liquid_fraction(
                    precip_array, snow_array
                )
    
            solar_list = solar[:n_steps]
            # #30 (gated): a roof under fresh snow admits far less sun. Crude by
            # design — a factor and a holding period, not a melt model.
            if self._update_snow_memory(now, snow_array):
                solar_list = [s * SNOW_ROOF_DAMPING for s in solar_list]
    
            solar_array = np.array(solar_list, dtype=float)
            surplus = self._pv_surplus_series(solar_array, n_steps, midnight, step_offset)
    
            return ForecastArrays(
                prices=prices,
                outdoor_temps=np.array(outdoor[:n_steps], dtype=float),
                wind_speeds=np.array(wind[:n_steps], dtype=float),
                precipitation=precip_array,
                solar_radiation=solar_array,
                price_known=price_known,
                pv_surplus=surplus,
                price_sigma=price_sigma,
                humidity=np.array(humidity[:n_steps], dtype=float),
                snowfall=snow_array,
            )
    
        def _update_snow_memory(self, now: datetime, snow_array: np.ndarray) -> bool:
            """#30's roof-snow bookkeeping; True while solar should be damped.
    
            A 24-hour decaying accumulator of the current snowfall rate trips
            the "roof snowed over" assumption at SNOW_HEAVY_CM, which then
            holds for SNOW_ROOF_DAYS. Entirely inert — no state is touched —
            while the flag is off.
            """
            if not getattr(self, "_ctx", self)._config.snow_roof_factor_enabled:
                return False
            rate_now = float(snow_array[0]) if snow_array.size else 0.0
            last = self._snow_accum_last
            if last is not None:
                dt_true = max(0.0, utc_elapsed_seconds(now, last) / 3600.0)
                # Decay over the FULL gap — clamping it would keep two-day-old
                # snow "fresh" forever — but credit new fall only for a bounded
                # window, so a long outage cannot book a blizzard from one rate
                # sample.
                self._snow_accum_cm *= math.exp(-dt_true / 24.0)
                self._snow_accum_cm += rate_now * min(dt_true, 6.0)
            self._snow_accum_last = now
            if self._snow_accum_cm >= SNOW_HEAVY_CM:
                self._last_heavy_snow = now
            if self._last_heavy_snow is None:
                return False
            return utc_elapsed_seconds(now, self._last_heavy_snow) < (
                SNOW_ROOF_DAYS * 86400.0
            )
    
        def _get_current_price(self) -> float | None:
            """The current price of a consumed kWh: spot plus the DSO fee.
    
            The second of the fee chokepoint's three sites (#1): everything that
            prices the present — the settlement's pending dict, the published
            current price, the comfort learner's relative price — goes through
            here, so the fee can never diverge between them. None when no
            published price covers now.
            """
            spot = self._current_spot_price()
            return None if spot is None else spot + self._current_grid_fee(dt_util.now())
    
        def _current_spot_price(self) -> float | None:
            """The current spot price alone, or None when no entry covers now.
    
            The coverage ``_known_prices_for`` reads (#1644, D2-s3-01): a list
            that stopped updating is not a price two days on (#2229), and no
            list is no price, never 0.0 -- the cheapest price there is.
            """
            known = self._known_prices_for([dt_util.now()])
            return known[0] if known else None
    
        # ------------------------------------------------------------------
        # The grid-fee layer (v4.0.0 T1, #1)
        # ------------------------------------------------------------------
    
        def _grid_fee_schedule(self) -> GridFeeSchedule:
            """The parsed fee schedule, parsed once per entry configuration."""
            ctx = getattr(self, "_ctx", self)
            cache = self._grid_fee_cache
            if cache is None or cache[0] is not ctx._config:
                cache = (ctx._config, GridFeeSchedule.from_config(ctx._config))
                self._grid_fee_cache = cache
            return cache[1]
        def _fee_series(self, step_starts: list[datetime]) -> np.ndarray:
            schedule = self._grid_fee_schedule()
            entity_value = _grid_fee_entity_value(
                self.hass, getattr(self, "_ctx", self)._config
            )
            self._audit_grid_fee(schedule, entity_value)
            return schedule.fee_vector(step_starts, entity_value)
    
        def _audit_grid_fee(
            self, schedule: GridFeeSchedule, entity_value: float | None
        ) -> None:
            """Warn-only magnitude check on the fee layer, per planning cycle.
    
            A fee rate above ``IMPLAUSIBLE_FEE_SEK_PER_KWH`` is öre typed into a
            SEK field (25 for 0.25 — the 100× slip), whether it arrived through
            the rules text, the fixed component, a hand-edited store, or a
            sensor publishing öre with no unit saying so (#1513 reads one). The plan keeps running on exactly what was
            configured — mutating or suppressing the value here would make the
            planning prices silently diverge from what the user typed and from
            the settlement paths reading the same schedule — so the only output
            is a repair issue, raised once per offending value and cleared as
            soon as the configured fees are plausible again.
    
            The sign gets the same treatment (audit D4-05, #169). The config
            flow refuses a negative rule since that audit, but a store written
            before it did, a hand-edited one, or a fee sensor publishing a
            negative value still reaches the plan -- as a subsidy on exactly the
            hours the grid company charges for. Both notices name the instance
            currency (audit D4-04, #168) rather than assuming one.
            """
            worst, source = grid_fee_max_abs_component(schedule, entity_value)
            currency = self.currency
            notices = self._config_notices
            notices.report(self.hass, "grid_fee_magnitude", worst if worst > fee_bound(currency) else None, {
                "rate": f"{worst:.2f}", "source": source, "currency": currency})
            lowest, sign_source = grid_fee_min_component(schedule, entity_value)
            notices.report(self.hass, "grid_fee_sign", lowest if lowest < 0.0 else None, {
                "rate": f"{lowest:.2f}", "source": sign_source, "currency": currency})
    
        def _audit_lower_floor_sensor(self) -> None:
            """Tell the user when the lower zone's temperature is not measured.
    
            Two-zone planning judges the lower zone against the same comfort
            bounds as the upper one, so its temperature is an input the plan acts
            on. Without ``lower_floor_temp_entity`` there is nothing to read and
            the room sensor stands in for the whole downstairs — good enough to
            plan from, but not a measurement, and the published trace says
            "lower floor" either way. Say so once, rather than letting an
            estimate pass for a reading.
    
            Silent unless two-zone is actually running: a single-zone house has no
            lower zone to measure, and the field is not even shown to it.
            """
            ctx = getattr(self, "_ctx", self)
            wanted = bool(
                ctx._thermal_params.two_zone_enabled
                and not ctx._config.lower_floor_temp_entity
            )
            self._config_notices.report(self.hass, "lower_floor_modelled", True if wanted else None)
        def _audit_comfort_band(self) -> None:
            """Say so when the STORED comfort band contradicts itself.
    
            Every write path now runs the band's rules, so a contradiction can no
            longer be created (v5.1.7). One can still be inherited: until this
            release the thermostat's slider ran to ``max_temp + 1`` and persisted
            whatever it was given, so a single tap on its top notch stored a target
            one degree above the ceiling, and nothing said a word.
    
            Reported rather than migrated: only the user knows which number is
            wrong, and silently rewriting a comfort target to make an inequality
            hold is help nobody asked for. The plan keeps running: the bounds are
            priced, not fenced. The valve-target notice rides here too.
            """
            ctx = getattr(self, "_ctx", self)
            found = comfort_band.violations({}, ctx._config)
            problem = comfort_band.describe(found) if found else None
            self._config_notices.report(self.hass, "comfort_band_contradiction", problem, comfort_band.numbers(found),
                                        comfort_band.variant_key(found, "comfort_band_contradiction"))
            mixing_valve.audit_target(self._config_notices, self.hass, ctx._thermal_params)
    
        def _current_grid_fee(self, when: datetime) -> float:
            return self._grid_fee_schedule().current_fee(
                when,
                _grid_fee_entity_value(self.hass, getattr(self, "_ctx", self)._config),
            )
    
        async def async_publish_ecl110_command(
            self,
            displace_value: float,
            heat_pump_on: bool,
            reason: str = "optimizer",
            boundary: bool = False,
        ) -> None:
            """Publish ECL110 displace command via direct `/set` topic and optional legacy JSON topic; at a step ``boundary`` only a change."""
            # #2 (gated): the standing learned curve bias joins after every
            # guard has had its say and before the configured displace clamp —
            # exactly where a user correcting an over-hot installer curve by
            # hand would apply it. Never positive: the bias may only cool.
            if getattr(self, "_ctx", self)._config.curve_learning_enabled:
                displace_value = displace_value + self._curve_learner.bias
            displace = float(
                np.clip(displace_value, self._ecl110_displace_min, self._ecl110_displace_max)
            )
            displace_int = int(round(displace))
            if boundary and heat_curve.already_sent(self._ecl110_last_payload, self._ecl110_current_displace, displace_int, heat_pump_on):
                return
    
            legacy_payload = heat_curve.ecl110_legacy_payload(
                reason, heat_pump_on, displace_int, self._current_action
            )
    
            self._ecl110_current_displace = float(displace_int)
    
            if await heat_curve.publish(
                self.hass, self.entry, getattr(self, "_ctx", self)._config, displace_int, legacy_payload,
                mode_off=self._mode == MODE_OFF, released=self._entry_released,
            ):
                self._ecl110_last_payload = legacy_payload  # a payload the fault hold kept back stays owed
    
        async def async_publish_current_action(self, reason: str = "optimizer", *, boundary: bool = False) -> None:
            """Publish the current action's MQTT command: the cycle's supply, the displace less
            the peak guard's nudge while it suppresses; at a step ``boundary`` only a change."""
            if not (action := self._current_action) or self._mode == MODE_OFF or _space_let_go(self):
                return
            nudge = PEAK_GUARD_DISPLACE_NUDGE_C if self._peak_guard.suppressing else 0.0
            await self.async_publish_ecl110_command(displace_value=float(action.get("displace_value", 0.0)) - nudge,
                                                    heat_pump_on=self._cycle_on(), reason=reason, boundary=boundary)
    
        def _cycle_on(self) -> bool:
            return pump_arbiter.cycle_supply(self.arbiter_inputs(), boost.held_for(self), bool((self._current_action or {}).get("heat_pump_on", False)))
    
        def _cut_action(self, by: HeatPumpOptimizer | None = None) -> None:
            """The one cut of the live plan, stamping the step; a re-cut (no ``by``) re-lays a boost."""
            plan, now = self._optimization_result, dt_util.now()
            if plan is not None:
                boost.adopt_plan(self, (by or HeatPumpOptimizer(self._thermal_model, _ctx_of(self)._opt_config)).get_current_action(plan, now))
            pump_arbiter.stamp_step(pump_arbiter.state_for(self), now)
            if by is None:
                self._overlay_boost()
    
        def _overlay_boost(self) -> None:
            boost.apply(self, boost.BoostOverlay(float(self._thermal_model.params.max_electrical_power),
                                                 float(_ctx_of(self)._opt_config.max_temp), float(self._ecl110_displace_max), ecl_min=float(self._ecl110_displace_min)))
    
        async def _async_step_tail(self, boundary: bool = False, reason: str = "scheduled_update") -> bool:
            """The step-derived writers the cycle and the step tick run, each best-effort; True
            where the frequency's rate limit refused a changed target (the tick retries it)."""
            await _best_effort_cycle_step(self._legionella.follower.async_follow, "Disinfection follower skipped: %s")
            await _best_effort_cycle_step(
                functools.partial(self.async_publish_current_action, reason, boundary=boundary), "ECL110 publish skipped: %s")
            pending = await _best_effort_cycle_step(self._command_frequency, "Frequency command skipped: %s")
            await _best_effort_cycle_step(self._command_valve_target, "Valve command skipped: %s")
            await _best_effort_cycle_step(self._async_drive_pumps, "Pump scheduling skipped: %s")
            return bool(pending)
    
        async def _command_valve_target(self) -> None:
            """Write the valve target to its controller, in ``smart_write`` mode.
    
            Commands the plan's target (static target or comfort ceiling), never
            the read-back entity, so a changed comfort band still reaches it.
            The write's tail (dedupe, arm, send, record) is
            ``mixing_valve.ValveTarget``'s; write failures are logged and
            swallowed so a balky valve never breaks planning.
            """
            ctx = getattr(self, "_ctx", self)
            params = ctx._thermal_params
            if params.mixing_valve_mode != mixing_valve.MODE_SMART_WRITE or self._mode == MODE_OFF or _space_let_go(self):
                return
            entity_id = ctx._config.mixing_valve_write_entity
            if not entity_id:
                _LOGGER.debug(
                    "smart_write selected but no valve write entity configured"
                )
                return
            target = params.mixing_valve_target or params.comfort_ceiling
            # When the plan carries a hold schedule, actuate the current step's
            # entry instead of the fixed recommendation: low between charging and
            # the peak so the tank keeps its heat, back up through the peak. Read
            # from the current action, which already resolved which step is now.
            planned = (self._current_action or {}).get("valve_target")
            if planned is not None:
                target = float(planned)
            kind = ctx._config.mixing_valve_write_target_kind
            if log_held(self, "valve_flow_needs_two_zone",
                        kind == mixing_valve.WRITE_TARGET_FLOW and not params.two_zone_enabled,
                        "mixing_valve_write_target_kind=flow needs two-zone"):
                return
            if kind == mixing_valve.WRITE_TARGET_FLOW:
                outdoor = ctx._current_state.outdoor_temperature
                target = self._thermal_model.flow_target_for_indoor(target, outdoor)
            valve, key = self._valve_target, number_restore.VALVE_RESTORE
            if not delivers_to(self.hass.states.get(entity_id)) or not await off_restore.in_flight(self.hass, self.entry, key, valve.command(
                target, lambda: off_restore.async_arm(self.hass, self.entry, ctx._config, key),
                lambda target_c: _valve_write_problem(self.hass, entity_id, target_c),
            )):
                return
            # One latch for both failures: its text says which, and the next
            # successful write clears it, so a valve that fails again warns again.
            if log_held(self, "valve_write", valve.problem is not None, "Valve write entity %s %s", entity_id, valve.problem):
                return
            _LOGGER.info(
                "Commanded mixing valve target %.1f °C via %s", target, entity_id
            )
        def _plan_age_minutes(self) -> float | None:
            """Minutes since the last successful solve; None before the first."""
            if self._last_optimization is None:
                return None
            # #1299: UTC instants — a shared ZoneInfo subtracts as wall clocks.
            return max(
                0.0, _utc_age_seconds(dt_util.now(), self._last_optimization) / 60.0
            )
    
        def _plan_is_stale(self) -> bool:
            """True when the plan is older than three solve cycles (min 90 min)."""
            age = self._plan_age_minutes()
            limit = plan_stale_limit_minutes(self.effective_config)
            return age is not None and limit is not None and age > limit
    
        async def _apply_action(self) -> None:
            """Apply current action as (heat_pump_on, displace_value)."""
            # #1644 (D1-s2-51): best-effort like the steps beside it -- an
            # arbiter raise used to fail the whole cycle and skip everything.
            await _best_effort_cycle_step(
                lambda: pump_arbiter.apply(self), "Pump arbiter apply skipped: %s"
            )
            await _best_effort_cycle_step(lambda: early_cutoff.arm(early_cutoff.state_for(self), self.arbiter_inputs, boost.held_for(self), self.entry.async_on_unload, entry=self.entry, spawn=self.tasks.spawn, frost_off=lambda: frost_hold.take_off(pump_arbiter.state_for(self), self.arbiter_inputs())), "Early cut-off arm skipped: %s")
            # Off and a stale plan write only the restore of what is still armed: a failed
            # one's retry, and the hand-back on staleness, which a latched fault holds.
            stale = _plan_let_go(self)
            await off_restore.async_cycle(self.hass, self.entry, _ctx_of(self)._config, self._mode == MODE_OFF, stale and not fault_hold.held(self.entry))
            if not self._current_action or self._mode == MODE_OFF:
                return
            if stale:
                # The action was cut from a plan whose horizon has slid out from
                # under it — its "cheap hour" may be the current peak. Stop
                # actuating, exactly as when no plan exists: the pump's own
                # weather-compensated curve holds comfort until a solve succeeds;
                # fixed-rule modes carry no horizon. DEBUG, not latched: age and
                # failures change every cycle, so EVENT_PLAN_STALE announces it.
                _LOGGER.debug("Plan is %.0f minutes old after %d failed solves; "
                              "holding comfort on the pump's own curve instead of "
                              "actuating it",
                              self._plan_age_minutes() or 0.0, self._solve_failures)
                return
    
            on = self._cycle_on()
            await self._write_supply(on)
            # Between cycles the step tick re-derives each step's writes (#2492, D16-s2-01).
            pump_arbiter.note_supply(pump_arbiter.state_for(self), pump_arbiter.SupplyWiring(
                self.arbiter_inputs, boost.held_for(self), self._write_supply, self.tasks.run,
                self._cut_action, functools.partial(self._async_step_tail, True)), on)
    
        async def _write_supply(self, on: bool) -> None:
            """The cycle's and the step tick's one supply gate: cooling return, cut-off, mode, block, minimums, frost hold, fault hold."""
            held = pump_arbiter.state_for(self)
            value, reason = await supply_hold.gated(on, self.entry, held, self.arbiter_inputs, boost.held_for(self), self._pump_signals, functools.partial(
                early_cutoff.allow_on, early_cutoff.state_for(self)), functools.partial(frost_hold.gate, held, self.arbiter_inputs), functools.partial(supply_hold.block_link, self, self.arbiter_inputs(), self._pump_signals))
            switch_entity = getattr(self, "_ctx", self)._config.heat_pump_switch_entity
            if switch_entity and value is not None:
                await pump_arbiter.write_supply(self, switch_entity, value, reason)
        # ------------------------------------------------------------------
        # Published state
        # ------------------------------------------------------------------
        #
        # ``_build_data_dict`` composes these. Each returns one domain, so a new
        # field is added next to its siblings rather than appended to a
        # two-hundred-line literal where nothing has a natural home.
    
        def _reading_ok(self, key: str) -> bool:
            """Whether ``key``'s configured entity produced a usable value.
    
            ``False`` for an unconfigured entity as well as for a stale, missing
            or non-numeric one, because all three publish the same thing: the
            thermal model's constructor default or its last seed, never a
            measurement. The entities gate on this so a default cannot be read as
            a reading.
            """
            health = self._input_health
            if health is None:
                return False
            reading = health.readings.get(key)
            return bool(reading is not None and reading.entity_id and reading.ok)
    
        def _thermal_view(self) -> ThermalView:
            """Measured and modelled temperatures, and the solar input."""
            ctx = _ctx_of(self)
            state = ctx._current_state
            # Conditional keys, not null keys: installs without the two-tank
            # topology publish exactly the attributes they published before
            # (issue #40's conditional-key pattern).
            two_tank: ThermalView = {}
            if ctx._thermal_params.two_tank_modelled:
                two_tank = {
                    "two_tank_modelled": True,
                    "wood_tank_temperature": state.wood_tank_temperature,
                }
            return {
                **two_tank,
                "indoor_temperature": state.room_temperature,
                "outdoor_temperature": state.outdoor_temperature,
                "slab_temperature": state.slab_temperature,
                "upper_floor_temperature": state.upper_floor_temperature,
                "lower_floor_temperature": state.lower_floor_temperature,
                "buffer_tank_temperature": state.buffer_tank_temperature,
                "floor_return_temperature": self._floor_return_temp,
                # Which of the temperatures above stand on a reading that
                # actually came in this cycle; see READING_SOURCES.
                "reading_ok": {
                    field: self._reading_ok(entity)
                    for field, entity in READING_SOURCES.items()
                },
                "solar_radiation": self._solar_radiation,
                "solar_heat_gain": self._thermal_model.compute_solar_gain(
                    self._solar_radiation
                ),
                "solar_source": self._solar_forecast_source(),
                "solar_forecast": self._solar_forecast_view(),
                "solar_diagnostics": (
                    self._open_meteo.diagnostics() if self._open_meteo else None
                ),
                "two_zone_enabled": ctx._thermal_params.two_zone_enabled,
                **_plan_settings_view(ctx._opt_config),
            }
        def _dhw_view(self) -> DhwView:
            """Hot water configuration and current demand state."""
            ctx = _ctx_of(self)
            params = ctx._thermal_params
            result = self._optimization_result
            # The optimizer may derive demand windows from the learned usage
            # profile when the user configured none, so prefer what it actually
            # planned against over what the configuration says.
            planned_windows = (
                (result.predictive_info or {}).get("dhw_windows") if result else None
            )
            return {
                "dhw_enabled": params.dhw_enabled,
                "dhw_temperature": (
                    self._dhw_temperature or ctx._current_state.dhw_temperature
                ),
                "dhw_setpoint": params.dhw_setpoint,
                "dhw_min_temperature": params.dhw_min_temp,
                "dhw_usage_profile": self._dhw_learner.hourly_profile,
                "dhw_hold_hours": round(self._thermal_model.dhw_hold_hours(), 1),
                "dhw_windows": planned_windows
                or format_windows(params.dhw_demand_windows),
                "dhw_schedule_enabled": params.dhw_schedule_enabled,
                "dhw_in_demand_window": self._dhw_in_demand_window(),
                "dhw_next_window_in_hours": self._dhw_next_window_in_hours(),
                "dhw_idle_min_temperature": params.dhw_idle_min_temp,
                "dhw_legionella_enabled": params.dhw_legionella_enabled,
                "dhw_legionella_cycle_active": params.legionella_cycle_active,
                "dhw_legionella_due_in_hours": self._legionella.due_in_hours(),
                **self._legionella.disinfect.view(),
                # T3: the inlet actually in force, the tank in shower terms
                # (#28) and the learned heavy-day statistics (#32/#20); the
                # setpoint sweep (#9) is priced in ``_build_data_dict``.
                "dhw_inlet_temperature": round(params.dhw_inlet_reference, 1),
                "dhw_mixed": self._dhw_mixed_water(),
                "dhw_draw_stats": {
                    label: {
                        "events": self._dhw_learner.draw_stats.count(label),
                        "p90_kwh": round(p90, 2)
                        if (p90 := self._dhw_learner.draw_stats.quantile(label, 0.9))
                        is not None
                        else None,
                    }
                    for label in labels_for(params.dhw_demand_windows)
                }
                if params.dhw_enabled
                else {},
            }
        def _learning_view(self) -> LearningView:
            """What the self-learning estimators currently believe.
    
            ``*_learned`` flags say whether a value is still the configured prior
            or has moved, which is the difference between "the default is wrong"
            and "the house really is like this".
            """
            ctx = _ctx_of(self)
            ring = self._snapshot_ring
            snaps = ring.snapshots
            install = probe_install(ctx._config)
            return {
                "dhw_cooling_rate": round(self._dhw_learner.standby.rate, 3),
                "dhw_cooling_samples": self._dhw_learner.standby.samples,
                "dhw_cooling_rate_learned": self._dhw_learner.standby.samples > 0,
                "buffer_cooling_rate": self._buffer_cooling_rate,
                "buffer_cooling_samples": self._buffer_cooling_samples,
                "buffer_cooling_rate_learned": self._buffer_cooling_samples > 0,
                # The scale is re-anchored on load when an options edit changes
                # the configured loss (#110, _reanchor_house_heat_loss_scale), so
                # the effective figure is the configured one times a scale fitted
                # against it; "learned" is the envelope grade's convergence rule.
                "house_heat_loss_scale": self._house_heat_loss_scale,
                "house_heat_loss_samples": self._house_heat_loss_samples,
                "house_heat_loss_learned": house_loss_converged(
                    self._house_heat_loss_samples
                ),
                "house_heat_loss_effective": _effective_house_heat_loss(
                    ctx._thermal_params, self._house_heat_loss_scale
                ),
                "lower_floor_loss_ratio": round(self._lower_floor_loss_ratio, 3),
                "lower_floor_loss_samples": self._lower_floor_loss_samples,
                "lower_floor_loss_learned": self._lower_floor_loss_samples > 0,
                "learner_progress": learner_progress_view(
                    ctx._current_state, ctx._thermal_params, ctx._config, snaps,
                    (self._house_heat_loss_samples, self._lower_floor_loss_samples, self._solar_aperture["n"]),
                    {k: boost.learning_freeze(self, r) for k, r in self._learner_freezes.items()}),
                "cop_scale": round(self._cop_scale, 3),
                **cop_law.basis_view(ctx._thermal_params.cop_map),
                "cop_samples": self._cop_samples,
                "measured_cop": self._measured_cop.cop,
                "measured_cop_at": None if self._measured_cop.at is None else self._measured_cop.at.isoformat(),
                "cop_refusal": self._measured_cop.refusal,
                "pump_max_power": getattr(self._optimization_result, "solve_band", None) or None,
                "cop_observability": cop_observability(
                    electric=install.cop_electric(), measured_heat=install.measured_heat,
                    estimated=install.cop_estimated, sensor=install.cop_sensor,
                ),
                "defrost_derate": self._defrost.factor(ctx._current_state.outdoor_temperature, self._current_humidity()),
                "defrost_samples": self._defrost.total_samples,
                # v5.3.0: how much of the derate rests on counted defrost time
                # rather than on the power-ratio inference, and — because a duty
                # counted from three-minute cloud polls misses short defrosts and
                # is therefore biased LOW — whether this install can measure it at
                # full resolution at all.
                "defrost_measured_samples": self._defrost.measured_samples,
                "defrost_flag_configured": bool(ctx._config.heat_pump_defrost_entity),
                "defrost_store_migrated": self._defrost.migrated,
                "defrost_buckets": self._defrost.summary(),
                "comfort_weight": ctx._opt_config.comfort_weight,
                "comfort_learning": self._comfort_learner.summary(),
                "system_identification": self._sysid.as_dict(),
                "accuracy": self._accuracy.summary(),
                # v5.3.0: the four heat-pump signals, resolved. Published
                # unconditionally — an install with none of them configured shows
                # "Unknown"/absent, which is itself the answer to "why is nothing
                # being suppressed".
                "heat_pump_signals": self._pump_signals.as_dict(),
                # T4a: the detectors and the insurance, all additive.
                "ventilation_active": self._vent_cusum.tripped,
                "ventilation_evidence": list(self._vent_cusum.evidence),
                "immersion_active": self._immersion_active,
                "immersion_evidence": list(self._immersion_log.evidence),
                "cop_health": {
                    "watched_buckets": _watched_cop_buckets(self._cop_baseline),
                    "alarm": self._cop_health_cusum.tripped,
                    "evidence": list(self._cop_health_cusum.evidence),
                },
                # T4b learners, all additive. Published even while gated off
                # (they read as empty/inert) so a user weighing the flags can
                # see what the learners would say.
                "capacity_envelope": {
                    "buckets": {
                        str(k * 3): [round(float(v[0]), 2), int(v[1]) if np.isfinite(v[1]) else 0]
                        for k, v in self._capacity_envelope.items()
                    },
                },
                "solar_aperture": {
                    "scale": round(float(self._solar_aperture["scale"]), 3),
                    "samples": int(self._solar_aperture["n"]) if np.isfinite(self._solar_aperture["n"]) else 0,
                },
                "internal_gains_profile": (
                    [round(float(g), 3) for g in self._internal_gains_profile]
                    if self._internal_gains_profile is not None
                    else None
                ),
                "heat_curve": self._curve_learner.summary(),
                "snapshots": {
                    "count": len(snaps),
                    "alarm": ring.alarmed,
                    "last_taken": snaps[-1].get("taken_at") if snaps else None,
                },
            }
        def _measurement_view(self) -> MeasurementView:
            """Optional measured inputs. All ``None`` on an install without them."""
            return {
                "measured_power": self._measured_power,
                "measured_house_power": self._measured_house_power,
                "measured_energy": self._measured_energy,
                "measured_power_available": self._measured_power is not None,
                "measured_heat_output_kw": self._flow_bias.heat_output_kw,
            }
    
        def _grid_view(self) -> GridView:
            """Prices, the capacity tariff and PV, i.e. what a kWh actually costs."""
            tariff = self._capacity_tariff()
            forecast = self._weather_forecast
            return {
                "current_price": self._get_current_price(),
                # The level the advisors' monthly figures are priced at (#2257).
                "recent_kwh_price": self._ledger.recent_kwh_price(dt_util.now()),
                "prices_available": len(self._prices),
                "weather_forecast_available": len(forecast),
                # The outdoor temperature the horizon starts on, beside the
                # count of the forecast it comes from: what the plan is priced
                # against, where `outdoor_temperature` without a thermometer is
                # the constructor default (#282).
                "outdoor_forecast_temperature": forecast_outdoor_now(forecast, dt_util.now()),
                "price_known_steps": self._price_known_steps,
                "price_prior": self._price_model.summary(),
                # T1: what the same metered month would have cost under each
                # contract type on the market, and the DSO fee actually paid.
                "contract_comparison": self._contract_comparison(),
                "current_grid_fee": round(self._current_grid_fee(dt_util.now()), 4),
                # T2: the headroom broadcast (#5), the fuse advisor's latest
                # answer (#3), the live guard's state (#7) and the recovery
                # window (#22).
                "power_headroom": self._power_headroom(),
                "fuse_advisor": {**self._fuse_advisor},
                "peak_guard_suppressing": self._peak_guard.suppressing,
                "peak_guard_evidence": list(self._peak_guard.evidence),
                "outage_recovery_active": self._outage_recovery_active(dt_util.now()),
                "peak_tariff_enabled": tariff.enabled,
                "peak_tariff": tariff.billing_summary() if tariff.enabled else {},
                "billed_peak_kw": round(self._peak_tracker.billed_peak_kw(tariff), 2),
                "peak_threshold_kw": round(self._peak_tracker.threshold_kw(tariff), 2),
                "peak_month": self._peak_tracker.month,
                "pv_enabled": _ctx_of(self)._config.pv_enabled,
                "pv": self._pv_summary,
                **scenario_offer.grid_view_bundle(self.hass, _ctx_of(self)._config, self._ledger, self._current_spot_price(), dt_util.now()),
                "receipts": [self._month_reports[k] for k in sorted(self._month_reports)],
                "plan_replay": self._accuracy.replay(dt_util.now()),
            }
    
        def _ecl110_view(self) -> Ecl110View:
            """Heat-curve control state for the ECL110 integration."""
            return {
                "ecl110_command_topic": self._ecl110_command_topic,
                "ecl110_state_topic": self._ecl110_state_topic,
                "ecl110_displace": self._current_action.get(
                    "displace_value", self._ecl110_current_displace
                ),
                "ecl110_effective_displace": (
                    _ctx_of(self)._current_state.ecl110_effective_displace
                ),
                "ecl110_last_payload": self._ecl110_last_payload,
            }
    
        def _external_heat_view(self) -> ExternalHeatView:
            return extheat.view(self._external_heat, boost.extheat_block_ignored(self))
    
        def configured_dhw_windows(self) -> str:
            """The hot-water windows as CONFIGURED, in the grammar the config flow
            and `apply_schedule` accept: the weekly form when the configuration
            names days ("weekdays 06:00-08:30, weekend 08:00-09:30"), the flat
            form otherwise, and "" when none are configured.
    
            Distinct from the plan sensor's `dhw_windows`, which is what the last
            solve planned against -- learned windows when nothing is configured,
            and one day's set of a weekly spec. The card's schedule editor edits
            the configuration, so it needs the configuration, not the plan's
            reading of it; before this the editor could neither show a weekly
            schedule nor save one without flattening it.
            """
            params = getattr(self, "_ctx", self)._thermal_params
            weekly = params.dhw_weekly_windows
            if weekly is not None:
                return format_weekly_windows(weekly)
            return format_windows(params.dhw_windows)
    
        def configured_quiet_windows(self) -> dict[str, str]:
            return quiet_windows.configured_specs(getattr(self, "_ctx", self)._config, getattr(getattr(getattr(self, "hass", None), "states", None), "get", None))
    
        def describe_setup(self) -> dict[str, Any]:
            """The configured topology, for every picture of the system.
    
            Item 32/33's single source: the config-flow overview and the card's
            setup page both consume this, so the two can never disagree about
            what the system looks like. Pure over configuration — not part of
            the data dict, because it only changes when the config does.
            """
            return topology.describe_setup(getattr(self, "_ctx", self)._config, self.hass.config.language)
    
        def _mixing_valve_view(self) -> MixingValveView:
            """The valve mode in force, and what a dumb valve should be set to.
    
            ``recommend_target`` has existed since v3.7.0 and nothing called it —
            the integration could recommend a setting and told nobody. The price
            ratio feeding it is cheapest over dearest of the currently published
            prices, so the reason can say when storing is not worth much today.
            """
            ctx = _ctx_of(self)
            params = ctx._thermal_params
            mode = params.mixing_valve_mode
            if not mixing_valve.is_throttling(mode):
                # No keys at all without a valve, so every existing capture of the
                # coordinator's data stays byte-for-byte identical.
                return {}
            totals = [
                finite_float(entry.get("total"), 0.0) for entry in self._prices
            ]
            positives = [t for t in totals if t > 0.0]
            ratio = (
                min(positives) / max(positives) if len(positives) >= 2 else None
            )
            rec = mixing_valve.recommend_target(
                comfort_min=ctx._opt_config.min_temp,
                comfort_max=ctx._opt_config.max_temp,
                price_ratio=ratio,
            )
            return {
                "mixing_valve_mode": mode,
                "valve_target_recommendation": {
                    "target": rec.target,
                    "reason": rec.reason,
                    "configured_target": params.mixing_valve_target or None,
                    "price_ratio": round(ratio, 3) if ratio is not None else None,
                },
            }
        def _build_data_dict(self) -> Payload:
            """Everything the entities read, assembled from the domain views."""
            result = self._optimization_result
    
            data: Payload = {
                "mode": self._mode,
                "current_action": self._current_action,
                "last_optimization": self._last_optimization,
                "next_optimization": self._next_optimization,
                # Staleness is judged where the data is read, not only where the
                # solve fails: a dashboard acting on `current_action` needs the
                # same "this plan is old" signal the actuator uses.
                "plan_age_minutes": round(age, 1) if (age := self._plan_age_minutes()) is not None else None,
                "plan_stale": self._plan_is_stale(),
                # M2: the same honesty for the weather the plan was built on.
                # None when the forecast is fresh; hours since the last
                # successful fetch when every fetch since has failed or come
                # back empty.
                "weather_forecast_stale_hours": self.weather_stale_hours(),
            }
            for view in (
                self._thermal_view,
                self._dhw_view,
                self._learning_view,
                self._measurement_view,
                self._grid_view,
                self._ecl110_view,
                self._external_heat_view,
                self._input_health_view,
                self._mixing_valve_view,
            ):
                data = {**data, **view()}
            ctx, cooling = _ctx_of(self), pump_arbiter.cooling_mode(self.arbiter_inputs(), self._pump_signals) is not None
            data["heat_pump_power_series"], data["house_power_series"] = _power_windows(self)
            data = {
                **data, **rooms.published(rooms.readings_of(self), rooms.lift_of(self)), **_fold_away(self._away_state, data),
                **_energy_totals_view(self._energy_totals), **wood_fuel_price(ctx._config),
                **hybrid_source.coordinator_payload(
                    ctx._config, flags=hybrid_source.flags_of(self), observed_state=hybrid_source.observed(self), reader_of=lambda: entry_reader(self.hass, ctx._config, now=dt_util.utcnow),
                    thermal_params=ctx._thermal_params, result=result, cooling=cooling, dt_hours=ctx._opt_config.dt_hours),
            }
            # The date the lifetime accumulators started: a number that answers
            # to no stated period reads as "very high", and this is the since.
            if self._energy_totals_since is None:
                self._energy_totals_since = dt_util.now().date().isoformat()
            data["energy_totals_counting_since"] = self._energy_totals_since
            data["dhw_advisor"] = self._dhw_setpoint_sweep(data.get("recent_kwh_price"))
            # Which of the battery's stores stand on a thermometer. Labelled
            # here rather than inside the view because this is where the
            # reading map is already assembled (#282).
            data["battery"] = battery_view.label_measured(self._battery_view(), data.get("reading_ok") or {})
            # T6: narrative, scores, starts, receipts, tiles and the last
            # diagnosis — one additive block, present even while everything in
            # it is gated off (it reads as empty/inert).
            data["insight"], data["freq_control"], data["currency"] = self._insight_view(), self._freq_view(), self.currency
            data["wood_fuel"] = wood_fuel_from_parts(
                ctx._config, external_heat=self._external_heat, opt_config=ctx._opt_config, thermal_params=ctx._thermal_params,
                current_state=ctx._current_state, result=result,
                local_tz=dt_util.DEFAULT_TIME_ZONE, partload_at=partload_factor,
            )
            if (room_view := room_source.view(room_source.states_for(self), ctx._config)) is not None:
                data["room_sources"] = room_view
            # Only surface the manual-plan key while an override is actually active,
            # so a plan-free solve (the golden fixtures included) is byte-for-byte
            # unchanged from before this feature existed.
            manual_state = self._manual_plan_state()
            if manual_state is not None:
                data["manual_plan"] = manual_state
    
            if result:
                _apply_result_payload(data, result, self._current_action, self._build_plan_views(result, self._current_action, cooling=cooling))
            else:
                _apply_unsolved_payload(data)
    
            return data
    
        # ==================================================================
        # Persistence for the new learners
        # ==================================================================
    
        async def _async_load_price_model(self) -> None:
            """Restore the learned diurnal price shape."""
            stored = await load_mapping(self._price_model_store, "price model")
            if stored is None:
                return
            self._price_learner.restore(stored)
    
        async def _async_save_price_model(self) -> None:
            store = self._price_model_store  # bound once: read twice below (D1-s2-52)
            async def save() -> None:
                await store.async_wait_for_read()
                await store.async_save(self._price_learner.store_payload())
            await save_held(store, "price model", save)
    
        async def _async_load_ledger(self) -> None:
            """Restore the monthly ledger (T1), then the start counter on every exit.
    
            The counter queued the edges the running signal confirmed before this
            read; its restore replays them over the stored count, after the
            ledger, so the wear lines they book are not overwritten (part D).
            """
            stored = await load_mapping(self._ledger_store, "ledger")  # a failed read is None
            if self._entry_released:
                return
            try:
                if stored is None:
                    return
                self._ledger = MonthlyLedger.from_dict(stored.get("ledger"))
                reports = stored.get("month_reports")
                if isinstance(reports, dict):
                    self._month_reports = stored_reports(reports, lambda key, part: admitted(
                        "ledger", {"month_reports": {key: part}}))
                book = driving_grade.stored_book(stored.get("score_day"), lambda part: admitted(
                    "ledger", {"score_day": part}))
                if book is not None:
                    self._score_day = book
                score = stored.get("operation_score")
                if isinstance(score, (int, float)) and np.isfinite(score):
                    self._operation_score = float(np.clip(score, 0.0, 100.0))
                driving_grade.restore(driving_grade.held(self), stored.get("operation_drivers"), lambda drivers: admitted(
                    "ledger", {"operation_drivers": drivers}))
                price_tiles.restore(price_tiles.book(self), stored.get("price_tiles"), lambda name, part: admitted(
                    "ledger", {"price_tiles": {name: part}}))
            finally:
                self._book_starts(self._start_counter.restore(stored.get("starts") if stored else None))
                scenario_offer.on_ledger_loaded(self.hass, self.entry, self._ledger, self._grid_fee_schedule, self._schedule_ledger_save)
    
        def _schedule_ledger_save(self) -> None:
            """Persist the ledger without blocking the settlement path."""
            self._spawn(self._async_save_ledger())
    
        async def _async_save_ledger(self) -> None:
            async def save() -> None:
                await self._ledger_store.async_wait_for_read()  # D1-s2-52
                await self._ledger_store.async_save(
                    {
                        "ledger": self._ledger.as_dict(),
                        # T6 riders — one store, one generation of money state.
                        "starts": self._start_counter.as_dict(),
                        "month_reports": self._month_reports,
                        "score_day": self._score_day,
                        "operation_score": self._operation_score,
                        "operation_drivers": driving_grade.as_stored(driving_grade.held(self), self._operation_score),
                        "fuse_advisor": dict(self._fuse_advisor),
                        "price_tiles": price_tiles.book(self),
                        "fuse_advisor_at": (
                            self._fuse_advisor_at.isoformat()
                            if self._fuse_advisor_at is not None
                            else None
                        ),
                    }
                )
            await save_held(self._ledger_store, "ledger", save)
    
        async def _async_load_accuracy(self) -> None:
            stored = await load_mapping(self._accuracy_store, "accuracy history")
            if stored is None:
                return
            self._accuracy = AccuracyTracker.from_dict(stored.get("accuracy"))
            # Additive keys: an older store has none; an older build ignores extras.
            self._dhw_accuracy = AccuracyTracker.from_dict(stored.get("dhw_accuracy"))
            self._defrost = DefrostDerate.from_dict(stored.get("defrost"))
            _publish_params(self, defrost_derate=self._defrost)
            self._peak_tracker = PeakTracker.from_dict(stored.get("peaks"))
            stored_mode = stored.get("mode")
            if isinstance(stored_mode, str) and stored_mode in OPERATION_MODES:
                self._mode = stored_mode
                boost.note_mode_change(self, None, stored_mode)  # ADR-005: boost is told a restored mode
            self._comfort_learner = ComfortLearner.from_dict(
                stored.get("comfort"),
                _ctx_of(self)._config.comfort_weight,
            )
            self._apply_comfort_weight()
        async def _async_save_accuracy(self) -> None:
            async def save() -> None:
                await self._accuracy_store.async_wait_for_read()  # D1-s2-52
                await self._accuracy_store.async_save_if_changed(
                    {
                        "accuracy": self._accuracy.as_dict(),
                        # v5.2.0: the tank's lead record, alongside the room's
                        # rather than inside it.
                        "dhw_accuracy": self._dhw_accuracy.as_dict(),
                        "defrost": self._defrost.as_dict(),
                        "peaks": self._peak_tracker.as_dict(),
                        "comfort": self._comfort_learner.as_dict(),
                        # Mode resets to auto on every reload; persist it.
                        "mode": self._mode,
                    },
                )
            await save_held(self._accuracy_store, "accuracy history", save)
    
        async def _async_load_energy_totals(self) -> None:
            stored = await load_mapping(self._energy_store, "energy totals")
            if stored is None:
                return
            for key in list(self._energy_totals):
                value = stored.get(key)
                if isinstance(value, (int, float)) and np.isfinite(np.float64(value)):
                    # The kWh accumulators (TOTAL_INCREASING) must never go backwards,
                    # or HA reads a meter reset; the cost ones are signed TOTALs, and
                    # a floor at zero would book a false step at every restart.
                    floor = self._energy_totals[key] if key.endswith("_kwh") else -np.inf
                    self._energy_totals[key] = max(floor, float(value))
            since = stored.get("since")
            if isinstance(since, str) and since:
                self._energy_totals_since = since
            # A long silence before this restart reads as a power cut (#22).
            self._detect_outage(
                stored.get("last_tick"), "last_tick" in self._energy_store.bounded
            )
    
        async def _async_save_energy_totals(self) -> None:
            async def save() -> None:
                await self._energy_store.async_wait_for_read()  # D1-s2-52
                await self._energy_store.async_save_if_changed(
                    {
                        **self._energy_totals,
                        # The accumulators' stated period ("since"): written once
                        # and then never -- a lifetime counter's start date does
                        # not move, and the content-hash skip is what keeps this
                        # store from writing every cycle for an unchanging field.
                        "since": self._energy_totals_since,
                        # The outage detector's heartbeat (#22): the last instant
                        # this coordinator was alive. Numeric-key loaders skip it.
                        # It advances every cycle, so this store writes every
                        # cycle — the skip cannot be allowed to starve the
                        # heartbeat, or a plain restart reads as a power cut.
                        "last_tick": dt_util.now().isoformat(),
                    },
                )
            await save_held(self._energy_store, "energy totals", save)
    
        def month_channel_totals(self, line: str) -> tuple[float, float] | None:
            """This month's (kWh, cost) for one accumulator channel.
    
            Booked per settlement alongside the lifetime fold, from the same
            numbers, so the two can never disagree. None while the month is
            still empty — an absent figure, never a zero that would read as
            "measured nothing".
            """
            entry = self._ledger.line(month_key(dt_util.now()), line)
            if not entry:
                return None
            return float(entry.get("kwh", 0.0)), float(entry.get("sek", 0.0))
    
        # ==================================================================
        # Manual plan override
        # ==================================================================
    
        async def _async_load_manual_plan(self) -> None:
            """Restore a persisted override, discarding it if already expired.
    
            A plan set at 18:00 must still hold after a restart at 19:00 on the same
            day; one whose expiry has already passed is dropped on restore so it can
            never resurrect stale pins into a fresh horizon.
            """
            try:
                stored = await self._manual_plan_store.async_load()
            except Exception as err:  # noqa: BLE001
                _LOGGER.debug("Could not load manual plan: %s", err)
                return
            if not stored:
                return
            try:
                override = ManualOverride.from_dict(stored)
            except (ManualPlanError, AttributeError, TypeError) as err:
                # from_dict expects a mapping, so a corrupted or hand-edited
                # .storage file holding a list or a bare string raises something
                # other than ManualPlanError. A bad file must cost the user their
                # override, not their whole integration setup.
                _LOGGER.warning("Discarding unreadable stored manual plan: %s", err)
                await self._manual_plan_store.async_save({})
                return
            if override.is_expired(dt_util.now()):
                await self._manual_plan_store.async_save({})
                return
            self._manual_override = override
    
        async def _async_save_manual_plan(self) -> None:
            override = self._manual_override
            await save_held(self._manual_plan_store, "manual plan", lambda: self._manual_plan_store.async_save(
                {} if override is None else override.to_dict()))
    
        def _horizon_step_starts(self, solve_now: datetime, n_steps: int) -> list[datetime]:
            """The instant each solved step begins, matching the optimizer's own."""
            return utc_step_starts(
                solve_now,
                n_steps,
                timedelta(hours=getattr(self, "_ctx", self)._opt_config.dt_hours),
            )
    
        def _manual_pins(
            self, solve_now: datetime, n_steps: int
        ) -> tuple[np.ndarray | None, np.ndarray | None]:
            """Per-step pin arrays for the active override, or ``(None, None)``.
    
            Returns ``None`` for a channel left automatic (or when no override is in
            force / it has expired), so a solve with no manual plan is byte-for-byte
            identical to one from before this feature existed.
    
            Expiry is judged at the snapped ``solve_now``, deliberately: an
            override expiring 12:05 still pins step 0 of a 12:07 solve, because
            that step IS [12:00, 12:15) and the override covered its start.
            ``channel_pins`` already frees every step starting at or past the
            expiry, so this is the grid's own semantics, not a grace period.
            """
            override = self._manual_override
            if override is None:
                return None, None
            if override.is_expired(solve_now):
                # Drop it eagerly; the next save persists the cleared state.
                self._manual_override = None
                self._spawn(self._async_save_manual_plan())
                return None, None
            step_starts = self._horizon_step_starts(solve_now, n_steps)
            space = override.channel_pins(CHANNEL_SPACE, step_starts)
            dhw = override.channel_pins(CHANNEL_DHW, step_starts)
            return (
                np.array(space, dtype=float) if space is not None else None,
                np.array(dhw, dtype=float) if dhw is not None else None,
            )
    
        def _manual_plan_state(self) -> ManualPlan | None:
            """The override state the plan sensors expose, or ``None`` when inactive.
    
            Expiry is judged at the snapped solve anchor, the same clock the
            pins were built against: judged at raw ``now`` instead, an override
            expiring mid-step read "inactive" here while the live plan still
            forced the step the anchor pinned — the sensor contradicting the
            actuation for up to a quarter hour.
            """
            override = self._manual_override
            if override is None or override.is_expired(
                plan_step_start(dt_util.now())
            ):
                return None
            return {
                "active": True,
                "expires_at": override.expires_at.isoformat(),
                "space_slots": override.normalized_slots(CHANNEL_SPACE),
                "dhw_slots": override.normalized_slots(CHANNEL_DHW),
                "released_space": list(override.released_space),
                "released_dhw": list(override.released_dhw),
            }
    
        async def async_apply_manual_plan(
            self, override: ManualOverride
        ) -> dict[str, Any]:
            """Store a validated override, persist it, and re-solve immediately.
    
            The override arrives already validated (the service layer builds it via
            ``manual_plan.build_override`` so a rejected call never reaches here),
            so this only has to adopt it, persist it and trigger a refresh. Returns
            the stored summary for the service response.
            """
            await self._manual_plan_store.async_wait_for_read()
            self._manual_override = override
            await self._async_save_manual_plan()
            await self.async_request_refresh()
            # The solver's own horizon length. `len(self._prices)` counts *hourly*
            # price entries, so using it would measure a 15-minute-step horizon in
            # hours and under-report the pins -- reporting zero for an evening plan
            # that had in fact applied perfectly well. Counted on the snapped
            # anchor, the same lattice the refresh just triggered will solve on;
            # a raw-instant lattice counts slot edges differently and the
            # reported figure would disagree with the plan by one step.
            step_starts = self._horizon_step_starts(
                plan_step_start(dt_util.now()), getattr(self, "_ctx", self)._opt_config.n_steps
            )
            return {
                "expires_at": override.expires_at.isoformat(),
                "space_slots": override.normalized_slots(CHANNEL_SPACE),
                "dhw_slots": override.normalized_slots(CHANNEL_DHW),
                "pinned_space_steps": override.pinned_step_count(
                    CHANNEL_SPACE, step_starts
                ),
                "pinned_dhw_steps": override.pinned_step_count(CHANNEL_DHW, step_starts),
            }
    
        async def async_clear_manual_plan(self) -> None:
            """Remove any override and re-solve so the plan reverts to automatic."""
            await self._manual_plan_store.async_wait_for_read()
            self._manual_override = None
            await self._async_save_manual_plan()
            await self.async_request_refresh()
    
        # ==================================================================
        # Price horizon modelling (item 7)
        # ==================================================================
    
        async def _async_learn_price_shape(self) -> None:
            """Fold any newly complete price days into the learned shape."""
            if not getattr(self, "_ctx", self)._config.price_prior_enabled:
                return
            # #2674: the setup refresh folds before the startup read may have
            # landed, and the read would replace the folded day.
            await self._price_model_store.async_wait_for_read()
            if self._price_learner.fold(self._prices):
                await self._async_save_price_model()
    
        @property
        def _price_model(self) -> PriceShapeModel:
            """The learned shape, read-only: ``_price_learner`` owns it."""
            return self._price_learner.model
    
        def _price_prior(self) -> PriceShapeModel | None:
            if not getattr(self, "_ctx", self)._config.price_prior_enabled:
                return None
            return self._price_model
    
        # ==================================================================
        # Capacity tariff (item 8)
        # ==================================================================
    
        def _capacity_tariff(self) -> CapacityTariff:
            ctx = getattr(self, "_ctx", self)
            cfg = ctx._config
            return CapacityTariff(
                enabled=cfg.peak_tariff_enabled,
                price_per_kw=ctx._config.peak_tariff_price_per_kw,
                peaks_averaged=int(
                    ctx._config.peak_tariff_peaks_averaged
                ),
                window_minutes=int(
                    ctx._config.peak_tariff_window_minutes
                ),
                months=self._tariff_months(),
                peak_hours=self._tariff_hours(),
                weekdays_only=ctx._config.peak_tariff_weekdays_only,
                distinct_days=cfg.peak_tariff_distinct_days,
                offpeak_factor=ctx._config.peak_tariff_offpeak_factor,
            )
        def _tariff_months(self) -> frozenset[int]:
            """The #13 month mask, empty (= every month) when unset or broken."""
            return peak_tariff_months(getattr(self, "_ctx", self)._config.peak_tariff_months)
    
        def _tariff_hours(self) -> tuple[Any, ...]:
            """The #13 peak-hour windows, empty (= every hour) when unset."""
            return peak_tariff_hours(getattr(self, "_ctx", self)._config.peak_tariff_hours)
    
        def _track_realised_peak(self) -> None:
            """Fold the current whole-house draw into this month's peaks.
    
            Without a house meter the pump's own draw is all that can be seen, so
            the peak is under-stated; a meter's own reading is the payload's
            ``house_power_series`` (#1460).
            """
            tariff = self._capacity_tariff()
            if not tariff.enabled:
                return
            measured = self._measured_house_power
            house = self._measured_power if measured is None else measured
            if house is None:
                house = self._commanded_power()
            self._peak_tracker.observe(dt_util.now(), float(house), tariff,
                                       measured_house_kw=measured)
    
        # ==================================================================
        # Live peak guard (#7), fuse (#3/#5) and outage recovery (#22) — T2
        # ==================================================================
    
        async def _async_setup_defrost_watch(self) -> None:
            """Follow the defrost flag's transitions, when one is configured.
    
            Registration is conditional on the slot being filled, so an install
            without a defrost sensor carries no listener at all — the same
            discipline as the peak guard above.
    
            The listener is not an optimisation. Home Assistant fires no
            state-change event when a value is rewritten unchanged, so the
            per-cycle read is what supplies the flag's *level*; and a defrost runs
            for minutes inside an interval of thirty, so the per-cycle read alone
            would sample the flag at one instant and settle a real defrost as a
            confident duty of zero. Each source sees what the other cannot.
            """
            entity = getattr(self, "_ctx", self)._config.heat_pump_defrost_entity
            # #236: released means the entry is gone; registering now would leak.
            if not entity or self._entry_released:
                return
            self._unsub_defrost = async_track_state_change_event(
                self.hass, [entity], self._on_defrost_event
            )
            _LOGGER.info("Defrost duty measured from %s", entity)
    
        @callback
        def _on_defrost_event(self, event: Event[EventStateChangedData]) -> None:
            """One defrost flag transition: accrue on-time. Arithmetic only.
    
            ``@callback`` for the same reason as ``_on_power_event``: without it
            the helper dispatches to an executor thread and the window's
            accumulators race the update loop.
    
            Deliberately NOT freshness-guarded. A transition is a report by
            definition — it arrived, so it is current — and applying the reader's
            horizon to an event that has just fired would be nonsense. The
            horizon's job is to expire the per-cycle *level*, which is the reading
            that can go quietly out of date.
            """
            raw = getattr(getattr(event, "data", {}).get("new_state"), "state", None)
            flag = None
            if raw is not None and str(raw).lower() not in ("unknown", "unavailable"):
                flag = parse_bool(raw)
            self._defrost_window.observe(dt_util.now(), flag)
    
        async def _async_setup_peak_guard(self) -> None:
            """Register the meter listener when the guard is on and a meter exists (the whole house's, the
            billed quantity, else the pump's); an opt-out install has none. A lever-less one registers too
            (``warn_if_dormant`` names why): it is the tariff tracker's weighted fold, and ``GuardState.update`` holds."""
            ctx = getattr(self, "_ctx", self)
            # #236's latch as well -- see ``_release_registrations``.
            if self._entry_released or not ctx._config.peak_guard_enabled:
                return
            entity = ctx._config.house_power_entity or ctx._config.heat_pump_power_entity
            self._peak_guard.warn_if_dormant(entity)
            if not entity:
                return
            self._unsub_peak_guard = async_track_state_change_event(
                self.hass, [entity], self._on_power_event
            )
            _LOGGER.info("Peak guard listening on %s", entity)
        @callback
        def _on_power_event(self, event: Event[EventStateChangedData]) -> None:
            """One meter reading: fold, project, and flip the flag on crossings.
    
            Never solves, never blocks: the only work here is arithmetic on the
            open metering window and, on a *transition*, scheduling the
            already-async actuation. A chatty meter is throttled to one
            processed event per ``MIN_EVENT_SPACING_S``.
    
            ``@callback`` is load-bearing, not a style choice: without it the
            event helper dispatches this to an executor thread, where
            ``async_create_task`` raises and the tracker accumulators race the
            update loop.
            """
            ctx = _ctx_of(self)
            new_state = getattr(event, "data", {}).get("new_state")
            if new_state is None:
                return
            now = dt_util.now()
            if self._peak_guard.throttled(now):
                return
            tariff = self._capacity_tariff()
            fuse = self._fuse_kw()
            if not tariff.enabled and fuse is None:
                return
            kw = state_power_kw(new_state)
            if kw is None:
                return
    
            # Time-weighted fold (#7): the listener knows real sample spacing,
            # which the 30-minute tick never did. Clamped so a reconnecting
            # meter cannot claim an hour-long sample.
            dt_h: float | None = None
            if self._guard_last_fold is not None:
                spacing = utc_elapsed_seconds(now, self._guard_last_fold) / 3600.0
                if 0.0 < spacing <= 0.25:
                    dt_h = spacing
            self._guard_last_fold = now
            if tariff.enabled:
                self._peak_tracker.observe(now, kw, tariff, dt_hours=dt_h)
    
            key, mean, elapsed, factor = self._peak_tracker.window_snapshot(
                now, tariff
            )
            projection = project_window_mean(mean, elapsed, kw, tariff.window_minutes)
            margin = ctx._config.peak_guard_margin_kw
            # Two independent lines can be crossed, each in its own currency.
            # The tariff bills this window's kW scaled by the #13 masks, so the
            # comparison is billed-equivalent on BOTH sides — a half-rate night
            # window projects half as much, a free one cannot cross at all.
            # The fuse is raw physics: projected window mean is the wrong
            # quantity for a breaker, but staying under it on average is still
            # the conservative guard behaviour, and the instantaneous
            # protection is the breaker's own job. The guard folds in whichever
            # line is worse off right now.
            candidates: list[tuple[float, float]] = []
            if tariff.enabled and factor > 0.0:
                candidates.append(
                    (projection * factor, self._peak_tracker.threshold_kw(tariff))
                )
            if fuse is not None:
                candidates.append((projection, fuse))
            proj_eff, threshold = max(
                candidates,
                key=lambda pair: pair[0] - pair[1],
                default=(projection, float("inf")),
            )
            changed = self._peak_guard.update(
                now,
                key,
                proj_eff,
                threshold,
                margin,
                floor_hold=self._guard_floor_hold(),
            )
            if changed:
                ctx.publish(self, peak_guard_active=self._peak_guard.suppressing)
                self.tasks.spawn(self._async_peak_guard_transition())
        def _guard_floor_hold(self) -> bool:
            """Whether a hard floor outranks suppression right now.
    
            A cold tank or a breached comfort floor means the house needs the
            heat more than the bill needs protecting — the guard must refuse to
            engage and release immediately.
            """
            ctx = getattr(self, "_ctx", self)
            params = ctx._thermal_params
            state = ctx._current_state
            if params.dhw_enabled and state.dhw_temperature < params.dhw_min_temp:
                return True
            floor = self._delivered_floor(dt_util.now())
            return any(t < floor for t in pump_schedule.zone_temps(state, params.two_zone_enabled))
    
        def _delivered_floor(self, now: datetime) -> float:
            """The floor the space-pump and power-guard rails hold now (``away.delivered_floor_c``)."""
            ctx = getattr(self, "_ctx", self)
            return away_mode.delivered_floor_c(ctx._opt_config, self._away_state, now, away_mode.holiday_dates(
                self.hass, ctx._config.holiday_calendar_entity, now), ctx._current_state.outdoor_temperature,
                self._mold_floor_series)
        async def _async_peak_guard_transition(self) -> None:
            """Actuate one suppression transition — and only transitions.
    
            The publish carries the nudge while the guard suppresses, at the step
            covering now (``pump_arbiter.step_transition``). The DHW hold itself
            rides ``ThermalState.peak_guard_active`` through the same
            discretionary-suppression gate external heat uses, at the next
            solve — no solve happens here.
            """
            reason = "peak_guard" if self._peak_guard.suppressing else "peak_guard_release"
            await pump_arbiter.step_transition(
                pump_arbiter.state_for(self), functools.partial(self.async_publish_current_action, reason=reason), reason)
            self.async_update_listeners()
    
        def _fuse_kw(self) -> float | None:
            """The main fuse's continuous capacity, or None when unconfigured."""
            return self.effective_config.fuse_kw()
        def _power_headroom(self) -> PowerHeadroom:
            """How many kW the house can draw right now without new cost (#5).
    
            ``min(fuse, capacity threshold) − current house draw``, clamped at
            zero, with the per-step horizon headroom in attributes so a charger
            automation can follow the plan, not just the instant.
            """
            fuse = self._fuse_kw()
            tariff = self._capacity_tariff()
            threshold = (
                self._peak_tracker.threshold_kw(tariff)
                if tariff.enabled
                else float("inf")
            )
            limits = [
                v
                for v in (fuse, threshold)
                if v is not None and np.isfinite(v)
            ]
            if limits:
                limit = float(min(limits))
                limit_source = "main fuse" if limit == fuse else "capacity threshold"
            elif tariff.enabled and tariff.sample_factor(dt_util.now()) > 0.0:
                # A capacity tariff with no reference peak yet. `threshold_kw`
                # answers +inf there, which means "do not let the peak term
                # distort the plan" -- it does not mean the house may draw
                # freely, and this sensor asks a different question: how many kW
                # can be drawn right now *without new cost*. With no peak
                # recorded the month's bill is set from the first window, so no
                # kW is free and the true answer is 0.0, never no answer: a charger
                # automation follows this entity while the month's peak is set.
                limit = 0.0
                limit_source = "capacity tariff with no peak reference yet"
            else:
                # Neither a fuse nor a capacity term that bills this window.
                # Nothing bounds the house that this integration knows about,
                # and saying nothing is the honest answer.
                return {"available": False}
    
            if self._measured_house_power is not None:
                house_now = float(self._measured_house_power)
                source = "house meter"
            elif self._measured_power is not None:
                house_now = float(self._measured_power)
                source = "heat pump meter only (baseline load invisible)"
            else:
                house_now = float(self._current_action.get("power", 0.0)) + float(
                    self._current_action.get("dhw_power", 0.0)
                )
                source = "planned power only (no meter)"
    
            out: PowerHeadroom = {
                "available": True,
                "limit_kw": round(limit, 3),
                "headroom_kw": round(max(0.0, limit - house_now), 3),
                "baseline_source": source,
                "limit_source": limit_source,
            }
            result = self._optimization_result
            if result is not None and result.power_schedule:
                planned = np.asarray(result.power_schedule, dtype=float)
                if result.dhw_power_schedule:
                    dhw = np.asarray(result.dhw_power_schedule, dtype=float)
                    planned = planned + dhw[: planned.size]
                baseline = self._baseline_house_load(planned.size)
                steps = np.clip(limit - planned - baseline, 0.0, None)
                out["horizon_headroom_kw"] = [
                    round(float(v), 2) for v in steps[:48]
                ]
            return out
    
        async def _maybe_run_fuse_advisor(self, record: SolveRecord) -> None:
            """The monthly what-if: would this house run under the next fuse (#3).
    
            At most weekly, through the existing simulate harness and executor,
            against the inputs ``record``'s plan was solved with. The answer is
            published on the Monthly Peak sensor; nothing here actuates.
            """
            ctx = getattr(self, "_ctx", self)
            fuse = self._fuse_kw()
            if fuse is None:
                return
            amps = ctx._config.main_fuse_amperes
            smaller = max(
                (a for a in FUSE_LADDER_A if a < amps), default=None
            )
            if smaller is None:
                return
            if self._fuse_advisor_at is None:
                if (loaded := await _stored_fuse_advisor(self._ledger_store)) is not None:
                    self._fuse_advisor, self._fuse_advisor_at = loaded
            # A blocked channel is not evidence about the house's real demand.
            if self._pump_signals.space_blocked or self._pump_signals.dhw_blocked:
                _LOGGER.debug(
                    "Skipping the fuse advisor: the heat pump's mode (%s) is "
                    "suppressing a channel, so this horizon is not evidence "
                    "about the house's demand",
                    self._pump_signals.mode.label,
                )
                return
            now = dt_util.now()
            if (
                self._fuse_advisor_at is not None
                and (dt_util.as_utc(now) - dt_util.as_utc(self._fuse_advisor_at)
                ).total_seconds() < 7 * 24 * 3600.0
                and self._fuse_advisor.get("month") == month_key(now)
            ) or not solve_gate.admit_background(solve_gate.gate_for(self)):  # D9-s1-02
                return
    
            candidate_kw = self.effective_config.fuse_kw_at(smaller)
            baseline_now = float(self._baseline_house_load(1)[0])
            cap_kw = max(0.0, candidate_kw - baseline_now)
            simulated = await self.async_simulate(  # the background path (#1753)
                {"power_cap_kw": cap_kw}, limited=False, base=record, steady=True
            )
            echoed = (simulated.get("overrides") or {}).get("power_cap_kw")
            if "error" in simulated or echoed != cap_kw:
                # Failed what-if: retry tomorrow, keep last verdict. (A
                # rate-limited answer can no longer reach here: the advisor
                # solves user-limit-free, #1753.)
                self._fuse_advisor_at = now - timedelta(days=6)
                if "candidate_kw" not in self._fuse_advisor:
                    self._fuse_advisor = {
                        "month": month_key(now),
                        "candidate_fuse_a": int(smaller),
                        "error": simulated.get("error", "rate_limited"),
                    }
                return
            self._fuse_advisor_at = now
            breach = float(simulated.get("power_cap_breach_c") or 0.0)
            # Blame the cap only for extra cold vs the uncapped baseline.
            base_cold = simulated.get("baseline_min_room_temperature")
            sim_cold = simulated.get("min_room_temperature")
            if breach > 0.0 and base_cold is not None and sim_cold is not None:
                breach = max(0.0, min(breach, float(base_cold) - float(sim_cold)))
            peak = float(simulated.get("projected_peak_kw") or 0.0)
            self._fuse_advisor = {
                "month": month_key(now),
                "current_fuse_a": int(amps),
                "candidate_fuse_a": int(smaller),
                "candidate_kw": round(candidate_kw, 2),
                "feasible": breach <= 0.05,
                "comfort_shortfall_c": round(breach, 2),
                "worst_margin_kw": round(candidate_kw - peak, 2),
                "cost_delta_sek_month": simulated.get(whatif.STEADY_KEY),
            }
        def _outage_recovery_active(self, now: datetime) -> bool:
            return (
                self._outage_recovery_until is not None
                and utc_elapsed_seconds(self._outage_recovery_until, now) > 0
            )
    
        def _outage_dhw_hold(self, now: datetime, floor: float | None = None) -> bool:
            """Whether recovery is still queueing hot water behind space (#22).
    
            Never while the tank is genuinely low: post-outage the water may
            already be cold, and a delay that leaves a family without hot water
            to protect a tariff is the wrong trade. ``floor`` is the DHW minimum
            the solve plans with (an away setback lowers it); the configured one
            when omitted.
            """
            ctx = getattr(self, "_ctx", self)
            if self._outage_dhw_until is None or utc_elapsed_seconds(self._outage_dhw_until, now) <= 0:
                return False
            params = ctx._thermal_params
            if floor is None:
                floor = params.dhw_min_temp
            if params.dhw_enabled and ctx._current_state.dhw_temperature < floor:
                return False
            return True
        def _detect_outage(self, last_tick_iso: str | None, ahead: bool = False) -> None:
            """Open the staggered-recovery window after a real gap (#22)."""
            if not getattr(self, "_ctx", self)._config.outage_recovery_enabled:
                return
            now = dt_util.now()
            if (reading := _outage_reading(last_tick_iso, now, ahead)) is None:
                return
            self._outage_recovery_until = utc_shift(now, timedelta(
                hours=OUTAGE_RECOVERY_HOURS
            ))
            self._outage_dhw_until = utc_shift(now, timedelta(
                minutes=OUTAGE_DHW_DELAY_MINUTES
            ))
            _LOGGER.warning(
                "%s reads as an outage; staggered recovery active for %.1f h "
                "(hot water queued %.0f min behind space heating)",
                reading,
                OUTAGE_RECOVERY_HOURS,
                OUTAGE_DHW_DELAY_MINUTES,
            )
    
        # ==================================================================
        # Model & learning insurance (v4.0.0 T4a)
        # ==================================================================
    
        def _detect_immersion(self) -> None:
            """#11: notice the immersion element wearing the pump's meter.
    
            Measured draw beyond ``nameplate × IMMERSION_FACTOR`` while the
            plan commands heat cannot be the compressor. Two agreeing samples
            latch, two clear ones release — one meter spike does nothing.
            While latched the COP learner skips (a resistive kW in the ratio
            reads as catastrophic efficiency) and the settlement books the
            excess as its own ledger line.
    
            #1067: a configured DHW booster books an event too, on its RISING
            EDGE only — one per run, matching what the latch above books per
            latch, so ``_immersion_dhw_margin`` can add the two. It never
            touches ``_immersion_active``: that latch is the meter's, and a flag
            cannot release it. Events are read only behind
            ``CONF_IMMERSION_FEEDBACK_ENABLED``, off by default.
            """
            measured = self._measured_power
            params = getattr(self, "_ctx", self)._thermal_params
            now = dt_util.now()
            if immersion_over(measured, params, self._commanded_power()):
                self._immersion_over_count += 1
                self._immersion_clear_count = 0
                if not self._immersion_active and self._immersion_over_count >= 2:
                    self._immersion_active = True
                    self._immersion_log.note(
                        now,
                        f"measured {measured:.1f} kW over {params.max_electrical_power:.1f} kW "
                        "nameplate; immersion element running",
                    )
                    self._immersion_events.append(now.isoformat())
                    del self._immersion_events[:-20]
                    _LOGGER.info(
                        "Immersion element detected (%.1f kW measured, %.1f kW "
                        "nameplate)",
                        measured,
                        params.max_electrical_power,
                    )
            else:
                self._immersion_clear_count += 1
                self._immersion_over_count = 0
                if self._immersion_active and self._immersion_clear_count >= 2:
                    self._immersion_active = False
                    self._immersion_log.note(now, "draw back under nameplate; released")
            if self._pump_signals.electric_heat.dhw_booster_started:
                self._immersion_events.append(now.isoformat())
                del self._immersion_events[:-20]
    
        # -- T5 comfort floors (#16 #54), both gated ---------------------------
    
        def _confidence_margins(self, n_steps: int) -> np.ndarray | None:
            """#16: raise the floor by the model's own expected error per lead.
    
            ``sigma(lead) × (1 − trust)``, hard-capped: a model with a good
            recent record (trust → 1) margins nothing however noisy the long
            buckets look, and no history means sigma 0 means None — the
            byte-inert fresh-install case. The cap plus the damping is also
            what keeps the loop (margin → different plan → different errors)
            from oscillating: the margin can only shrink as accuracy improves.
            """
            ctx = getattr(self, "_ctx", self)
            if not ctx._config.confidence_margins_enabled:
                return None
            damp = 1.0 - self._accuracy.trust()
            if damp <= 1e-9:
                return None
            dt_h = max(ctx._opt_config.time_step_minutes, 1.0) / 60.0
            margins = np.array(
                [
                    min(
                        self._accuracy.sigma((i + 1) * dt_h) * damp,
                        CONFIDENCE_MARGIN_CAP_C,
                    )
                    for i in range(n_steps)
                ],
                dtype=float,
            )
            return margins if bool(np.any(margins > 1e-9)) else None
        def _indoor_humidity_value(self) -> float | None:
            """The measured indoor relative humidity, %, or None."""
            entity_id = getattr(self, "_ctx", self)._config.indoor_humidity_entity
            if not entity_id:
                return None
            # A frozen sensor holds a raised mold floor forever; with no live
            # reading the floor vanishes instead — the fail-safe direction the
            # inputs module prescribes for every optional sensor.
            reading = entry_reader(
                self.hass, getattr(self, "_ctx", self)._config, now=dt_util.utcnow
            ).read(CONF_INDOOR_HUMIDITY_ENTITY, entity_id=entity_id)
            value = reading.value if reading.ok else None
            return value if value is not None and 0.0 < value <= 100.0 else None
    
        def _mold_floor_series(
            self, outdoor: np.ndarray, target_cap: float | None = None
        ) -> np.ndarray | None:
            """#54: the per-step room floor keeping every surface under mold RH.
    
            Double-gated — the flag AND a humidity entity with a live reading.
            The measured vapour pressure is held constant across the horizon
            (cooling the room does not remove moisture), and the floor is
            capped at the comfort target: heating past target to fight mold is
            dehumidification's job, not the heat pump's.
    
            The cap is the CONFIGURED target, never the live one: the away
            setback lowers ``ctx._opt_config.target_temp``, and capping at
            that would disarm the guard exactly when mold risk peaks — a cold,
            damp, unheated house. For the same reason this floor deliberately
            outranks the open-window relax: a tripped window detector lowers
            the comfort floor, not the physics of condensation. What-if solves
            pass ``target_cap`` so a simulated target override gets a
            consistently capped floor.
            """
            ctx = getattr(self, "_ctx", self)
            if not ctx._config.mold_guard_enabled:
                return None
            rh = self._indoor_humidity_value()
            room = ctx._current_state.room_temperature
            if rh is None or room is None or not np.isfinite(room):
                return None
            frsi = ctx._config.thermal_bridge_frsi
            floors = np.array(
                [
                    mold_safe_room_floor(
                        float(room), rh, float(t), frsi, MOLD_SURFACE_RH_LIMIT
                    )
                    for t in outdoor
                ],
                dtype=float,
            )
            cap = (
                float(target_cap)
                if target_cap is not None
                else ctx._config.target_temperature
            )
            return np.asarray(np.minimum(floors, cap))
        def _track_curve_comfort(self, now: datetime) -> None:
            """#2's evidence: the day's worst (zone − comfort floor) margin.
    
            Measured zone temperatures against the floor the optimizer was
            enforcing at that hour. A touch of the floor while the bias is
            applied resets it on the spot — safety reacts immediately, only
            the downward creep waits for the day to close.
            """
            ctx = getattr(self, "_ctx", self)
            if not (ctx._config.curve_learning_enabled and heat_curve.commanded(ctx._config)):
                return
            # An away setback sits deliberately below the normal floor this
            # tracker reads (the lowered floor lives only inside the solve's
            # snapshot/unwind envelope), so every vacation, and its recovery,
            # would read as a comfort miss and wipe the learned bias: the comfort kind's own reasons. Same for
            # a tripped window detector, a stale indoor sensor or none bar a whole room list (#2508): no evidence.
            if (self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.COMFORT)
                    or learner_room_unread(ctx._config, rooms.whole_since(self, ctx._thermal_params.two_zone_enabled))) is not None:
                return
            hour = now.hour + now.minute / 60.0
            try:
                # The BASE floor, deliberately: #16's confidence margin lifts
                # the floor inside the solve as a cushion against model error,
                # but eating into that cushion is not a comfort miss — only
                # dipping under the floor the user actually configured is.
                floor_c = float(ctx._opt_config.get_temp_bounds(hour, when=now)[0])
            except Exception:  # noqa: BLE001 - evidence, never operations
                _LOGGER.debug("Curve comfort not tracked this cycle", exc_info=True)
                return
            margin = worst_zone_margin_k((
                ctx._current_state.room_temperature,
                ctx._current_state.upper_floor_temperature,
                ctx._current_state.lower_floor_temperature,
            ), floor_c)
            if margin is None:
                return
    
            day = now.date().isoformat()
            if self._curve_day and day != self._curve_day:
                # Yesterday closed: fold its verdict, then start today's book.
                self._curve_learner.record_day(now, self._curve_day_worst)
                self._curve_day_worst = None
            self._curve_day = day
            self._curve_day_worst = (
                margin
                if self._curve_day_worst is None
                else min(self._curve_day_worst, margin)
            )
            if margin <= 0.0 and self._curve_learner.bias < 0.0:
                self._curve_learner.record_miss(margin)
        def _immersion_dhw_margin(self, now: datetime) -> float:
            """#11's gated feedback: extra readiness when rescues recur.
    
            Three or more immersion events inside fourteen days say the tank
            keeps arriving late enough that the element has to save it; the
            margin asks the plan to arrive a little earlier instead of paying
            resistive prices for the difference.
            """
            if not getattr(self, "_ctx", self)._config.immersion_feedback_enabled:
                return 0.0
            cutoff = now - timedelta(days=14)
            recent = 0
            for raw in self._immersion_events:
                try:
                    when = datetime.fromisoformat(raw)
                except (TypeError, ValueError):
                    continue
                if when.tzinfo is None and now.tzinfo is not None:
                    when = when.replace(tzinfo=now.tzinfo)
                if when >= cutoff:
                    recent += 1
            return 2.0 if recent >= 3 else 0.0
    
        # -- T4b learners (#17 #36 #53), each fully behind its flag ------------
    
        def _fold_capacity_envelope(self, observed_cop: float, heat_kw: float | None = None) -> None:
            """#17: remember the most heat the unit has delivered per bucket.
    
            Fed only from ``_learn_measured_cop``'s vetted tail, so frost,
            immersion, freezes and low duty are already filtered. The envelope
            is an upper bound with slow forgetting — a one-off spike decays
            instead of pinning the bucket forever.
    
            Only near-nameplate commands count as evidence: a partial-load
            interval says nothing about what the machine COULD deliver, and
            folding it would make the envelope self-censoring — the caps limit
            the plan, the plan limits the samples, and every bucket would
            ratchet down to the floor within weeks. A measured ``heat_kw``
            (#1955 fold e) is sampled at every load all the same, as a floor:
            delivered heat is a lower bound on capacity, so it may raise a
            bucket, and never decays or counts towards capping one.
            """
            ctx = getattr(self, "_ctx", self)
            if not ctx._config.capacity_curve_enabled:
                return
            if self._measured_power is None:
                return
            p_max = float(ctx._thermal_params.max_electrical_power)
            nameplate = self._commanded_power() >= 0.95 * p_max
            if p_max <= 0.1 or not (nameplate or heat_kw is not None):
                return
            thermal_kw = float(observed_cop) * float(self._measured_power) if heat_kw is None else heat_kw
            if not np.isfinite(thermal_kw) or thermal_kw <= 0.0:
                return
            bucket = int(
                np.floor(float(ctx._current_state.outdoor_temperature) / 3.0)
            )
            entry = self._capacity_envelope.setdefault(bucket, [thermal_kw, 0])
            entry[0] = max(thermal_kw, float(entry[0]) * (CAPACITY_FORGET if nameplate else 1.0))
            entry[1] = int(entry[1]) + int(nameplate)
        def _capacity_caps(
            self, outdoor_temps: np.ndarray, humidity: Any = None, model: Any = None, run_floor_kw: float | None = None
        ) -> np.ndarray | None:
            """#17's per-step electrical ceiling from the learned envelope.
    
            Each step's COP is priced at its forecast ``humidity`` (R8-P3).
            Composes through T2's ``power_caps_extra`` channel — never a new
            one. Floored at ``CAPACITY_FLOOR_FRACTION`` of nameplate and at a clamped
            pump's ``run_floor_kw``, since a cap under it is off. A starved house at −15 °C
            is this program's worst failure mode, so the cap may trim optimism but can never take the pump away. Buckets still
            under ``CAPACITY_MIN_SAMPLES`` cap nothing. Returns None when no
            bucket caps anything.
            """
            ctx = getattr(self, "_ctx", self)
            if not ctx._config.capacity_curve_enabled:
                return None
            p_max = float(ctx._thermal_params.max_electrical_power)
            if p_max <= 0.1:
                return None
            floor = max(CAPACITY_FLOOR_FRACTION * p_max, run_floor_kw or 0.0)  # np.clip reads a floor over p_max as p_max
            caps = np.full(len(outdoor_temps), p_max, dtype=float)
            model = model or self._thermal_model
            for i, outdoor in enumerate(outdoor_temps):
                entry = self._capacity_envelope.get(int(np.floor(outdoor / 3.0)))
                if entry is None or int(entry[1]) < CAPACITY_MIN_SAMPLES:
                    continue
                hum = float(humidity[i]) if humidity is not None and i < len(humidity) else None
                cop_i = max(model.compute_cop(float(outdoor), humidity=hum), 1e-6)
                cap_i = float(np.clip(power_for_heat_per_cop_kw(model.params, float(entry[0]) / cop_i), floor, p_max))
                if cap_i < p_max - 1e-9:
                    caps[i] = cap_i
            return caps if bool(np.any(caps < p_max)) else None
        def _fold_solar_aperture(
            self, previous_state: ThermalState, residual: float, dt_h: float
        ) -> None:
            """#36: regress the sunny-step residual against modelled Q_solar.
    
            The slope of implied surplus power on modelled solar gain is
            exactly (true aperture / modelled − 1); with the learned scale
            already applied in the simulation, the residuals re-centre and
            the regression converges to a fixed point.
            """
            ctx = getattr(self, "_ctx", self)
            if not ctx._config.solar_aperture_learning_enabled:
                return
            irradiance = float(previous_state.solar_radiation or 0.0)
            if irradiance < SOLAR_APERTURE_MIN_IRRADIANCE:
                return
            capacity = _zone_capacity(ctx._thermal_params)
            if capacity <= 1e-6 or dt_h <= 1e-6:
                return
            x = self._thermal_model.compute_solar_gain(irradiance)
            y = residual * capacity / dt_h  # implied surplus power, kW
            if x <= 1e-6 or not np.isfinite(y):
                return
            a = SOLAR_APERTURE_ALPHA
            m = self._solar_aperture
            m["n"] += 1.0
            dx = x - m["mx"]
            m["mx"] += a * dx
            dy = y - m["my"]
            m["my"] += a * dy
            # EWMA covariance/variance about the running means.
            m["cov"] += a * (dx * (y - m["my"]) - m["cov"])
            m["var"] += a * (dx * (x - m["mx"]) - m["var"])
            if m["n"] >= SOLAR_APERTURE_MIN_SAMPLES and m["var"] > 1e-6:
                m["scale"] = float(
                    np.clip(
                        m["scale"] + m["cov"] / m["var"],
                        SOLAR_APERTURE_MIN,
                        SOLAR_APERTURE_MAX,
                    )
                )
                # The step has been taken into the standing scale; the moments
                # restart so the next correction is measured against it.
                m["cov"] = 0.0
        def _fold_internal_gains(
            self,
            previous_time: datetime | None,
            previous_state: ThermalState,
            residual: float,
            dt_h: float,
        ) -> None:
            """#53: pull the interval's hour toward the residual it produced.
    
            Only dark intervals feed it — under real sun the same surplus is
            the aperture learner's business (#36). Each hour starts at the
            configured constant and is tethered by the clip below and the
            convergence gate, not by a pull back toward it (D2-s3-11).
    
            #2223: folded only once the heat-loss level has converged -- the
            residual's ΔT-part is hour-correlated, so the shape would learn it.
            """
            ctx = getattr(self, "_ctx", self)
            if not ctx._config.internal_gains_learning_enabled or not internal_gains_gate_open(
                getattr(self, "_house_heat_loss_samples", 0)
            ):
                return
            # D7-s2-01: the occupied house's gains; an away residual is the empty house's.
            if self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.OCCUPANCY,
                                     evidence=room_source.occupancy_evidence(room_source.states_for(self))) is not None:
                return
            if is_sunlit_interval(previous_state.solar_radiation):
                return
            self._internal_gains_profile = fold_internal_gains(
                self._internal_gains_profile, ctx._thermal_params, previous_time, residual, dt_h
            )
        def _observe_cop_health(
            self, observed_cop: float, dhw_curve: bool = False, sensor: bool = False
        ) -> None:
            """#12: the weeks-scale compressor-health watch.
    
            Baseline per (3 °C outdoor bucket, reference curve), fed only from
            the frost-band- and immersion-guarded samples `_learn_measured_cop`
            already vetted. The shortfall is judged BEFORE the observation joins
            the baseline, or a slow decline would drag its own reference down and
            never trip.
    
            ``dhw_curve`` says which curve produced ``observed_cop``, and a
            sample is only ever compared against a baseline built from the same
            curve. Without it the watch compares a hot-water COP against a
            space-heating reference and reads the 8-20 % the model itself puts
            between them as a failing compressor — a fabricated fault report
            about expensive hardware, raised within hours on an ordinary plan.
            It defaults to False, which is what every install without a mode
            entity produces and is the pre-v5.3.0 behaviour exactly.
            """
            judged = _watch_lift(self, dhw_curve)
            if judged is None:
                return
            lift, curve = judged
            observed_cop = observed_cop / lift
            outdoor = float(getattr(self, "_ctx", self)._current_state.outdoor_temperature)
            # A COP sensor's samples keep baselines of their own (#4002): never a heat meter's.
            bucket = (int(np.floor(outdoor / 3.0)), cop_law.sensor_curve(curve, sensor))
            entry = self._cop_baseline.get(bucket)
            if entry is None:
                self._cop_baseline[bucket] = [float(observed_cop), 1]
                return
            baseline, count = float(entry[0]), int(entry[1])
            if count >= COP_BASELINE_MIN_SAMPLES and baseline > 0.5:
                shortfall = (baseline - float(observed_cop)) / baseline
                changed = self._cop_health_cusum.update(dt_util.now(), shortfall)
                if changed:
                    if self._cop_health_cusum.tripped:
                        self._raise_cop_issue(baseline * lift)
                    else:
                        ir.async_delete_issue(self.hass, DOMAIN, "cop_degradation")
            # While the watch is tripped the baseline stops absorbing samples:
            # otherwise the EWMA re-anchors to the degraded level within weeks
            # and a permanent fault "recovers" on its own, clearing the issue
            # the user was told clears only when efficiency does.
            if self._cop_health_cusum.tripped:
                return
            if count < COP_BASELINE_MIN_SAMPLES:
                # A plain mean while young: seeding the EWMA with a single
                # first sample lets one outlier interval distort the baseline
                # for its first fifty folds — and the watch starts judging
                # after twenty.
                entry[0] = (baseline * count + float(observed_cop)) / (count + 1)
            else:
                entry[0] = (
                    (1.0 - COP_BASELINE_ALPHA) * baseline
                    + COP_BASELINE_ALPHA * float(observed_cop)
                )
            entry[1] = count + 1
    
        def _raise_cop_issue(self, baseline: float) -> None:
            """One repair issue with the money the shortfall costs per month."""
            now = dt_util.now()
            monthly_kwh = 0.0
            try:
                summary = self._ledger.month_summary(month_key(now))
                monthly_kwh = float((summary.get("spot") or {}).get("kwh", 0.0))
                # The ledger holds month-to-date; a trip on the 2nd would
                # otherwise price a month off two days of receipts. Scale to
                # a full month — a rough estimate, honestly labelled "~".
                monthly_kwh = monthly_kwh / max(1, now.day) * 30.0
            except Exception:  # noqa: BLE001 - the estimate is best-effort
                _LOGGER.debug("Monthly COP-issue estimate unavailable; 0 kWh used", exc_info=True)
                monthly_kwh = 0.0
            mean_price = (
                float(np.mean([p.get("total", 0.0) for p in self._prices]))
                if self._prices
                else 1.0
            )
            current = self._measured_cop.cop or baseline
            shortfall = max(0.0, (baseline - float(current)) / baseline)
            # The price feed's currency: its prices are (audit D4-04, #168).
            cost_month = monthly_kwh * mean_price * shortfall
            _LOGGER.warning(
                "Compressor efficiency has drifted %.0f%% below its own "
                "baseline (~%.0f %s/month at current usage)",
                shortfall * 100.0,
                cost_month,
                self.currency,
            )
            _create_issue(
                self.hass,
                DOMAIN,
                "cop_degradation",
                is_fixable=False,
                # Persistent: the tripped watch survives a restart in the
                # store, so the notice must too.
                is_persistent=True,
                severity=ir.IssueSeverity.WARNING,
                translation_key="cop_degradation",
                translation_placeholders={
                    "shortfall_percent": f"{shortfall * 100.0:.0f}",
                    "cost_month": f"{cost_month:.0f}",
                    "currency": self.currency,
                },
            )
    
        # -- #42: the weekly snapshots and the drift alarm ---------------------
    
        def _learner_snapshot_payloads(self) -> dict[str, dict[str, Any]]:
            """Every learner's persisted shape, by the stores' own producers."""
            return {
                "thermal_learning": self._thermal_learning_payload(),
                "dhw_profile": self._dhw_learner.payload(),
                "dhw_draws": self._dhw_learner.draw_stats.as_dict(),
                "price_model": self._price_model.as_dict(),
                "accuracy": self._accuracy.as_dict(),
                "comfort": self._comfort_learner.as_dict(),
                "defrost": self._defrost.as_dict(),
                # peak_tracker deliberately absent: realised monthly peaks are
                # billed facts, not learned state — see _apply_learner_payloads.
            }
    
        def _apply_learner_payloads(self, learners: dict[str, Any]) -> None:
            """Restore learners from a snapshot, via the loaders' own parsing."""
            if not isinstance(learners, dict):  # persisted state: absent, not a raise
                return
            thermal = learners.get("thermal_learning")
            if isinstance(thermal, dict):
                if (tracker := getattr(self, "_accuracy", None)) is not None: tracker.restart_evidence(dt_util.now())  # #1936
                self._load_scalar_learners(thermal)  # the loader's parser: sample counts roll back too
                # T4b learners roll back through the same parser the store
                # loader uses, cleared first so a restore is a restore, not a
                # merge with the drifted state it replaces — ALL of them: a
                # pre-T4b snapshot without these keys must restore to inert,
                # not keep whatever drifted in since.
                self._capacity_envelope = {}
                self._internal_gains_profile = None
                reset_joint_gains_moments(self)
                self._solar_aperture = {
                    "n": 0.0, "mx": 0.0, "my": 0.0, "cov": 0.0, "var": 0.0,
                    "scale": 1.0,
                }
                self._curve_learner = CurveLearner()
                # T7: the frequency map rolls back with its fellow learners; a
                # pre-T7 snapshot restores it to inert. The fallback latch does
                # NOT ride this path — see _async_load_thermal_learning.
                self._freq_map = FrequencyMap()
                # #1067: the flow-curve bias too, for the reason above: a snapshot
                # without ``flow_bias`` restores it inert, not drifted.
                self._flow_bias = FlowCurveBias()
                self._load_t4b_learners(thermal)
                # A pre-edit snapshot is re-anchored as the loader does, without the
                # save: the next regular save records the fresh anchors.
                self._reanchor_house_heat_loss_scale(thermal)
            profile = learners.get("dhw_profile")
            if isinstance(profile, dict):
                self._dhw_learner.apply_payload(profile)
            draws = learners.get("dhw_draws")
            if isinstance(draws, dict):
                self._dhw_learner.apply_draws(draws)
            prices = learners.get("price_model")
            if isinstance(prices, dict):
                self._price_learner.adopt_model(prices)
            # The accuracy tracker is deliberately NOT restored: it is the
            # evidence the drift alarm judges, not a learner. Restoring it
            # made the rollback erase its own justification — the next
            # counted day saw in-band bias, released the alarm, deleted the
            # notice, and under genuine drift the cycle repeated until a
            # drifted snapshot laundered itself into the restore pool.
            comfort = learners.get("comfort")
            if isinstance(comfort, dict):
                self._comfort_learner = ComfortLearner.from_dict(
                    comfort, self._comfort_learner.configured_weight
                )
                self._apply_comfort_weight()
            defrost = learners.get("defrost")
            if isinstance(defrost, dict):
                self._defrost = DefrostDerate.from_dict(defrost)
                # Publish, exactly as the load path does: the thermal model
                # consumes the derate through this reference, and without it
                # the restored object trains while an orphan keeps serving.
                _publish_params(self, defrost_derate=self._defrost)
            # The peak tracker is deliberately NOT restored: the month's
            # realised peaks are billed facts — the DSO already metered them —
            # not learned state. Restoring a week-old peak list lowered
            # threshold_kw below what this month will actually be billed at,
            # mis-arming the live peak guard against a ceiling that no longer
            # exists. Old snapshots still carrying the key are simply ignored.
    
        def _inputs_unhealthy(self) -> str | None:
            """Why the snapshot inputs are unhealthy this tick, or ``None``; a room list standing in for the indoor sensor is that sensor."""
            room = learner_room_unread((ctx := _ctx_of(self))._config, rooms.whole_since(self, ctx._thermal_params.two_zone_enabled))
            return self._learning_frozen(
                CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_POWER_ENTITY,
                evidence=learning_freeze.EXCLUDED_ROOM_EVIDENCE,
            ) or (room if room == ROOMS_PARTIAL_FREEZE else None)
    
        async def _async_watch_learning_drift(self) -> None:
            """The #42 heartbeat: weekly snapshot, daily bias check, rollback."""
            # Never act before the persisted ring has loaded: the first
            # heartbeat would otherwise snapshot half-loaded learners into an
            # empty ring and overwrite eight weeks of insurance with it.
            if not self._snapshots_loaded:
                return
            now = dt_util.now()
    
            # #26's escape hatch: the vent detector is fed only by heat-loss
            # residuals, which stop entirely in mild weather. A latch nothing
            # can feed must time out, or the "ventilation" freeze (and the
            # gated relax) would outlive the window by weeks.
            if self._vent_cusum.release_if_starved(now, VENT_CUSUM_STARVE_HOURS):
                _LOGGER.info(
                    "Open-window detector released: no residuals for %.0f h",
                    VENT_CUSUM_STARVE_HOURS,
                )
                await self._async_save_thermal_learning()
    
            # Health is accumulated worst-of-day across heartbeats, not
            # sampled at whichever tick happens to count the day: a morning
            # of garbage inputs must not green-light an evening rollback.
            reason_now = self._inputs_unhealthy()
            healthy = self._snapshot_ring.observe_health(reason_now)
    
            if self._snapshot_ring.due(now):
                self._snapshot_ring.take(
                    now,
                    self._learner_snapshot_payloads(),
                    self._accuracy.summary(),
                    healthy,
                )
                await self._async_save_snapshots()
    
            day_before = self._snapshot_ring._last_day
            changed = self._snapshot_ring.observe_bias(
                now, self._accuracy.temperature_bias(), healthy
            )
            day_counted = self._snapshot_ring._last_day != day_before
            if day_counted:
                # The counted day consumed the accumulator; the next day's
                # verdict starts from this tick's health.
                self._snapshot_ring.start_day(reason_now)
            if not changed:
                if day_counted:
                    # Persist the streak daily — a restart on drift day 3
                    # must not rewind the count to the last weekly save.
                    await self._async_save_snapshots()
                return
            if not self._snapshot_ring.alarmed:
                ir.async_delete_issue(self.hass, DOMAIN, "accuracy_drift")
                self._rollback_done_for_alarm = False
            else:
                rolled_back = False
                if (
                    self._snapshot_ring.auto_rollback_justified
                    and not self._rollback_done_for_alarm
                ):
                    snap = self._snapshot_ring.best_restore()
                    if snap is not None:
                        self._apply_learner_payloads(snap.get("learners") or {})
                        self._rollback_done_for_alarm = True
                        rolled_back = True
                        _LOGGER.warning(
                            "Prediction bias out of band for %d days on healthy "
                            "inputs; learned state rolled back to the snapshot "
                            "from %s",
                            BIAS_TRIP_DAYS,
                            snap.get("taken_at"),
                        )
                        await _async_save_restored(self)
                _create_issue(
                    self.hass,
                    DOMAIN,
                    "accuracy_drift",
                    is_fixable=False,
                    # Persistent: the alarm state survives a restart in the
                    # store, so its notice must too — a repair issue that
                    # silently vanishes on reboot while the fault stays is worse
                    # than none.
                    is_persistent=True,
                    severity=ir.IssueSeverity.WARNING,
                    translation_key=(
                        "accuracy_drift_rolled_back" if rolled_back else "accuracy_drift"
                    ),
                )
            await self._async_save_snapshots()
    
        async def async_restore_learned_snapshot(self) -> bool:
            """The one-click rollback service. True when a snapshot applied."""
            # ls-r1: every store the restore rewrites is read first, or a startup
            # read still in flight lands on top of the restored learner; and the
            # ring it restores from, or a restore right after setup finds it
            # empty (R10-LEARNED-STORE-LOAD).
            for store in (*_restored_stores(self), self._snapshot_store):
                await store.async_wait_for_read()
            snap = self._snapshot_ring.undo_target()
            if snap is None:
                _LOGGER.warning(
                    "No snapshot qualifies for restore (healthy inputs and "
                    "in-band accuracy at capture time are required)"
                )
                return False
            if "before_reset" in snap:  # a factory reset's undo point: stores and settings back
                return await _async_undo_factory_reset(self, snap)
            self._apply_learner_payloads(snap.get("learners") or {})
            _LOGGER.info(
                "Learned state restored from the snapshot taken %s",
                snap.get("taken_at"),
            )
            await _async_save_restored(self)
            await self.async_request_refresh()  # re-plan and re-take the advice, as adopt does
            return True
    
        async def _async_load_snapshots(self) -> None:
            try:
                stored = await load_mapping(self._snapshot_store, "learner snapshots")
            finally:
                # Set even on failure: a lost store means an empty ring, and
                # the insurance must keep running rather than disarm forever.
                self._snapshots_loaded = True
            if stored is not None:
                self._snapshot_ring = SnapshotRing.from_dict(stored)
    
        async def _async_save_snapshots(self) -> None:
            await save_held(self._snapshot_store, "learner snapshots", lambda: self._snapshot_store.async_save(self._snapshot_ring.as_dict()))
    
        def _baseline_house_load(self, n_steps: int) -> np.ndarray:
            """Whole-house load excluding the heat pump, per step, in kW."""
            heat_pump = self._measured_power
            house = self._measured_house_power
            if house is None:
                return np.zeros(n_steps, dtype=float)
            baseline = max(0.0, house - (heat_pump or 0.0))
            return np.full(n_steps, baseline, dtype=float)
    
        # ==================================================================
        # PV self-consumption (item 9)
        # ==================================================================
    
        def _pv_config(self) -> pv_model.PVConfig:
            c = getattr(self, "_ctx", self)._config
            return pv_model.PVConfig(
                enabled=c.pv_enabled, peak_kw=c.pv_peak_kw, system_efficiency=c.pv_system_efficiency,
                export_price=self._pv_export_price(), production_entity=c.pv_production_entity,
                forecast_entities=c.pv_forecast_entities,
            )
        def _pv_export_price(self) -> float:
            """Export compensation, preferring a live entity over the static value."""
            ctx = getattr(self, "_ctx", self)
            entity_id = ctx._config.pv_export_price_entity
            live = _entity_price(self.hass, entity_id) if entity_id else None
            if live is not None:
                return live
            return self.effective_config.pv_export_price
        def _pv_measured_production(self, config: pv_model.PVConfig) -> float | None:
            """Live production in kW from the configured entity, if readable."""
            if not config.production_entity:
                return None
            # Under the age gate (D1-s2-02): a silent or future-stamped meter is
            # no measurement of step 0, whatever value it last held.
            return entry_reader(self.hass, getattr(self, "_ctx", self)._config, now=dt_util.utcnow).read_state_power_kw(
                CONF_PV_PRODUCTION_ENTITY, entity_id=config.production_entity, sign="clamp")
    
        def _pv_forecast(self, solar_rad: np.ndarray, n_steps: int, *,
                         midnight: datetime | None = None, step_offset: int = 0) -> tuple[np.ndarray, Pv]:
            """Forecast PV surplus over the horizon."""
            config = self._pv_config()
            if not config.enabled or (config.peak_kw <= 0 and not config.forecast_entities):
                self._pv_summary = {}
                return np.zeros(n_steps, dtype=float), {}
            ctx = getattr(self, "_ctx", self)
            if config.forecast_entities:
                from . import pv_forecast
                user_kw, covered, reason = pv_forecast.read_forecast(
                    getattr(self, "entry", None), lambda: entry_reader(self.hass, ctx._config, now=dt_util.utcnow),
                    config.forecast_entities, midnight, n_steps, step_offset)
            else:
                user_kw, covered, reason = None, None, None
            surplus, self._pv_summary = pv_model.merge_forecast(
                pv_model.forecast_production_kw(solar_rad[:n_steps], config), config,
                self._baseline_house_load(n_steps), ctx._opt_config.dt_hours,
                measured_kw=self._pv_measured_production(config), user_kw=user_kw, covered=covered, reason=reason)
            return surplus, self._pv_summary
    
        # ==================================================================
        # Away / holiday mode (item 13)
        # ==================================================================
    
        def _entity_state(self, entity_id: str | None) -> tuple[str | None, dict[str, Any]]:
            if not entity_id:
                return None, {}
            state = self.hass.states.get(entity_id)
            if state is None:
                return None, {}
            attributes = getattr(state, "attributes", None) or {}
            try:
                attributes = dict(attributes)
            except (TypeError, ValueError):  # pragma: no cover - defensive
                attributes = {}
            return getattr(state, "state", None), attributes
    
        def _expire_away_override(self, now: datetime) -> tuple[bool, datetime | None]:
            """The override as of ``now``, written back when it lapsed; no await splits it."""
            parsed = away_mode.parse_return_time(self._away_state.override_return_iso)
            active, ret = away_mode.expire_override(self._away_state.override_active, parsed, now)
            if active != self._away_state.override_active or ret != parsed:
                self._away_state = replace(self._away_state, override_active=active,
                                           override_return_iso=ret.isoformat() if ret else None)
                self._spawn(away_mode.persist_override(self, self._away_state))
            return active, ret
    
        async def _resolve_away(self) -> None:
            """Work out whether the house is empty, and when it must be warm again."""
            await boost.session_restored(self)  # read after the stored override lands, as writers do (L3)
            ctx = getattr(self, "_ctx", self)
            config = away_mode.config_from_mapping(ctx._config)
            now = dt_util.now()
            active, ret = self._expire_away_override(now)
            presence_raw, presence_attrs = self._entity_state(config.presence_entity)
            written = self._away_state
            resolved = await away_mode.resolve(
                config,
                now=now,
                presence_raw=presence_raw,
                presence_attributes=presence_attrs,
                return_raw=None,
                comfort_temp=ctx._opt_config.get_comfort_temp(now.hour + now.minute / 60.0),
                estimate_recovery=_recovery_off_loop(
                    self.hass, self._thermal_model, ctx._current_state
                ),
                override_active=active,
                override_return_time=ret,
            )
            # The await lets async_set_away write the live state; never revert its write.
            if self._away_state is written:
                self._away_state = replace(resolved, migrated_helpers=written.migrated_helpers)
    
        def _adopt_away_override(self, payload: dict[str, Any]) -> away_mode.AwayState:
            """Publish a restored override onto the live away state, whole."""
            self._away_state = away_mode.apply_override_payload(self._away_state, payload)
            return self._away_state
    
        async def async_set_away(
            self,
            active: bool | None = None,
            return_time: Any = away_mode.OMIT,
            *, refresh: bool = True,
        ) -> None:
            """Persist the Plan-page override. The only writer of that store."""
            await boost.session_restored(self)
            # Resolved on locals, published whole: a spawned persist keeps its snapshot.
            on = active if active is not None else self._away_state.override_active
            iso = None if active is False else self._away_state.override_return_iso
            if active is not False and return_time is not away_mode.OMIT:
                parsed = away_mode.parse_return_time(return_time)
                iso = parsed.isoformat() if parsed else None
            on, ret = away_mode.expire_override(on, away_mode.parse_return_time(iso), dt_util.now())
            self._away_state = replace(self._away_state, override_active=on,
                                       override_return_iso=ret.isoformat() if ret else None)
            await away_mode.persist_override(self, self._away_state)
            if refresh:
                await self.async_request_refresh()
    
        async def async_set_hybrid_source(self, enabled: bool | None = None, manual: bool | None = None,
                                          *, refresh: bool = True) -> None:
            """Persist the hybrid source's two switches (#4001): the only writer of that store."""
            await boost.set_hybrid_source(self, getattr(self, "_ctx", self)._config, enabled=enabled, manual=manual,
                                          refresh=self.async_request_refresh if refresh else None)
    
        # Closed-loop accuracy and the defrost derate (items 11, 14)
        def _current_humidity(self) -> float | None:
            """Outdoor relative humidity, from the forecast entry covering now.
    
            Entry 0 used to be read positionally — the last of the positional
            reads the v3.8.0 audit aligned, deferred then because the defrost
            bucket tolerates a stale-by-hours humidity. It reuses the same
            timestamp comparison as the horizon alignment: the entry nearest the
            current time wins, and a forecast with no timestamps at all falls
            back to the old first-entry behaviour rather than reading nothing.
            """
            if not self._weather_forecast:
                return None
            now = dt_util.now()
            best: tuple[float, Any] | None = None
            for entry in self._weather_forecast:
                raw = entry.get("humidity")
                if raw is None:
                    continue
                ts = _comparable_ts(entry.get("datetime"), now)
                distance = (
                    abs((ts - now).total_seconds())
                    if ts is not None
                    else float("inf")
                )
                if best is None or distance < best[0]:
                    best = (distance, raw)
            value = finite_float(best[1]) if best is not None else None
            return value if value is not None and 0.0 <= value <= 100.0 else None
    
        def _settle_defrost(self, sample: AccuracySample, window: Any, unplanned: bool = False) -> None:
            """Teach the derate from the interval that has just been settled.
    
            With a legible flag the derate learns from **measured duty**, in every
            temperature bucket rather than only in the frosting band: defrosts
            happen below 0 °C too, and a bucket that measures a duty of zero is
            learning something real — that it does not need a derate.
    
            Without one it falls back to the pre-v5.3.0 inference from
            ``delivered_ratio``, restricted to the frosting band as before, so
            that an install with no defrost sensor behaves exactly as it did.
    
            The two never both fold the same interval. That is not tidiness: they
            estimate the same quantity from different evidence, and averaging a
            measurement with an inference of it produces a number that is neither
            — the more so here, where the inference is known to be biased
            optimistic and structurally blind to the very event it is standing in
            for (see ``defrost.py``).
            """
            outdoor = sample.outdoor_temp
            if outdoor is None:
                return
            if window.observed:
                # A window far from the expected interval length is a restart, a
                # long stall or a reload, not a measurement: the denominator would
                # be meaningless and a duty computed from it would be too.
                interval_s = (
                    getattr(self, "_ctx", self)._config.optimization_interval
                    * 60.0
                )
                if 0.25 * interval_s <= window.seconds <= 3.0 * interval_s:
                    self._defrost.observe_duty(
                        outdoor, sample.humidity, window.duty, window.events
                    )
                return
            ratio = delivered_ratio(sample)
            # D7-s2-02: the inference folds the same meter the COP learner
            # refuses (``_cop_fold_blocked``, #1067); the duty path above
            # reads the flag, not the meter, and stays open.
            # Carries 0-1 (item 0116e1a6): a pump that sets its own power draws
            # what it decides, so drawn over asked is no delivery ratio there.
            ignored = self._measured_cop.scale_response == draw_range.ASK_IGNORED
            if ratio is not None and in_frost_band(outdoor) and not _cop_fold_blocked(self) and self._learning_frozen(  # a tank charge is no ratio (#3760)
                    sample=learning_freeze.Sample.DELIVERED_RATIO, evidence=learning_freeze.Evidence(unplanned_charge=unplanned, ask_ignored=ignored)) is None:
                self._defrost.observe(outdoor, sample.humidity, ratio)
    
        def _record_accuracy(self) -> None:
            """Close the loop on the prediction made at the previous interval."""
            ctx = getattr(self, "_ctx", self)
            pending = self._pending_prediction
            now = dt_util.now()
    
            # The defrost measurement window is closed on EVERY cycle, before
            # anything can return early. It is a measurement of wall-clock time,
            # not a learner: leaving it open through a freeze, or through a cycle
            # with no prediction to settle, would let it accumulate across hours
            # and then report that span's duty as if it were one interval's.
            # Whether the derate is allowed to *learn* from it is decided below.
            defrost_window = self._defrost_window.close(now)
    
            # T7 #61: one frequency sample for the kW-per-Hz map (plus the
            # control watchdog, when that stage is armed).
            self._observe_frequency()
            power_frozen = self._learning_frozen(CONF_POWER_ENTITY, evidence=learning_freeze.EXCLUDED_ROOM_EVIDENCE)  # read once: the defrost settlement below gates on it too
            # The meter read now closes the interval ``pending`` governed, so the
            # draw pairs with that interval's ask and set-point, not the next one's
            # (#2262), within the window the accuracy pairing below trusts; a
            # prediction recording no split is none, and a dwell that saw hot water moves only the approach's run clock.
            if pending is not None and pending.get("split") is not None and pairs_interval(_utc_age_seconds(now, pending["when"]) / 3600.0):
                # An unplanned charge is no running space sample (#3760): the pending split's own evidence.
                _fold_flow_lift(self, now, pending["split"])  # #1067: the closing interval's supply residual, on its split
                space_frozen = self._learning_frozen(CONF_POWER_ENTITY, sample=learning_freeze.Sample.SPACE_HEAT,
                                                     evidence=_space_evidence(self, pending["split"], room_heat=learning_freeze.ROOM_HEAT_EXCLUDED))
                draw_range.fold(self._accuracy.draw, self._measured_power, pending["split"], ctx._thermal_params, frozen=space_frozen is not None, distorted=_cop_fold_blocked(self), defrost=defrost_window.any_defrost, command=pending.get("flow_command"), ceiling_frozen=_ceiling_frozen(self), span=draw_range.Span(pending["when"].timestamp(), now.timestamp(), heat_energy.ran_hot_water(heat_energy.meter_of(self).attribution(pending["split"])), pending.get("mode") == "system_identification", not flow_setpoint_driven(ctx._config)))
    
            # T5 #16: settle every matured lead-time promise against the same
            # measured temperature the one-step sample below uses. The window
            # is the sampling cadence itself — score only on the default
            # half-hour and every bucket whose lead is not a multiple of a
            # coarser configured interval starves forever. A stale, frozen or unconfigured indoor sensor bar a
            # whole room list (#2508) scores no room: none is its measurement; an EWMA poisoned persists weeks.
            interval_h = ctx._config.optimization_interval / 60.0
            actual_now = None if learner_room_unread(ctx._config, rooms.whole_since(self, ctx._thermal_params.two_zone_enabled)) else ctx._current_state.room_temperature
            indoor_frozen = self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, evidence=learning_freeze.ACCOUNTED_ROOM_EVIDENCE)
            if actual_now is not None and indoor_frozen is None:
                self._accuracy.score_lead_predictions(now, float(actual_now), window_hours=interval_h)
    
            # v5.2.0: and the same settlement for the hot-water tank, against
            # the measured probe. `_dhw_probe_temperature` carries the whole
            # gate — configured, read, usable this interval — so a house with
            # no tank probe scores nothing and its band never appears.
            dhw_now = self._dhw_probe_temperature()
            if dhw_now is not None:
                self._dhw_accuracy.score_lead_predictions(now, dhw_now, window_hours=interval_h)
    
            if pending is not None:
                elapsed = _utc_age_seconds(now, pending["when"]) / 3600.0
                # Only pair up predictions with the interval they were actually
                # about; a restart or a long gap makes the pairing meaningless.
                if pairs_interval(elapsed):
                    price = pending.get("price")  # None: no price covered it (#2229)
                    sample = AccuracySample(
                        when=now,
                        predicted_power_kw=pending.get("power"),
                        actual_power_kw=self._measured_power,
                        predicted_temp=pending.get("predicted_temp"),
                        actual_temp=actual_now,
                        # #1935: the tag a post-drift recommendation excludes
                        # override rows by, rather than guessing at windows.
                        boost_space=boost.interval_boosted(pending, self),
                        predicted_cost=(
                            (pending.get("power") or 0.0) * elapsed * price
                            if price is not None
                            else None
                        ),
                        actual_cost=(
                            self._measured_power * elapsed * price
                            if self._measured_power is not None and price is not None
                            else None
                        ),
                        outdoor_temp=pending.get("outdoor"),
                        humidity=pending.get("humidity"),
                        solar_radiation=pending.get("solar"),  # #2223, refit's gate
                    )
                    # T4a: observed-minus-modelled COP rides on the sample, so
                    # the snapshots' accuracy tags and #12's history both see
                    # efficiency, not just temperature error.
                    # Only a COP folded on this interval (MeasuredCop.residual).
                    try:
                        sample.cop_residual = self._measured_cop.residual(
                            pending["when"], sample.outdoor_temp, self._thermal_model
                        )
                    except Exception:  # noqa: BLE001 - tag is best-effort
                        _LOGGER.debug("COP residual tag skipped", exc_info=True)
                        sample.cop_residual = None
                    # D7-03/D7-05: skip the accuracy sample when ``indoor_frozen``
                    # above is set — open window, external heat, pump fault, or
                    # an unusable indoor sensor. Energy below is still
                    # accumulated: it really was drawn.
                    unplanned = heat_energy.meter_of(self).pending_unplanned_charge(pending.get("split"))  # #3760: one verdict per interval
                    if _accuracy_freeze_allows_sample(indoor_frozen, unplanned):
                        self._accuracy.record(sample)
                    self._accumulate_energy(sample, elapsed, pending)
    
                    # T6 #52: the settled triple the diagnosis button re-runs.
                    _settle_interval_diag(self, sample, pending, elapsed, now)
    
                    # The defrost derate, from whichever estimator this install
                    # can support, while the learners are not frozen for some
                    # other reason — "defrosting" alone is exempted, because
                    # that interval is the derate's own evidence (#944).
                    if power_frozen in (None, "defrosting"):
                        self._settle_defrost(sample, defrost_window, unplanned)
    
            self._pending_prediction = {
                "when": now,
                # The meter sees the whole heat pump, so the prediction it is compared against is the whole
                # plan (space alone read every charge as a defrost loss), a run's learned approach included.
                "power": draw_range.expect(self._accuracy.draw, self._commanded_split(), ctx._thermal_params, now.timestamp(), interval_h),
                "split": self._commanded_split(),
                "flow_command": pump_arbiter.flow_command(self),
                "mode": self._current_action.get("mode"),  # routes draw_range.fold
                "space_power": float(self._current_action.get("power", 0.0)),
                "dhw_power": float(self._current_action.get("dhw_power", 0.0)),
                "combi_dhw_fraction": self._current_action.get("combi_dhw_fraction"),
                # T6: why the plan wanted this interval's draw, captured at
                # prediction time — the plan that commanded the draw, not
                # whatever plan exists when the interval settles.
                "space_reason": self._current_action.get("space_reason"),
                "dhw_reason": self._current_action.get("dhw_reason"),
                "price": self._get_current_price(),
                # The third fee-chokepoint site (#1): the settlement books spot
                # and fee as separate lines, so the ledger can itemise the bill
                # while "price" above stays what the kWh actually cost.
                "spot_price": self._current_spot_price(),
                "grid_fee": self._current_grid_fee(now),
                "predicted_temp": self._predicted_next_room_temp(),
                # #1935: the interval this prediction governs runs under a boost
                # overlay — either surface — so the sample it becomes is tagged.
                "boost_space": boost.space_boost_active(self),
                "outdoor": ctx._current_state.outdoor_temperature,
                "humidity": self._current_humidity(),
                "solar": ctx._current_state.solar_radiation,  # #2223, the sample's
                # T6 #52: the assumptions this interval starts under, for the
                # diagnosis re-run when it settles.
                "diag": self._capture_diagnosis_inputs(), **{k: self._current_action.get(k) for k in SETTLEMENT_KEYS},
                # On a wood house, whether wood heats it and, where it does, its fuel.
                **wood_settlement(ctx._config, self._external_heat.state.heating(), self._external_heat.state.free_heat_kw),
                **scenario_offer.pending_scenario_field(self.hass, ctx._config, self._current_spot_price(), now),
                **hybrid_source.pending_settlement(ctx._config, hybrid_source.flags_of(self),
                    entry_reader(self.hass, ctx._config, now=dt_util.utcnow), cooling=bool(self._pump_signals.mode.cooling)),
            }
        def _dhw_probe_temperature(self) -> float | None:
            """The tank's MEASURED temperature, or ``None`` when there is none.
    
            ``_current_state.dhw_temperature`` cannot answer this. It carries a
            55 °C modelling default, and ``_update_current_state`` deliberately
            PINS the last good value when a read fails, so on a house with no
            tank probe it reads as a perfectly steady 55 °C — which would train
            the hot-water record on a constant and draw a confidence band around
            a measurement that does not exist.
    
            Three gates, in order.
    
            1. The entity must be configured at all. Said plainly: today this is
               belt and braces, because ``_dhw_temperature`` is only ever
               assigned from an ``ok`` reading and gate 2 already answers an
               unconfigured house. It is here for the OTHER tank temperature in
               this class — ``_current_state.dhw_temperature``, the 55 °C
               modelling default, which the coordinator does fall back to
               elsewhere. One such fallback reaching this probe would train the
               record on a constant and report a flawless model. Note that
               ``_learning_frozen`` cannot stand in for it: an unconfigured slot
               must never freeze learning, so it answers None here.
            2. A value must have been read at least once.
            3. This interval must not be one the learners would refuse. That is
               the v5.1.3 discipline — freeze on ANY unusable configured input,
               not only a stale one — reached through the same predicate
               the learner's ``async_learn_dynamics`` uses, so the accuracy record and the
               tank's own learners admit exactly the same intervals.
            """
            if not getattr(self, "_ctx", self)._config.dhw_temp_entity:
                return None
            value = finite_float(self._dhw_temperature)
            if value is not None and self._learning_frozen(CONF_DHW_TEMP_ENTITY, sample=learning_freeze.Sample.PLANT) is None:
                return value
            return None
    
        def _file_dhw_lead_predictions(
            self, result: OptimizationResult, solve_time: datetime, dt_h: float
        ) -> None:
            """v5.2.0: the plan's tank-temperature promises, per lead bucket.
    
            Gated on a usable probe at FILING time as well as at scoring time.
            A promise filed while the tank is unmeasured could only ever be
            settled against the model's own default, which would teach the
            record that the model is flawless and draw a hairline band on a
            house that has no evidence at all.
            """
            if self._dhw_probe_temperature() is None:
                return
            trajectory = result.dhw_temp_trajectory
            if not trajectory:
                return
            for lead in LEAD_BUCKETS:
                idx = int(round(lead / dt_h))
                if 0 < idx < len(trajectory):
                    self._dhw_accuracy.note_lead_prediction(
                        utc_shift(solve_time, timedelta(hours=lead)),
                        lead,
                        float(trajectory[idx]),
                    )
    
        def _file_lead_predictions(self, result: OptimizationResult, solve_time: datetime) -> None:
            """T5 #16: file the plan's room-temperature promises per lead bucket.
    
            Same mode gate and same trajectory convention as the one-step
            accuracy sample: only a plan that is actually running makes
            promises worth scoring, and in two-zone mode the indoor sensor the
            score will use reads the upper floor.
            """
            ctx = getattr(self, "_ctx", self)
            if self._mode not in (MODE_AUTO, MODE_ECONOMY):
                return
            if self._sysid.active:
                # A step-response experiment overrides the plan for its
                # duration, so the plan's promises are fiction while it runs —
                # and any already on file were made by a plan the experiment
                # is about to override.
                self._accuracy.void_pending()
                self._dhw_accuracy.void_pending()
                return
            dt_h = max(ctx._opt_config.time_step_minutes, 1.0) / 60.0
            # Filed first, so a plan with no room trajectory to promise about
            # (the early return below) does not also silence the tank's record.
            self._file_dhw_lead_predictions(result, solve_time, dt_h)
            trajectory = result.sensor_trajectory(ctx._thermal_params.two_zone_enabled)
            if not trajectory:
                return
            space = draw_range.received_schedule(self._accuracy.draw, ctx._thermal_params, result.power_schedule, result.dhw_power_schedule, solve_time, dt_h)
            self._accuracy.note_promise(  # R9-UX-6: the day-ahead replay's promise, on the draw the pump takes
                solve_time, dt_h, trajectory, space, result.dhw_power_schedule, result.prices,
            )
            partial = learner_room_unread(ctx._config, rooms.whole_since(self, ctx._thermal_params.two_zone_enabled)) == ROOMS_PARTIAL_FREEZE
            for lead in () if partial else LEAD_BUCKETS:  # no lead promise from a house a partial room list set
                idx = int(round(lead / dt_h))
                if 0 < idx < len(trajectory):
                    self._accuracy.note_lead_prediction(
                        utc_shift(solve_time, timedelta(hours=lead)),
                        lead,
                        float(trajectory[idx]),
                    )
        def _predicted_next_room_temp(self) -> float | None:
            """What the plan says the room will be at the next interval.
    
            Only meaningful while the plan is what is actually running. In
            comfort, boost and off modes `_optimization_result` still holds the
            *last* auto-mode plan, whose trajectory assumed powers the fixed-rule
            action is not applying — pairing that stale prediction against reality
            would charge the model with errors it never made.
            """
            ctx = getattr(self, "_ctx", self)
            if self._mode not in (MODE_AUTO, MODE_ECONOMY):
                return None
            # #1935: the channel overlay leaves ``_mode`` "auto" while it governs
            # the action, so the gate above cannot see it — the same
            # suppression, for the same reason, through the other surface.
            if boost.space_boost_active(self):
                return None
            result = self._optimization_result
            if result is None or not result.room_temp_trajectory:
                return None
            steps = max(
                1,
                int(
                    round(
                        ctx._config.optimization_interval
                        / max(ctx._opt_config.time_step_minutes, 1.0)
                    )
                ),
            )
            trajectory = result.sensor_trajectory(ctx._thermal_params.two_zone_enabled)
            idx = min(steps, len(trajectory) - 1)
            return float(trajectory[idx])
        # ==================================================================
        # Energy dashboard statistics (item 15)
        # ==================================================================
    
        def _accumulate_energy(
            self, sample: AccuracySample, elapsed_hours: float, pending: dict[str, Any]
        ) -> None:
            """Accumulate realised energy and cost, split DHW versus space.
    
            Uses the *measured* draw when one exists, else the commanded plan.
    
            One meter, two circuits: the duty split is the time the mode entity
            shows in each duty where observed, else what the plan asked each
            circuit to draw (``heat_energy.attribution``). On a combi store the
            hot-water line recounts it by use (``heat_energy.recount_dhw``). The
            sensor attributes state it rather than present it as measured.
    
            The resistive carve-out stays METER-DRIVEN, deliberately: #1067's
            heater flags say an element is running, never how many kilowatts it
            took, and these lines must sum to the metered energy. The flags name
            the line and ``resistive_carve_out`` measures the kWh over the latch
            threshold, never over the plan's ask (#2729).
            """
            # No price covered the interval (#2229): the energy totals take its
            # kWh and no cost; NaN, which the ledger refuses line by line, keeps
            # its priced lines and spot sample out rather than booking 0.0.
            known_price = pending.get("price")
            price = float("nan") if known_price is None else float(known_price)
            planned_space, planned_dhw = _planned_split(pending)
    
            when = pending.get("when") or dt_util.now()
            spot = finite_float(pending.get("spot_price"), float("nan"))
    
            # T6 #40: a settlement landing in a new month means the old month
            # just closed — freeze its receipt before anything else books.
            self._roll_month(when)
    
            # The månadsspot shadow column (#23) settles on the month's *average*
            # spot price, so the average must sample every interval — including
            # the ones where nothing was consumed. Savings uses the same spot
            # sample; both book before the energy gate below.
            actual = sample.actual_power_kw
            if actual is None:
                actual = planned_space + planned_dhw
            energy = max(0.0, actual * elapsed_hours)
            ctx = getattr(self, "_ctx", self)
            settled = self._ledger.observe_spot_and_settle_savings(when, spot, {**pending, **hybrid_source.settled_snapshot(_ctx_of(self)._config, pending, hybrid_source.take_settled(self), elapsed_hours)}, energy, elapsed_hours)
            scenario_savings.maybe_book_interval(self._ledger, when, ctx._config, pending, energy, elapsed_hours, settled, clock=dt_util.utcnow)
            # T6 #65: the operation score's day book samples every interval
            # too — the flat-consumer baseline it replays against is the
            # time-mean spot price, idle hours included, but only hours whose
            # price was actually known.
            self._fold_score_sample(
                when,
                energy,
                energy * spot,
                spot,
                elapsed_hours,
                pending.get("spot_price") is not None,
            )
            if energy <= 0:
                self._schedule_ledger_save()
                return
    
            # The interval ``pending`` governed, read at this cycle's close: an
            # unplanned charge books as hot water (the whole-unit rule).
            dhw_share = heat_energy.meter_of(self).booked_dhw_share((planned_space, planned_dhw))
            dhw_energy = energy * heat_energy.recount_dhw(dhw_share, pending.get("combi_dhw_fraction"))
            space_energy = energy - dhw_energy
    
            self._energy_totals["space_energy_kwh"] += space_energy
            self._energy_totals["dhw_energy_kwh"] += dhw_energy
            self._energy_totals["total_energy_kwh"] += energy
            if known_price is not None:
                self._energy_totals["space_cost"] += space_energy * price
                self._energy_totals["dhw_cost"] += dhw_energy * price
                self._energy_totals["total_cost"] += energy * price
            # Per-channel monthly lines, so the accumulators can state a period
            # smaller than "lifetime" without a second store. Same numbers the
            # accumulators just folded, booked where the month's other receipts
            # live; the wear and immersion lines below book the same way.
            self._ledger.add(when, "dhw", kwh=dhw_energy, sek=dhw_energy * price)
            self._ledger.add(when, "space", kwh=space_energy, sek=space_energy * price)
    
            # The monthly ledger (T1): spot and DSO fee booked as separate lines,
            # so every later SEK claim can reconcile against the month's
            # receipts, and the fee never contaminates the spot column the
            # contract comparison settles on.
            fee = finite_float(pending.get("grid_fee"), 0.0)
            # T4a #11: resistive kWh are CARVED OUT of the spot line, not booked
            # on top of it — the lines must sum to the metered energy, or every
            # cross-line total overstates. The fee line keeps the full energy:
            # resistive kWh pay the grid fee like any other.
            resistive_line, resistive_kwh = resistive_carve_out(
                self._pump_signals.electric_heat, latched=self._immersion_active, immersion_element=ctx._config.immersion_feedback_enabled,
                actual_kw=sample.actual_power_kw, threshold_kw=immersion_level_kw(ctx._thermal_params), hours=elapsed_hours,
            ) or ("", 0.0)
            metered = energy - resistive_kwh
            self._ledger.add(when, "spot", kwh=metered, sek=metered * spot)
            # T6: the same metered kWh again, partitioned by WHY the plan drew
            # them — the duty split's space share under the space slot's reason,
            # its DHW share under the DHW slot's, never the combi recount. A partition, not a bonus column: the
            # reason lines must sum to the spot line, or every receipt built
            # from them overstates. A reason names WHY the plan ran a channel, so
            # a channel the plan was drawing nothing on books outside the plan
            # (#2256); ``IDLE_REASONS`` is that grouping's one owner.
            metered_dhw = metered * dhw_share
            metered_space = metered - metered_dhw
            for reason, kwh in explain_metered(metered_space, metered_dhw, space_reason=pending.get("space_reason"), dhw_reason=pending.get("dhw_reason")):
                self._ledger.add(when, f"reason:{reason}", kwh=kwh, sek=kwh * spot)
            if fee:
                self._ledger.add(when, "grid_fee", kwh=energy, sek=energy * fee)
            if resistive_line:
                self._ledger.add(when, resistive_line, kwh=resistive_kwh, sek=resistive_kwh * spot)
            self._schedule_ledger_save()
    
        def _contract_comparison(self, month: str | None = None) -> ContractComparison:
            """This month's metered consumption settled under each contract (#23).
    
            ``month`` defaults to the current month; the month-freeze receipt
            (T6 #40) passes the month that just closed so the shadow settlement
            in the receipt is the closed month's, not the new month's empty one.
    
            Hourly spot is what Tibber actually bills; monthly-average spot
            (månadsspot) is the same kWh at the month's mean spot price; fixed is
            the configured contract price. The "load profile value" is the
            öre/kWh the optimizer's shifting earns below the flat-consumer
            average — a household on månadsspot gains nothing from hourly
            shifting, and this is the proof, either way.
            """
            month = month or month_key(dt_util.now())
            # The settlement is over ALL metered kWh, the immersion carve-out
            # (#11) included: the ledger's one energy figure (#2255).
            energy = self._ledger.metered_energy(month)
            kwh, spot_cost = energy["kwh"], energy["sek"]
            out: ContractComparison = {
                "month": month,
                "kwh": round(kwh, 3),
                "hourly_spot_sek": round(spot_cost, 2),
            }
            fee_line = self._ledger.line(month, "grid_fee")
            if fee_line["sek"]:
                out["grid_fee_sek"] = round(fee_line["sek"], 2)
    
            costs: dict[str, float] = {"hourly_spot": spot_cost}
            mean_spot = self._ledger.meta_mean(month, "spot_price")
            if kwh > 0 and mean_spot is not None:
                monthly_avg_cost = kwh * mean_spot
                costs["monthly_avg_spot"] = monthly_avg_cost
                out["monthly_avg_spot_sek"] = round(monthly_avg_cost, 2)
                out["load_profile_value_per_kwh"] = round(
                    mean_spot - spot_cost / kwh, 4
                )
            fixed_price = getattr(self, "_ctx", self)._config.contract_fixed_price
            if kwh > 0 and fixed_price > 0:
                fixed_cost = kwh * fixed_price
                costs["fixed"] = fixed_cost
                out["fixed_sek"] = round(fixed_cost, 2)
            if len(costs) > 1:
                out["cheapest"] = min(costs, key=lambda name: costs[name])
            return out
    
        # ==================================================================
        # Insight (v4.0.0 T6): wear, receipts, scores, narrative, tiles
        # ==================================================================
    
        def _wear_price(self) -> float:
            """SEK one compressor start costs (#55). 0 until the user prices it."""
            ctx = getattr(self, "_ctx", self)
            return wear_price_per_start(
                ctx._config.compressor_replacement_cost,
                int(ctx._config.compressor_rated_starts),
            )
        def _effective_cycling_cost(self) -> float:
            """#55 (gated): the cycling penalty, floored by realised wear.
    
            max(), never replace — a user who priced chatter ABOVE the
            datasheet wear keeps their number; the autotune only stops the
            penalty understating a cost the user has made explicit through
            the replacement fields. With the flag off this is exactly the
            configured value.
            """
            cost = self.effective_config.compressor_cycling_cost
            if _ctx_of(self)._config.wear_autotune_enabled:
                cost = max(cost, self._wear_price())
            return cost
        def _book_starts(self, starts: list[datetime]) -> None:
            """#55: book each counted compressor start's wear price at its edge time, and save.
    
            The counter is ``running_signal``'s subscriber (part D): a start is
            an edge, timed by its first reading, so its month and its wear line
            take that one stamp. kWh 0 by design: the wear line is money, not
            energy, and a receipt that adds wear kWh to metered kWh double-counts.
            A released entry books and writes nothing.
            """
            if starts and not self._entry_released:
                wear = self._wear_price()
                for at in starts if wear > 0 else ():
                    self._ledger.add(at, "wear", kwh=0.0, sek=wear)
                self._schedule_ledger_save()
    
        def _roll_month(self, when: datetime) -> None:
            """#40: restate the capacity lines, then freeze closed months.
    
            The capacity line is booked every settlement, the closed month's
            final statement (its last window included, #2230) beside the open
            month's running one, before ``roll_receipts`` freezes what it kept
            (R9-UX-6).
            """
            tariff = self._capacity_tariff()
            if tariff.enabled:
                for month, peak_kw in self._peak_tracker.billing_statements(tariff):
                    self._ledger.book_capacity(month, peak_kw, tariff.price_per_kw)
            self._month_reports, closed = roll_receipts(
                self._ledger, self._month_reports, month_key(when), self._freeze_month_report
            )
            if closed:
                self._schedule_ledger_save()
    
        def _freeze_month_report(self, month: str) -> dict[str, Any]:
            """One month's receipt (#40), from ``ledger.freeze_month_report``."""
            return freeze_month_report(
                self._ledger,
                month,
                compressor_starts=self._start_counter.month_count(month),
                contract_comparison=self._contract_comparison(month),
            )
    
        def _fold_score_sample(
            self,
            when: datetime,
            kwh: float,
            sek: float,
            spot: float,
            elapsed_hours: float,
            spot_known: bool,
        ) -> None:
            """#65's operation evidence: today's kWh, SEK and spot samples.
    
            The day closes on the first sample of the next day — the daily
            replay against realised prices happens exactly once per day, on
            numbers the ledger already settled. The SEK fold is SIGNED: a
            negative-price hour where the consumer was paid must lower the
            day's mean paid price, not be zeroed away. The flat-consumer
            baseline is time-weighted and samples only intervals whose spot
            price was actually known — a missing price settling at the 0.0
            default would otherwise drag the baseline toward free electricity
            and flatter every real day.
            """
            day = when.date().isoformat()
            book = self._score_day
            if book.get("day") and book["day"] != day:
                self._close_score_day()
                book = self._score_day
            if not book.get("day"):
                book.update(
                    {"day": day, "kwh": 0.0, "sek": 0.0, "spot_sum": 0.0, "spot_h": 0.0}
                )
            if spot_known:  # #2229: an unpriced kWh pays nothing
                self._score_day = driving_grade.tally(book, kwh, sek, spot, elapsed_hours)
    
        def _close_score_day(self) -> None:
            """Replay yesterday against its own realised prices, fold the score.
    
            The replay: the same kWh bought flat at the day's time-mean spot
            price is what a non-shifting consumer pays. Buying 20 % below that
            scores 100; buying at or above it scores 0. Days with too little
            energy or price signal teach nothing and are skipped, not scored.
            """
            book = self._score_day
            self._score_day = {}
            kwh = finite_float(book.get("kwh"), 0.0)
            hours = finite_float(book.get("spot_h"), 0.0)
            if kwh < 0.2 or hours < 1.0:
                return
            mean_spot = finite_float(book.get("spot_sum"), 0.0) / hours
            if mean_spot <= 0.01:
                # Free or negative-price days: the ratio is meaningless, no
                # evidence. A short run freezes the EMA in place; past
                # SCORE_FREE_SPAN_RESET closes (1/SCORE_ALPHA, the EMA's
                # memory horizon) it resets (#908) -- no stale spring grade
                # on a summer date, and the streak rides the day book.
                streak = finite_float(book.get("free_streak"), 0.0) + 1.0
                self._score_day = {"free_streak": streak}
                if streak >= SCORE_FREE_SPAN_RESET:
                    self._operation_score = None
            else:
                drivers = driving_grade.held(self)
                self._operation_score = driving_grade.fold(drivers, self._operation_score, book, mean_spot)
            self._schedule_ledger_save()
    
        def _scores_view(self, advice: Mapping[str, Any]) -> Scores:
            """#65's scores off this coordinator's learners (``compose_scores``).
    
            ``advice`` is this cycle's ``model_restart_advice``, taken once.
            """
            operation = self._operation_score
            return compose_scores(
                envelope_score(
                    getattr(self, "_ctx", self)._thermal_params,
                    self._house_heat_loss_samples, advice,
                    getattr(self, "_ctx", self)._config,
                ),
                machine_score(self._cop_baseline, self._cop_health_cusum.stat,
                          probe_install(_ctx_of(self)._config).cop_measured(False)),
                (operation, None if operation is not None else operation_reason(self._score_day),
                 driving_grade.published(driving_grade.held(self), operation)),
                machine_evidence(self._cop_baseline, self._measured_cop.frozen_refusals),
            )
    
        def _narrative_view(self) -> Narrative:
            """#29: the current plan grouped by reason, with rendered lines."""
            result = self._optimization_result
            if result is None or not result.timestamps:
                return {"items": [], "lines": [], "language": "en"}
            dt_hours = max(getattr(self, "_ctx", self)._opt_config.time_step_minutes, 1.0) / 60.0
            prices = list(result.prices or [])
            items = narrative.build(
                {
                    "powers": list(result.power_schedule or []),
                    "prices": prices,
                    "reasons": list(result.space_reasons or []),
                },
                {
                    "powers": list(result.dhw_power_schedule or []),
                    "prices": prices,
                    "reasons": list(result.dhw_reasons or []),
                },
                dt_hours,
            )
            hass = self.hass
            language = str(getattr(getattr(hass, "config", None), "language", "en") or "en")
            # The narrative speaks the languages it has parity for; anything
            # else falls back to English rather than to silence.
            short = language.split("-")[0].lower()
            chosen = short if short in narrative.TEMPLATES else "en"
            return {
                "items": items,
                # The feed's code, as every other money surface (#1657).
                "lines": narrative.render(items, chosen, self.currency),
                "language": chosen,
            }
    
        def _capture_diagnosis_inputs(self) -> dict[str, Any] | None:
            """#52: what the plan assumed for the interval now starting.
    
            Captured at prediction time next to the accuracy pending sample,
            because a diagnosis re-run against inputs remembered any later
            would attribute the residual against assumptions the plan never
            made.
            """
            ctx = getattr(self, "_ctx", self)
            try:
                state = replace(ctx._current_state)
            except Exception:  # noqa: BLE001 - diagnosis is best-effort evidence
                _LOGGER.debug("Diagnosis inputs not captured", exc_info=True)
                return None
            now = dt_util.now()
            try:
                planned_wind, _ = self._current_weather()
            except Exception:  # noqa: BLE001 - wind is optional evidence
                _LOGGER.debug("Diagnosis wind not captured; recorded as 0", exc_info=True)
                planned_wind = 0.0
            return {
                "state": state,
                "planned": {
                    # The SPACE channel only: simulate_step's electrical_power
                    # heats the house, not the tank. Handing it the commanded
                    # total would charge every DHW charge to room heating.
                    "electrical_power": float(
                        self._current_action.get("power") or 0.0
                    ),
                    "outdoor_temp": ctx._current_state.outdoor_temperature,
                    "wind_speed": planned_wind,
                    "solar_radiation": ctx._current_state.solar_radiation,
                    "external_heat_kw": 0.0,
                    "humidity": self._current_humidity(),
                    "hour_of_day": now.hour + now.minute / 60.0,
                },
            }
        async def async_diagnose_interval(self) -> DiagnosisReport | None:
            """Service/button entry for #52; publishes on the insight view.
    
            The last SETTLED interval, from a snapshot on the loop: the worker
            gets copies, never this object (#1529).
            """
            report: DiagnosisReport | None = await _await_process(
                self.hass,
                diagnosis.diagnose_record,
                *_diagnose_payload(self),
            )
            _store_diagnosis(self, report)
            if report is None:
                _LOGGER.info(
                    "No settled interval to diagnose yet — one full "
                    "optimization interval must pass first"
                )
            if self.data is not None:  # D9-s1-01: publish the diagnosis, no cycle (``async_set_updated_data`` re-arms the interval)
                await _publish_uncycled(self, {**self.data, "insight": self._insight_view()})
            return report
    
        async def _maybe_refresh_price_tile(self, record: SolveRecord) -> None:
            """#39 (gated): refresh at most ONE tile after a scheduled solve.
    
            Rotating: one extra solve for a degree tile, three for the cap tile,
            whose steady figure (#2257) ``price_tiles.take`` holds to its own
            clock. ``async_simulate``'s background path (``limited=False``, #1753),
            and only when the solve's one background what-if is free (D9-s1-02).
            """
            if not getattr(self, "_ctx", self)._config.price_tiles_enabled:
                # Gate off means gone: stale what-if money left published
                # would outlive the user's decision to stop paying for it.
                price_tiles.book(self).clear()
                return
            specs = price_tiles.specs(record.config, record.params.max_electrical_power)
            if not solve_gate.admit_background(solve_gate.gate_for(self)) or (
                    spec := price_tiles.take(price_tiles.rotation(self), specs, dt_util.now())) is None:
                return
            name, overrides = spec
            try:
                answer = await self.async_simulate(
                    dict(overrides), limited=False, base=record, steady="power_cap_kw" in overrides
                )
            except Exception as err:  # noqa: BLE001 - tiles are decoration
                _LOGGER.debug("Price tile %s failed: %s", name, err)
                return
            # An error answer carries no figure, so the tile records nothing.
            price_tiles.record(price_tiles.book(self), name, overrides, answer, dt_util.now())
    
        def _insight_view(self) -> Insight:
            """Everything T6 publishes, in one additive block."""
            reports = self._month_reports
            # Once per cycle: the advisor sensor and the envelope grade read it.
            advice = model_restart_advice(self)
            return {
                "narrative": self._narrative_view(),
                "scores": self._scores_view(advice),
                "model_restart": advice,
                "compressor_starts": {
                    "lifetime": self._start_counter.lifetime,
                    "month": self._start_counter.month_count(
                        month_key(dt_util.now())
                    ),
                    "wear_price_per_start": round(self._wear_price(), 4),
                },
                "monthly_report": (
                    reports[max(reports)] if reports else None
                ),
                "price_tiles": price_tiles.published(price_tiles.book(self), dt_util.now().date()),
                "last_diagnosis": self._last_diagnosis,
            }
    
        # ==================================================================
        # Inverter frequency (v4.0.0 T7 #61)
        # ==================================================================
    
        def _freq_entity_reading(self) -> tuple[float | None, float, float, str | None]:
            """(reported Hz, range min, range max, source) for #61; the rules are
            ``freq_control.resolve_reading``'s."""
            cfg = getattr(self, "_ctx", self)._config
            return resolve_reading(
                cfg.compressor_freq_entity,
                cfg.compressor_freq_sensor,
                self.hass.states.get,
                cfg.compressor_freq_min_hz,
                cfg.compressor_freq_max_hz,
            )
        def _freq_mode(self) -> str:
            """The stage actually in force, not the one merely configured.
    
            Control requires ALL of: the number entity, the explicit opt-in,
            and a watchdog that has not stood the controller down. Everything
            else is observe -- a frequency sensor alone is enough to observe
            (#1067) -- and with neither there is nothing to observe.
            """
            ctx = getattr(self, "_ctx", self)
            number = ctx._config.compressor_freq_entity
            if not number and not ctx._config.compressor_freq_sensor:
                return "unconfigured"
            configured = ctx._config.freq_control_mode
            if number and configured == FREQ_MODE_CONTROL and not self._freq_fallback:
                return FREQ_MODE_CONTROL
            return FREQ_MODE_OBSERVE
        def _observe_frequency(self) -> None:
            """One cycle of #61: watchdog first, then the kW-per-Hz fold.
    
            The learning fold skips every interval :func:`_freq_fold_blocked`
            refuses -- immersion (#11 owns resistive draw) and a defrost among
            them. The watchdog rests only through a defrost: divergence
            evidence is about the write path, not about what the meter reads.
            """
            ctx = getattr(self, "_ctx", self)
            if (
                ctx._config.freq_control_mode != FREQ_MODE_CONTROL
                or not ctx._config.compressor_freq_entity
            ) and self._freq_fallback:
                # The user switched back to observe — or removed the entity
                # entirely, which unconfigures the feature just as explicitly.
                # Either is the acknowledgement that re-arms the latch and
                # retires its repair issue; a restart alone never clears it,
                # and without this clause a cleared entity would orphan both
                # forever behind a mode selector nothing renders any more.
                self._freq_fallback = False
                self._freq_watchdog.reset()
                ir.async_delete_issue(self.hass, DOMAIN, "freq_watchdog")
                self._spawn(self._async_save_thermal_learning())
            reported, hz_min, hz_max, _source = self._freq_entity_reading()
            if reported is None:
                return
            if self._freq_mode() == FREQ_MODE_CONTROL:
                # Divergence is only meaningful while the plan is actually
                # asking for the compressor AND the reading is in its running
                # range: an idle pump reading 0 Hz overnight, or one pausing
                # for a defrost, is an operating point at rest, not a write
                # path that stopped listening — three cycles of routine MPC
                # idle must not stand control down.
                watch_active = (
                    planned_draw_runs(self._commanded_power()) and reported >= hz_min
                    and not defrost_interval(self._pump_signals.defrosting)
                )
                if self._freq_watchdog.note_report(reported, active=watch_active):
                    # Three consecutive divergent ticks: the hardware is not
                    # actually listening (wrong register, protective mode, a
                    # write path that silently drops). Stand down and say so;
                    # the latch survives restarts.
                    self._freq_fallback = True
                    self._spawn(self._async_save_thermal_learning())
                    entity_id = str(
                        ctx._config.compressor_freq_entity or ""
                    )
                    _LOGGER.warning(
                        "Compressor frequency control stood down: %s reports "
                        "%.1f Hz against a commanded %.1f Hz for %d ticks",
                        entity_id,
                        reported,
                        self._freq_watchdog.commanded or 0.0,
                        self._freq_watchdog.strikes,
                    )
                    _create_issue(
                        self.hass,
                        DOMAIN,
                        "freq_watchdog",
                        is_fixable=False,
                        is_persistent=True,
                        severity=ir.IssueSeverity.WARNING,
                        translation_key="freq_watchdog",
                        translation_placeholders={"entity": entity_id},
                    )
            if self._measured_power is None or _freq_fold_blocked(self):
                return
            self._freq_map.observe(
                reported, float(self._measured_power), hz_min, hz_max
            )
        async def _command_frequency(self) -> bool:
            """The control stage's single write path — every rail in one place.
    
            Rate-limited to one write per five minutes, clamped to the
            entity's own range, deduplicated against the last command
            (``FrequencyWatchdog.command``, the write's tail), and a
            map with no evidence writes NOTHING: None is never a frequency.
            """
            entity_id = getattr(self, "_ctx", self)._config.compressor_freq_entity
            if not entity_id or self._freq_mode() != FREQ_MODE_CONTROL or self._mode == MODE_OFF or _plan_let_go(self) \
                    or fault_hold.held(self.entry) or not delivers_to(self.hass.states.get(entity_id)):  # a skipped write is never recorded (D16-s1-05)
                return False
            _reported, hz_min, hz_max, _source = self._freq_entity_reading()
            target = self._freq_map.recommend(
                self._commanded_power() or 0.0, hz_min, hz_max
            )
            if target is None:
                return False
            # On the entity's step and range before the dedup: the record is the value sent (D16-s1-01).
            target = on_entity_grid(self.hass, entity_id, float(np.clip(target, hz_min, hz_max)))
            now = dt_util.now()
            if (
                self._freq_last_write is not None
                and utc_elapsed_seconds(now, self._freq_last_write)
                < FREQ_WRITE_MIN_INTERVAL_S
            ):
                return target != self._freq_watchdog.commanded  # True: refused and unheld, the step tick retries it
            try:
                if not await off_restore.in_flight(self.hass, self.entry, number_restore.FREQUENCY_RESTORE, self._freq_watchdog.command(
                    target, lambda: off_restore.async_arm(self.hass, self.entry, _ctx_of(self)._config, number_restore.FREQUENCY_RESTORE),
                    lambda hz: self.hass.services.async_call(
                        "number", "set_value", {"entity_id": entity_id, "value": hz}, blocking=True),
                )):
                    return False
            except Exception as err:  # noqa: BLE001 - never break the cycle
                _LOGGER.error("Error commanding compressor frequency: %s", err)
                return False
            self._freq_last_write = now
            _LOGGER.info("Commanded compressor frequency %.1f Hz via %s", target, entity_id)
            return False
    
        def _freq_view(self) -> FreqControl:
            """#61's publication: the map, the stage, and what control WOULD do.
    
            The recommendation publishes in observe mode too — that is the
            observe stage's entire product: evidence for the user's go/no-go
            before any wire is touched.
            """
            reported, hz_min, hz_max, source = self._freq_entity_reading()
            mode = self._freq_mode()
            recommended = None
            exhausted = False
            if mode != "unconfigured":
                target = self._commanded_power() or 0.0
                recommended = self._freq_map.recommend(target, hz_min, hz_max)
                # "Running flat out on faith" must be visible: the flat-out
                # answer above the map's evidence is deliberate, but the user
                # deserves to see when it is extrapolation, not knowledge.
                exhausted = self._freq_map.evidence_exhausted(
                    target, hz_min, hz_max
                )
            view: FreqControl = {
                "mode": mode,
                "fallback_active": bool(self._freq_fallback),
                "reported_hz": reported,
                "recommended_hz": recommended,
                "evidence_exhausted": exhausted,
                "commanded_hz": self._freq_watchdog.commanded,
                "range_hz": (
                    [round(hz_min, 1), round(hz_max, 1)]
                    if mode != "unconfigured"
                    else None
                ),
                "map": (
                    self._freq_map.summary(hz_min, hz_max)
                    if mode != "unconfigured"
                    else {}
                ),
            }
            if source is not None:
                # Only a configured view gains the key, so the unconfigured
                # dict every install without either entity publishes is unchanged.
                view["source"] = source
            return view
    
        # ==================================================================
        # Revealed-preference comfort tuning (item 19)
        # ==================================================================
    
        def _comfort_weight(self) -> float:
            """The comfort weight a solve plans with: learned, or configured when off."""
            if not getattr(self, "_ctx", self)._config.comfort_learning_enabled:
                return self._comfort_learner.configured_weight
            return self._comfort_learner.effective_weight
    
        def _apply_comfort_weight(self) -> None:
            """Publish the comfort weight in a new configuration when the learner moves."""
            CoordinatorContext.publish_config(_ctx_of(self), self, comfort_weight=self._comfort_weight())
        def record_setpoint_override(self, requested: float) -> None:
            """Note that the user overrode the plan's setpoint.
    
            Called from the climate entity. Every override is the user saying the
            plan went too far in one direction, which is the only evidence anyone
            ever produces about what ``comfort_weight`` should be.
            """
            ctx = getattr(self, "_ctx", self)
            if not ctx._config.comfort_learning_enabled:
                return
            planned = float(self._current_action.get("setpoint", requested))
            delta = float(requested) - planned
            prices = [p.get("total", 0.0) for p in self._prices] or [1.0]
            mean_price = float(np.mean([finite_float(p, 0.0) for p in prices]))
            # Spot on BOTH sides of the ratio: the denominator is a mean over raw
            # Tibber entries, so a fee-inclusive numerator (T1's #1) would inflate
            # every override's price-weight by the fee regardless of hour.
            # A near-zero or negative mean has no "relative price" to learn
            # from — a negative denominator flips the sign, filing an
            # expensive-hour override as a cheap-hour complaint, and a tiny one
            # lets a single override swamp the learner. Recorded neutral
            # instead, same guard style as ``_record_quiet_comfort_period``.
            spot = self._current_spot_price()  # None: no price, no relative (#2229)
            relative = spot / mean_price if spot is not None and mean_price > 1e-6 else 1.0
            self._comfort_learner.record_override(
                OverrideEvent(
                    when=dt_util.now(),
                    delta_c=delta,
                    indoor_temp=ctx._current_state.room_temperature,
                    planned_setpoint=planned,
                    relative_price=relative,
                )
            )
            self._apply_comfort_weight()
        def _record_quiet_comfort_period(self) -> None:
            """Feed the learner the "nobody complained" half of the signal."""
            ctx = getattr(self, "_ctx", self)
            if not ctx._config.comfort_learning_enabled:
                return
            # The shared freeze discipline its sibling ``_track_curve_comfort``
            # consults: a defrost or a dead indoor sensor fakes a flat plan (#1332),
            # and an empty house complains about nothing (D7-s2-01).
            if self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.OCCUPANCY,
                                     evidence=learning_freeze.EXCLUDED_ROOM_EVIDENCE) is not None:
                return
            result = self._optimization_result
            if result is None or not result.room_temp_trajectory:
                return
    
            # Flatness only says the weight might be too high when swinging would
            # actually have paid: with near-flat prices there is nothing to trade
            # comfort against, and with no planned heating there is nothing being
            # held flat at any cost. Counting those periods ratcheted the weight
            # down to its floor over mild spells — every quiet day was read as
            # evidence, even the ones where flatness was free.
            prices = np.asarray(result.prices, dtype=float) if result.prices else None
            if prices is None or prices.size == 0:
                return
            mean_price = float(np.mean(prices))
            if mean_price <= 1e-6:
                return
            if float(np.max(prices) - np.min(prices)) / mean_price < 0.15:
                return
            heating_kwh = float(np.sum(np.asarray(result.power_schedule, dtype=float)) * ctx._opt_config.dt_hours)
            if heating_kwh < 1.0:
                return
    
            trajectory = np.asarray(result.room_temp_trajectory, dtype=float)
            span = float(np.max(trajectory) - np.min(trajectory))
            band = max(0.5, ctx._opt_config.comfort_temp_day - ctx._opt_config.min_temp)
            interval_days = ctx._config.optimization_interval / 1440.0
            self._comfort_learner.record_quiet_period(dt_util.now(), span, band, days=interval_days)
            self._apply_comfort_weight()
        async def async_reset_comfort_weight(self) -> None:
            """Return the comfort weight to the configured value; the button refreshes."""
            await self._accuracy_store.async_wait_for_read()
            self._comfort_learner.reset()
            self._apply_comfort_weight()
            await self._async_save_accuracy()
    
        # ==================================================================
        # Active system identification (item 18)
        # ==================================================================
    
        @property
        def system_identification_active(self) -> bool:
            return self._sysid.active
    
        def arm_system_identification(self, sweep: bool = False) -> sysid.ArmCause | None:
            """Arm an experiment for the next suitable moment (``sweep``: the sweep button's); why not, else ``None``."""
            ctx = getattr(self, "_ctx", self)
            return sysid.arm_refusal(
                self._sysid, dt_util.now(), ctx._config, ctx._thermal_params,
                self._house_heat_loss_samples, self._accuracy.draw, sweep,
            )
    
        async def _run_system_identification(self, prices: np.ndarray) -> None:
            """Advance sysid and override the plan when the experiment commands heat.
    
            Subject to the mode gate and the learners' freeze (#1523).
            Writes ``_current_action["power"]`` after the solve — the one route
            that bypasses mode bounds — so a response measured while cooling,
            faulted or offline seeds wrong parameters via ``_adopt_system_identification``.
            """
            ctx = getattr(self, "_ctx", self)
            if not self._sysid.active:
                return
            why = sysid.hold_reason(  # a space-heat ask: an unplanned charge's heat went to the tank
                self._pump_signals,
                self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.SPACE_HEAT,
                                      evidence=_space_evidence(self, self._commanded_split())),
                getattr(ctx, "_config", None),
                dt_util.now(),
            ) or sysid.sweep_hold_reason(self._sysid, lambda: pump_arbiter.sweep_band_k(self.arbiter_inputs()))
            if why is not None:
                self._sysid.stand_down(why)
                return
            params = ctx._thermal_params
            state = ctx._current_state
            override = await _sysid_step_off_loop(self.hass, self._sysid,
                now=dt_util.now(),
                room_temp=state.room_temperature,
                outdoor_temp=state.outdoor_temperature,
                price=self._get_current_price(),
                price_horizon=prices,
                learner_samples=self._house_heat_loss_samples,
                max_power_kw=params.max_electrical_power,
                cop=self._thermal_model.compute_cop(state.outdoor_temperature),
                plan_power_kw=float(self._current_action.get("power", 0.0)), interval_start=heat_energy.meter_of(self).cycle[0],
                # The slab pair must be the configured house's own (#943); the heat's interval is the meter's cycle.
                house=HousePlant.of_params(params), measured_heat_kw=_interval_measured_heat_kw(self),
            )
            if override is None:
                return
            # The override rides the plan base (#1752), so a later cycle that
            # keeps the plan still actuates the experiment's own command.
            boost.adopt_plan(self, sysid.override_action(
                self._current_action, override, self._sysid.kind, ctx._thermal_params.max_electrical_power))
        def _adopt_system_identification(self) -> None:
            """Seed the passive learners from a completed experiment.
    
            :func:`sysid.adoption_decision` rules, and its reason is published
            on every path (#1525): a refusal no longer leaves the fit's "ok".
            """
            result = self._sysid.result
            if not result.completed:
                return
            params = getattr(self, "_ctx", self)._thermal_params
            decision = adoption_decision(result, params)
            self._sysid.result = replace(result, completed=False, reason=decision.reason)
            if not decision.admit:
                _LOGGER.info("System identification not adopted: %s", decision.reason)
                return
            weight = decision.weight
            blended = (1.0 - weight) * self._house_heat_loss_scale + weight * decision.scale
            self._apply_house_heat_loss_scale(blended)
            self._house_heat_loss_samples = max(
                self._house_heat_loss_samples, int(20 * weight)
            )
            # Persist immediately: the whole point of an experiment is a result
            # good enough to outlive a restart, and the passive learner's periodic
            # save may be many samples away.
            self._spawn(self._async_save_thermal_learning())
            _LOGGER.info(
                "Adopted system identification result: heat loss scale now %.3f",
                self._house_heat_loss_scale,
            )
    
        # ==================================================================
        # Virtual battery view (item 20)
        # ==================================================================
    
        def _battery_view(self) -> Battery:
            """Publish the thermal stores as a battery."""
            ctx = _ctx_of(self)
            params = ctx._thermal_params
            cop = self._thermal_model.compute_cop(
                ctx._current_state.outdoor_temperature
            )
            view = battery_view.build(
                params,
                ctx._current_state,
                comfort_min=ctx._opt_config.min_temp,
                comfort_max=ctx._opt_config.max_temp,
                dhw_min=params.dhw_min_temp,
                dhw_max=params.dhw_max_temp,
                cop=cop,
                # The slab's ceiling is the optimizer's settlement cap, not a
                # comfort offset: heat above the temperature that sustains the
                # target is heat the plan can never spend, so counting it as
                # capacity overstates the store. Read at the outdoor temperature
                # in force now — the view is a snapshot of the house as it stands,
                # like every other figure in it.
                slab_max=slab_settlement_cap(
                    params,
                    ctx._opt_config.target_temp,
                    ctx._current_state.outdoor_temperature,
                ),
            )
            return view.as_dict()
        # ==================================================================
        # Forcing a run, and the what-if simulator (items 3, 21)
        # ==================================================================
    
        async def async_simulate(
            self,
            overrides: dict[str, Any],
            *,
            limited: bool = True,
            base: SolveRecord | None = None,
            steady: bool = False,
        ) -> dict[str, Any]:
            """Price a hypothetical comfort choice against the current forecast.
    
            Backs the card's what-if simulator. Three things matter here:
    
            * it runs off a **copy** of the configuration, so an exploratory drag
              can never disturb actual operation;
            * it is **rate-limited** for user callers, because a full solve is
              seconds of CPU and dragging a slider would otherwise trigger one
              per pixel. The slot is spent when a solve starts, so the failing
              arm is limited (#1448); of the asks overlapping a solve only the
              newest then solves (``solve_gate.user_slot``). ``limited=False``: the background
              callers' path — the price tile and the fuse advisor (#1753): it
              neither reads nor writes the user limiter or the card cache, so
              a card drag overlapping a background solve is answered fresh and
              keeps its answer and slot.
    
            The background callers price against ``base``, the record of the
            solve they follow; the card against the hubs as they stand, with
            this moment's solve values and the active away setback (#1795).
    
            ``steady`` adds the steady-state monthly figure (#2257): two more
            solves, off the loop and outside the #783 streak, never a seed and
            never the plan (``whatif.steady_pair``).
            """
            held = whatif.state_for(self)
            if limited and (kept := whatif.limited_answer(held, dt_util.now())) is not None:
                return kept
            async with solve_gate.user_slot(solve_gate.gate_for(self), limited) as admitted:
                if not admitted:  # D9-s1-03: a newer ask overtook this one while it waited
                    return {**held.answer, "rate_limited": True}
                ctx = getattr(self, "_ctx", self)
                now = dt_util.now()
                result = self._optimization_result
                if result is None:
                    return {"error": "no_plan", "rate_limited": False}
    
                # Same shared-instant discipline as the live solve: the shadow
                # solve's anchor and its arrays must not straddle a quarter
                # boundary, or its predicted_cost stops being comparable to the
                # plan it is differenced against below.
                horizon = self._forecast_arrays(now)
                if len(horizon.prices) < 4:
                    return {"error": "no_prices", "rate_limited": False}
    
                banded = base is None and _whatif_banded(self._away_state)
                if base is None:
                    config, params, state = self._solve_hubs(len(horizon.prices), banded=banded)
                else:
                    config, params, state = base.config, base.params, base.inputs.state
                # One snap for slot stamps and the shadow solve (#463).
                solve_at = plan_step_start(now)
    
                def _scratch(asked: Mapping[str, Any], held_start: bool = False) -> tuple[HeatPumpOptimizer, SolveInputs, float]:
                    return self._whatif_solve(asked, config, params, state, horizon, solve_at, held_start)
    
                try:
                    scratch, inputs, wood_sek = _scratch(overrides)
                except whatif.Refused as err:
                    return {"error": str(err), "rate_limited": False, **err.detail}
                if limited:  # the slot is spent when a solve starts (#1448, #1753)
                    held.last_at = now
                try:
                    _CURRENT_ENTRY_ID.set(self.entry.entry_id)  # #1755: per-entry fallback key
                    simulated = await _await_optimize(self.hass, scratch, inputs)
                    # A schedule change is priced by the thermostat's day energy on both
                    # sides, at this instant on these arrays; anything else by the pair.
                    days = whatif.schedule_days(*await _await_off_loop(self.hass, whatif.reference_days, _scratch({})[:2], (scratch, inputs))) if steady else None  # D9-s1-04
                except Exception as err:  # noqa: BLE001 - a what-if must never break ops
                    _LOGGER.warning("What-if simulation failed: %s", err)
                    return {"error": str(err), "rate_limited": False}
    
                async def _held_solve(asked: Mapping[str, Any]) -> Any:
                    return await _await_off_loop(self.hass, optimize_in_process, *_scratch(asked, True)[:2])
    
                horizon_hours, dt_hours = ctx._opt_config.horizon_hours, ctx._opt_config.dt_hours
                pair = await whatif.steady_pair(
                    held, result if base is None else base, (solve_at, state, banded), _held_solve, overrides,
                ) if steady and days is None else None
                figure = {} if days is None else price_tiles.schedule_figure(
                    *days, float(np.mean(inputs.forecast.prices)), wood_sek, horizon_hours,
                    price_tiles.realised_price(simulated, dt_hours))
                delta = simulated.predicted_cost - result.predicted_cost + wood_sek
    
                payload = {
                    "baseline_cost": round(result.predicted_cost, 2),
                    "simulated_cost": round(simulated.predicted_cost + wood_sek, 2),
                    "cost_delta": round(delta, 2),
                    **({"wood_sek": round(wood_sek, 2)} if "wood_slots" in overrides else {}),
                    **price_tiles.monthly_deltas(result, simulated, wood_sek, horizon_hours, pair),
                    **figure,
                    # T2: present only when the what-if capped power — the worst
                    # comfort-floor shortfall that cap forced, 0.0 when feasible.
                    **(
                        {
                            "power_cap_breach_c": simulated.predictive_info.get(
                                "power_cap_breach_c", 0.0
                            )
                        }
                        if "power_cap_kw" in overrides and simulated.predictive_info
                        else {}
                    ),
                    "savings_percentage": round(simulated.savings_percentage, 1),
                    "min_room_temperature": _sim_coldest(simulated),
                    # The comfort consequence, alongside the money. A cheaper plan that
                    # is colder or leaves the tank short is not the same trade, and a
                    # simulator that reported only the saving would be inviting the
                    # user to make exactly that mistake.
                    "baseline_min_room_temperature": _sim_coldest(result),
                    "min_dhw_temperature": _sim_dhw_low(simulated),
                    "baseline_min_dhw_temperature": _sim_dhw_low(result),
                    **whatif.slot_counts(simulated, dt_hours),
                    "compressor_starts": simulated.compressor_starts,
                    "projected_peak_kw": simulated.projected_peak_kw,
                    "overrides": overrides,
                    "rate_limited": False,
                }
                if limited:
                    held.answer = payload
                return payload
    
        def _whatif_solve(
            self, overrides: Mapping[str, Any], config: OptimizationConfig, params: ThermalParameters,
            state: ThermalState, horizon: Any, solve_at: datetime, held_start: bool,
        ) -> tuple[HeatPumpOptimizer, SolveInputs, float]:
            """One what-if solve of ``overrides``, unsolved: its optimizer on
            scratch copies, its inputs, and its spend outside the solve (wood)."""
            ctx = getattr(self, "_ctx", self)
            scratch_config, scratch_params = whatif.scratch_copies(config, params, overrides)
            # T2: a per-step electrical ceiling for shadow solves — the fuse
            # advisor (#3) and, later, the what-if tiles (#39).
            cap_extra = None
            if "power_cap_kw" in overrides:
                cap_extra = np.full(
                    len(horizon.prices), float(overrides["power_cap_kw"])
                )
            _quiet = quiet_windows.compose_with_silent(cap_extra, quiet_windows.overridden_config(ctx._config, overrides), ctx.hass.states.get, solve_at, len(horizon.prices), scratch_config.dt_hours, scratch_params.max_electrical_power, optimizer_active=self._mode != MODE_OFF)
            wood_err, wood_kw, wood_sek = simulate_wood_slots(
                dict(overrides), ctx._config, len(horizon.prices),
                ctx._opt_config.dt_hours, solve_at,
            )
            if wood_err:
                raise whatif.Refused(wood_err)
            (source,) = (hybrid_source.forecast(ctx._config, hybrid_source.flags_of(self), entry_reader(ctx.hass, ctx._config, now=dt_util.utcnow), len(horizon.prices), cooling=bool(self._pump_signals.mode.cooling))[0] if hybrid_source.configured(ctx._config) else None,)
            return HeatPumpOptimizer(ThermalModel(scratch_params), scratch_config), SolveInputs(
                **duty_switch.solved_fields(duty_switch.record_for(self), state),
                start_time=solve_at,
                held_start=held_start,
                approach=draw_range.solve_approach(self._accuracy.draw, scratch_params, solve_at.timestamp()),
                forecast=horizon.series(None if wood_kw is None else np.asarray(wood_kw, dtype=float), source=source),
                limits=SolveLimits(
                    power_caps_extra=_quiet.caps, power_caps_reasons=_quiet.cap_reasons,
                    # T5: same floors as the live plan, same reasoning —
                    # except the mold cap follows the SIMULATED target, so
                    # a what-if dragging the target down sees the floor
                    # that choice would actually get.
                    **rooms.floor_limits(rooms.lift_of(self), self._confidence_margins(len(horizon.prices)), scratch_config, solve_at, len(horizon.prices)),  # the baseline's lift, #3616
                    min_temp_floors=self._mold_floor_series(
                        horizon.outdoor_temps,
                        target_cap=float(scratch_config.target_temp),
                    ),
                    # The mode block too: the what-if is DIFFERENCED against the live
                    # plan, and an unblocked shadow of a blocked plan reads warmer than
                    # its baseline, so the fuse advisor's clamp would call a real
                    # comfort breach "feasible" (a smaller main fuse recommended).
                    space_blocked=self._pump_signals.space_blocked,
                    dhw_blocked=self._pump_signals.dhw_blocked,
                    off_steps=_quiet.off_steps,
                    quiet_actions=_quiet.actions,
                ),
            ), wood_sek
    
    # The typed config entry (runtime-data, Bronze): ``entry.runtime_data`` is the
    # entry's coordinator from ``async_setup_entry`` until Home Assistant unloads
    # the entry. Platforms and service handlers annotate with this and read the
    # coordinator from the entry, never from ``hass.data``.
    HeatPumpOptimizerConfigEntry = ConfigEntry[HeatPumpOptimizerCoordinator]
    
    
    def _raise_auth_failed(key: str, message: str, **placeholders: str) -> NoReturn:
        """Refuse the credential so Home Assistant starts reauthentication (D10-s1-03).
    
        ConfigEntryAuthFailed, not UpdateFailed: at setup Home Assistant stops
        retrying the entry and marks it for reauthentication; on a steady cycle
        the base class latches the failure and starts the flow itself.
        """
        raise ConfigEntryAuthFailed(
            message,
            translation_domain=DOMAIN,
            translation_key=key,
            translation_placeholders=placeholders,
        )
    
    
    def _fail_update_held(err: Exception) -> NoReturn:
        """Fail the update on an unexpected ``err``, leaving ERROR to Home Assistant (D1-s3-06, #4468).
    
        Home Assistant's DataUpdateCoordinator logs the first UpdateFailed at ERROR
        and recovery at INFO; writing ERROR here too emitted every failure and
        recovery twice. The traceback is kept at DEBUG for diagnosis.
        """
        _LOGGER.debug("Error updating Heat Pump Optimizer: %s", err, exc_info=err)
        _raise_update_failed("update_failed", f"Error updating data; technical detail: {err}", err, error=str(err))
    
    
    def _raise_price_failed(failure: PriceFailure, auth: bool) -> NoReturn:
        """A failed price fetch as its class's translated error (#3798): a refused token, else UpdateFailed."""
        if auth:
            _raise_auth_failed("tibber_auth_failed", failure, **failure.price_placeholders())
        _raise_update_failed(f"tibber_fetch_failed{failure.price_suffix}", failure, None, **failure.price_placeholders())
    
    
    def _raise_update_failed(
        key: str, message: str, cause: BaseException | None, **placeholders: str
    ) -> NoReturn:
        """Fail the update with an error the frontend can render translated (#1546).
    
        ``message`` stays the English text the log and ``last_exception`` show;
        ``key`` names the strings.json ``exceptions`` entry. Every coordinator
        UpdateFailed is raised here, outside the class, so none can omit the
        translation; tests/doc_claims.py counts each call as a raise site.
        ``cause`` is what the call site's ``raise ... from`` named. The Tibber
        latch passes None, which hides the implicit context its bare ``raise``
        kept; the base class logs an UpdateFailed without a traceback, so no
        log line changes.
        """
        raise UpdateFailed(
            message,
            translation_domain=DOMAIN,
            translation_key=key,
            translation_placeholders=placeholders,
        ) from cause
