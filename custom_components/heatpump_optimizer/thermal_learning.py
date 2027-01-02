"""The learners of the elapsed interval, and the one document they are kept in.

``ThermalLearning`` owns what the thermal-learning store saves of a learner, its
load, save and rollback, and the order the interval's learners run in. It reads the
cycle through :class:`LearningPorts` and never holds the coordinator.
"""
from __future__ import annotations

import contextlib
import functools
import logging
import math
from collections.abc import Awaitable, Callable, Collection, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any, cast, Final, NamedTuple

import numpy as np
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from . import (
    cop_law, draw_range, emitter_learning, flow_meter, heat_curve, heat_energy, learning_freeze, mixing_valve, room_source,
    valve_store, zone_learning,
)
from .emitters import read_fields, slab_estimates, slab_fields, starts_apart
from .accuracy import (
    COP_REFUSED_BLENDED, COP_REFUSED_DISTORTED, COP_REFUSED_FROST_BAND, COP_REFUSED_FROZEN,
    COP_REFUSED_LEARNING_OFF, COP_REFUSED_MODELLED, COP_REFUSED_NO_COP, COP_REFUSED_NO_HEAT,
    COP_REFUSED_NO_POWER, COP_REFUSED_OBSERVED, COP_REFUSED_SPAN_OPEN, COP_REFUSED_UNALIGNED, CopInterval,
    MeasuredCop,
)
from .const import (
    BUFFER_STORE_MIN_VOLUME, CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_BUFFER_COOLING_RATE, CONF_BUFFER_TANK_VOLUME,
    CAPACITY_FORGET, CONF_BUFFER_TANK_TEMP_ENTITY, CONF_COP_ENTITY, CONF_COP_SCALE, CONF_DHW_TEMP_ENTITY,
    CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_POWER_ENTITY, CONF_SOLAR_RADIATION_ENTITY,
    CONF_THERMAL_POWER_ENTITY, COP_BASELINE_ALPHA, COP_BASELINE_MIN_SAMPLES, COP_HEALTH_DRIFT,
    COP_HEALTH_THRESHOLD, COP_SCALE_MAX, COP_SCALE_MIN, DEFAULT_HOUSE_HEAT_LOSS_SCALE, DOMAIN,
    HEAT_LOSS_LEARNERS, HOUSE_HEAT_LOSS_SCALE_MAX, HOUSE_HEAT_LOSS_SCALE_MIN, HOUSE_LOSS_MAX_SAMPLE_HOURS,
    SOLAR_APERTURE_MAX, SOLAR_APERTURE_MIN, SOLAR_APERTURE_MIN_IRRADIANCE, VENT_CUSUM_CLIP_C, VENT_CUSUM_DRIFT_C, VENT_CUSUM_REFERENCE_HOURS,
    VENT_CUSUM_STARVE_HOURS, VENT_CUSUM_THRESHOLD_C, buffer_cooling_rate_bounds,
    default_buffer_cooling_rate, finite_float,
)
from .curve_learning import CurveLearner, worst_zone_margin_k
from .defrost import DefrostWindow, in_frost_band
from .drift import Cusum, utc_elapsed_seconds
from .entry_config import EntryConfig
from .external_heat import ExternalHeatState
from .fabric_learning import (
    BUFFER_COOLING_MIN_DELTA, BUFFER_COOLING_MIN_SAMPLE_HOURS, HOUSE_LOSS_MIN_DELTA, StandbyDecay,
    carried_lower_zone, fold_house_heat_loss_step,
    fold_aperture, fold_internal_gains, fresh_solar_aperture, heat_loss_anchors, internal_gains_gate_open, joint_gains_moments,
    learned_zone_temperature as _learned_zone_temperature, learner_entities, longest_sample_hours,
    loss_residual_rejected, opening_lower_interval, reset_joint_gains_moments, restored_gains_profile,
    loss_trust, slab_prior, taught, without_swapped, zone_capacity as _zone_capacity,
)
from .flow_lift import COUPLING_ANCHOR_MAX_H, curve_supply_temp, FlowCurveBias
from .flow_meter import (
    cop_evidence, cop_scale_step, dhw_reference_temp, learns_cop, replay_freeze, space_reference_cop,
)
from .freq_control import FrequencyMap
from .learner_progress import FreezeRecord, log_skip
from .payload import CurrentAction
from .pump_signals import PumpSignals
from .rooms import RoomReading
from .store import QuarantiningStore, save_held
from .thermal_model import (
    channel_heating_steps, immersion_over, is_sunlit_interval, learner_room_unread, planned_draw_runs, probe_install, pump_heat_now_kw,
    ThermalModel, ThermalParameters, ThermalState,
)
from .valve_store import charging_outlet_c, zone_bypasses_valve
from .zone_learning import LOWER

_LOGGER = logging.getLogger(__name__)
# The learned scale's store key and published attribute are this config key.
COP_STORE_KEY = CONF_COP_SCALE
#: The COP health watch's memory in the thermal-learning store, keyed apart
#: from its pre-R10-HOTFIX-COP-UNMEASURED "cop_baseline" and "cop_health_cusum",
#: whose samples a heat measurement never vouched for: the key is the provenance.
COP_BASELINE_KEY: Final = "cop_baseline_measured"
COP_HEALTH_CUSUM_KEY: Final = "cop_health_cusum_measured"
# House heat loss learning: the interval gates. The estimator, its step
# constants and the folds are ``fabric_learning``'s.
HOUSE_LOSS_MIN_SAMPLE_HOURS = 0.15
# What the re-anchor reads back; a store missing any is adopted on load.
HEAT_LOSS_ANCHOR_KEYS = ("house_heat_loss_anchor", "lower_floor_loss_anchor", "house_heat_loss_basis", "heat_loss_zone_entities", "house_heat_loss_emitters")
COP_NOMINAL_ANCHOR_KEY: Final = "cop_nominal_anchor"
SOLAR_APERTURE_ANCHOR_KEY: Final = "solar_aperture_anchor"
BUFFER_VOLUME_ANCHOR_KEY: Final = "buffer_tank_volume_anchor"
THERMAL_LEARNING_STORE_VERSION = 1

def _solar_aperture_product(params: ThermalParameters) -> float:
    return round(float(params.window_area * params.solar_heat_gain_coefficient * params.solar_orientation_factor), 6)

def _cop_nominal_anchor(params: ThermalParameters) -> float:
    return round(float(params.cop_nominal), 6)

def _buffer_volume_anchor(params: ThermalParameters) -> float:
    return round(float(params.buffer_tank_volume), 6)

def _buffer_default_rate(config: EntryConfig, params: ThermalParameters) -> float:
    """The owner's configured rate, else this tank's own; never ``params``' rate, which carries the learned one."""
    return float(ThermalParameters.from_config(config).buffer_cooling_rate or default_buffer_cooling_rate(params.buffer_tank_volume))

THERMAL_LEARNER_KEYS: Final = frozenset((
    "house_heat_loss_coefficient", "upper_floor_heat_loss", "lower_floor_heat_loss",
    CONF_BUFFER_COOLING_RATE, CONF_BUFFER_TANK_VOLUME, "window_area", "solar_heat_gain_coefficient",
    "solar_orientation_factor", "heat_pump_cop_nominal",
))

def _anchor_moved(stored: Mapping[str, Any], anchor_key: str, live: float) -> bool:
    """Whether the setting a stored ratio was learned against has been edited since (#4926, #4928, nominal COP)."""
    began = finite_float(stored.get(anchor_key))
    return began is not None and began != live

def _gives_way(stored: Mapping[str, Any], anchor_key: str, live: float, samples: Any) -> bool:
    """Whether a stored ratio yields to its default: its setting was edited, or nothing was learned for it (#5070).
    An anchor is no evidence: every save writes one, beside a value no sample ever moved too."""
    if _anchor_moved(stored, anchor_key, live):
        _LOGGER.info("The setting behind %s changed; what was learned against it starts again", anchor_key)
        return True
    return not taught(samples)

def _needs_anchor_save(stored: Mapping[str, Any], params: ThermalParameters, sensors: Any, live: Mapping[str, Any]) -> bool:
    raw_ap = stored.get("solar_aperture")
    cop_save = params.cop_map is None and (
        COP_NOMINAL_ANCHOR_KEY not in stored
        or _anchor_moved(stored, COP_NOMINAL_ANCHOR_KEY, _cop_nominal_anchor(params))
    )
    sol_save = SOLAR_APERTURE_ANCHOR_KEY not in stored or (
        isinstance(raw_ap, dict)
        and _anchor_moved(stored, SOLAR_APERTURE_ANCHOR_KEY, _solar_aperture_product(params))
    )
    buf_save = BUFFER_VOLUME_ANCHOR_KEY not in stored or _anchor_moved(
        stored, BUFFER_VOLUME_ANCHOR_KEY, _buffer_volume_anchor(params))
    return (not isinstance(sensors, Mapping) or set(sensors) != set(live) or not all(k in stored for k in HEAT_LOSS_ANCHOR_KEYS)
            or cop_law.law_moved(stored, params.cop_map) or cop_save or sol_save or buf_save)

def _reopen_losses(learner: ThermalLearning) -> None:
    """Let the losses move freely again from where they stand: on emitters believed too strong, they took the blame for the heat that never came."""
    learner.house_heat_loss_samples = min(learner.house_heat_loss_samples, 1)
    learner.splits = {zone: split._replace(samples=min(split.samples, 1)) for zone, split in learner.splits.items()}

def _sync_learned_settings(learner: ThermalLearning, prior_params: ThermalParameters) -> bool:
    changed, params = False, learner._ports.params()
    if (prior_params.heat_loss_coefficient, prior_params.upper_floor_heat_loss, prior_params.lower_floor_heat_loss) != (
        params.heat_loss_coefficient, params.upper_floor_heat_loss, params.lower_floor_heat_loss
    ):
        prior = heat_loss_anchors(prior_params, learner._ports.config(), learner._meter.earned, learner.splits[LOWER].ratio) | zone_learning.saved_splits(prior_params, learner.splits)
        changed = learner._reanchor(prior) or changed
    if _solar_aperture_product(prior_params) != _solar_aperture_product(params):
        learner.reset_solar_aperture(); changed = True
    if params.cop_map is None and _cop_nominal_anchor(prior_params) != _cop_nominal_anchor(params):
        learner.reset_cop(); changed = True
    if _buffer_volume_anchor(prior_params) != _buffer_volume_anchor(params):
        learner.reset_buffer(_buffer_default_rate(learner._ports.config(), params)); changed = True
    return changed

def _buffer_load_key(learner: ThermalLearning, stored: Mapping[str, Any], params: ThermalParameters) -> str | None:
    if _gives_way(stored, BUFFER_VOLUME_ANCHOR_KEY, _buffer_volume_anchor(params), stored.get("buffer_cooling_samples")):
        learner.reset_buffer(_buffer_default_rate(learner._ports.config(), params))
        return None
    return "buffer_cooling_rate"


def _restore_solar_aperture(learner: ThermalLearning, stored: Mapping[str, Any]) -> None:
    raw_ap = stored.get("solar_aperture")
    if not isinstance(raw_ap, dict):
        return
    if _gives_way(stored, SOLAR_APERTURE_ANCHOR_KEY, _solar_aperture_product(learner._ports.params()), raw_ap.get("n")):
        learner.reset_solar_aperture()
        return
    # A record without ``k`` holds moments about a zero origin, against a scale that moved: its scale stands until new ones teach.
    moments = (("k", 0.0), ("mx", 0.0), ("my", -np.inf), ("cov", -np.inf), ("var", 0.0), ("vy", 0.0)) if "k" in raw_ap else ()
    for key, lo in (("n", 0.0), ("scale", -np.inf), *moments):
        learner.solar_aperture[key] = _at_least(raw_ap.get(key), lo, learner.solar_aperture[key])
    learner.solar_aperture["scale"] = float(np.clip(learner.solar_aperture["scale"], SOLAR_APERTURE_MIN, SOLAR_APERTURE_MAX))


def _cop_load_key(learner: ThermalLearning, stored: Mapping[str, Any], params: ThermalParameters) -> str | None:
    if not learns_cop(learner._ports.config()):
        return None
    cop_key = cop_law.scale_key(stored, params.cop_map, COP_STORE_KEY)
    if cop_key is not None and params.cop_map is None and _gives_way(
        stored, COP_NOMINAL_ANCHOR_KEY, _cop_nominal_anchor(params), stored.get("cop_samples")
    ):
        learner.reset_cop()
        return None
    return cop_key
# COP learning. Slower than the house-loss learner because a single interval's
# ratio of commanded to measured power is noisy: compressor start transients,
# defrost cycles and any auxiliary heater all land in the measurement.
COP_LEARNING_ALPHA = 0.03
COP_LEARNING_MAX_STEP = 0.05
#: How lopsided the commanded split has to be before one curve owns the
#: interval. Below it the other channel is a rounding error; between the
#: two the interval belongs to neither and is dropped.
COP_CURVE_SHARE = 0.15


@dataclass(frozen=True)
class LearningPorts:
    """What the learners read of the cycle, and the few effects that are not theirs."""

    params: Callable[[], ThermalParameters]
    config: Callable[[], EntryConfig]
    comfort_floor_c: Callable[[datetime], float]
    state: Callable[[], ThermalState]
    model: Callable[[], ThermalModel]
    publish: Callable[..., None]
    frozen: Callable[..., str | None]
    freezes: Callable[[], FreezeRecord]
    signals: Callable[[], PumpSignals]
    measured_power: Callable[[], float | None]
    mean_power: Callable[[], float | None]
    immersion_active: Callable[[], bool]
    draw_distorted: Callable[[], bool]
    commanded_split: Callable[[], tuple[float, float]]
    commanded_power: Callable[[], float]
    space_power: Callable[[], float | None]
    action: Callable[[], CurrentAction]
    draw: Callable[[], draw_range.DrawRange]
    defrost_window: Callable[[], DefrostWindow]
    weather: Callable[[], tuple[float, float]]
    target_c: Callable[[], float]
    external_heat: Callable[[], ExternalHeatState]
    planned_slab: Callable[[], float | None]
    rooms_whole_since: Callable[[bool], bool | None]
    advance_rooms: Callable[[bool, datetime | None], None]
    room_sources: Callable[[], dict[str, room_source.SlotState]]
    room_report: Callable[[], dict[str, Any] | None]
    replay: Callable[[str, Callable[[], tuple[Any, ...]]], Awaitable[ThermalState | None]]
    interval_closed: Callable[..., Awaitable[None]]
    interval_learned: Callable[[], Awaitable[None]]
    cop_watch: Callable[[float | None], None]
    refresh_corrections: Callable[[], None]
    memory: Callable[[], dict[str, Any]]
    load_memory: Callable[[Mapping[str, Any]], None]
    planned_value: Callable[[str], float | None] | None = None


def _stored_learner(stored: Mapping[str, Any], key: str | None, samples: str, apply: Callable[[float], None], start: Callable[[], Any]) -> int | None:
    """Apply a scalar learner's stored ``key`` (the thermal store's four); its
    ``samples`` count, or None where the key is absent (or ``None``) or does not parse."""
    if key is None or (value := stored.get(key)) is None:
        return None
    try:
        count = _storable_sample_count(stored.get(samples, 1))
        if not taught(count):
            start()
            return 0
        apply(float(value))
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


def _learned_pair(entry: Sequence[Any], least: int = 1) -> list[Any]:
    """A stored ``[value, samples]`` fold, as the fold writes it (F9.3).

    The value is positive (a COP, a capacity in kW) and the count at least
    ``least``: one, or 0 where the fold seeds a measured floor (D15-s1-05);
    else ValueError: the entry is dropped, not installed.
    """
    value, count = float(entry[0]), _storable_sample_count(entry[1])
    if not (np.isfinite(value) and value > 0 and count >= least):
        raise ValueError(f"stored fold {entry!r} is not one a fold wrote")
    return [value, count]


def _learned_pairs(raw: Any, bucket: Callable[[Any], Any], least: int = 1) -> dict[Any, list[Any]]:
    """Every readable :func:`_learned_pair` of a stored bucket table, by ``bucket(key)``; a bad entry costs itself."""
    pairs: dict[Any, list[Any]] = {}
    for key, entry in raw.items() if isinstance(raw, dict) else ():
        with contextlib.suppress(TypeError, ValueError, OverflowError, IndexError, KeyError):
            pairs[bucket(key)] = _learned_pair(entry, least)
    return pairs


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


def replay_step(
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
    tank_c: float | None = None,
) -> ThermalState:
    """The interval replay's model step: the worker's job, shipped by name (P10).

    ``house_heat_kw`` is the house circuit's metered heat, the emitter node's
    delivery on a valved step (``ThermalModel.simulate_step``); ``source`` the
    hybrid source's ``SourceStep``, ``room_heat_kw`` room-source ``(upper, lower)`` kW.
    ``tank_c`` is what the tank's probe read at the close: what the tank lost beyond the
    replay's went into the house, so the delivery is measured however strong the emitters are.

    Beside emitters nobody has measured, ``model`` being a replay's own copy, the heat the house
    got, metered or read off the tank or else believed, is shared out on the pump's figure:
    each floor gets the part it was configured with, not what a guessed strength would draw."""
    wind_speed, precipitation = weather
    # #53: the replay must predict with the learned per-hour profile,
    # or its residuals never re-centre and the gains learner becomes
    # an open-loop integrator converging to α/ridge times the true
    # correction. None-profile (flag off, nothing learned) makes this
    # byte-inert.
    step = functools.partial(
        model.simulate_step, state, power, outdoor, wind_speed=wind_speed, precipitation=precipitation,
        solar_radiation=state.solar_radiation, dt_hours=dt_h, hour_of_day=hour_of_day,
        measured_heat_kw=measured_heat_kw, source=source, room_heat_kw=room_heat_kw)
    if starts_apart(model.params) and not zone_bypasses_valve(model.params):
        if house_heat_kw is None:
            tank_end_c = step().buffer_tank_temperature
            lost_kwh = 0.0 if tank_c is None else model.params.buffer_tank_thermal_mass * (tank_end_c - tank_c)
            house_heat_kw = (model._step_emitter_kwh + lost_kwh) / dt_h
        model.params = replace(model.params, emitters_rated=True)
    return step(house_heat_kw=house_heat_kw)


class FabricInterval(NamedTuple):
    """One elapsed interval, as both fabric learners replay it (#2249).

    Closed once per cycle by ``_close_interval``, the one place the
    baseline advances: the house scale and the lower floor's ratio read the
    same opening state, start, end, length and power, so neither sees the
    other's baseline move and their call order cannot silence one.
    """

    state: ThermalState
    start: datetime
    end: datetime
    dt_h: float
    power: float
    #: With zone groups, what the carry's replay of it gave; the learners read that one.
    replayed: ThermalState | None = None


def _probed_tank_c(learner: ThermalLearning, interval: FabricInterval) -> float | None:
    """The tank's probe at the interval's close, where the emitters start at a figure nobody has measured and that one tank feeds them all and is large enough to tell."""
    ports, params = learner._ports, learner._ports.params()
    if (not starts_apart(params) or params.buffer_tank_volume < BUFFER_STORE_MIN_VOLUME or params.two_tank_modelled or params.one_store or params.second_source or params.slab_fed_direct
            or not ports.config().buffer_tank_temp_entity
            or not learner._store_admitted(ports.commanded_split(), interval.start, CONF_BUFFER_TANK_TEMP_ENTITY)):
        return None
    return ports.state().buffer_tank_temperature


def _unproven_surplus(learner: ThermalLearning, interval: FabricInterval, value: float, residual: float) -> bool:
    """Whether ``residual`` is more warmth than a loss correction at or under the configured figure (``value``) may be lowered for.

    Emitters stronger than believed warm a room as a smaller loss does. What tells the two apart is a
    measured strength, or the house's heat measured for the interval; with neither the loss stays."""
    return (residual > 0.0 and value <= 1.0 and starts_apart(learner._ports.params())
            and learner.flow_bias.house_heat_kw is None and _probed_tank_c(learner, interval) is None)


def _emitter_pump_state(
    model: ThermalModel, heat_out: float | None, outdoor_c: float,
    measured: float | None, tank_c: float | None, pump_running: bool | None,
) -> tuple[bool, float | None]:
    """Confirmed pump state and heat for emitter learning: heat meter, power meter, or running signal only."""
    heat_kw = pump_heat_now_kw(model, heat_out, outdoor_c, measured, tank_c)
    if (reading := heat_out if heat_out is not None else measured) is not None:
        return channel_heating_steps((reading,), runs=(True,))[0], heat_kw
    if pump_running is False:
        return False, 0.0
    return bool(pump_running), None


def _emitter_record_trust(config: Any) -> dict[str, bool]:
    """What an emitter record kept in this house may rest on: a metered pump, and a heat meter with no entity naming its duty."""
    install = probe_install(config)
    return {"metered": install.measured_power or install.measured_heat, "duty_unseen": install.measured_heat and not install.duty_named}


class ThermalLearning:
    """The house, buffer, COP, aperture, gains, capacity, curve and flow learners."""

    def __init__(self, hass: HomeAssistant, entry_id: str, meter: heat_energy.HeatEnergyMeter, ports: LearningPorts) -> None:
        self._ports, self._meter = ports, meter
        params, config = ports.params(), ports.config()
        self.store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
            hass, THERMAL_LEARNING_STORE_VERSION, f"{DOMAIN}_{entry_id}_thermal_learning")
        self.buffer_cooling_rate: float = _buffer_default_rate(config, params)
        self.buffer_cooling_samples: int = 0
        self._buffer_decay = StandbyDecay(BUFFER_COOLING_MIN_SAMPLE_HOURS, BUFFER_COOLING_MIN_DELTA)
        self._last_buffer_temp_sample: float | None = None
        self._last_buffer_sample_time: datetime | None = None
        self._buffer_heating_since_sample: bool = False
        # 1.0 means the configured heat loss is taken at face value.
        self.house_heat_loss_scale: float = float(params.house_heat_loss_scale)
        self.house_heat_loss_samples: int = 0
        self._last_house_sample: ThermalState | None = None
        self._last_house_sample_time: datetime | None = None
        self.interval_from: datetime | None = None
        #: Each zone's learned share of the loss, by zone id (``zone_learning``).
        self.splits: dict[str, zone_learning.Split] = {
            LOWER: zone_learning.Split(), **zone_learning.stored_splits({}, params.zone_groups)}
        # #26: an open window shows as a sustained cold CHANGE in the replay residual (#2241).
        self.vent_cusum = Cusum(threshold=VENT_CUSUM_THRESHOLD_C, drift=VENT_CUSUM_DRIFT_C, side=-1,
                                clip=VENT_CUSUM_CLIP_C, reference_hours=VENT_CUSUM_REFERENCE_HOURS)
        self.cop_health_cusum = Cusum(threshold=COP_HEALTH_THRESHOLD, drift=COP_HEALTH_DRIFT, side=1)
        self.cop_samples, self.measured_cop = 0, MeasuredCop()
        self.valve_shift = valve_store.ValveCurveShift()
        self._pump_running: bool | None = None
        self._inert_folds()
        self._apply_cop_scale(config.cop_scale)

    def _inert_folds(self) -> None:
        """The additive learners at their start: a new install's, and what a rollback clears first."""
        #: Per (3 degC bucket, reference curve): a hot-water sample is judged against its own curve (#12).
        self.cop_baseline: dict[tuple[int, bool | str], list[float]] = {}
        self.capacity_envelope: dict[int, list[float]] = {}
        self.solar_aperture: dict[str, float] = fresh_solar_aperture()
        self.internal_gains_profile: list[float] | None = None
        self.curve_learner = CurveLearner()
        self.freq_map = FrequencyMap()
        self.flow_bias = FlowCurveBias()
        self.emitter_learner = emitter_learning.EmitterLearner()

    def restore(self, stored: Mapping[str, Any]) -> None:
        """A snapshot's document over the live one: cleared first, so a restore is no merge; the caller saves."""
        self._load_scalars(stored)
        today = self.curve_learner
        self._inert_folds()
        reset_joint_gains_moments(self)
        self._load_folds(stored)
        # The open day is this day's reading, not the snapshot's week-old one.
        self.curve_learner.open_day, self.curve_learner.open_worst = today.open_day, today.open_worst
        self._reanchor(stored)

    def sync_settings(self, prior: ThermalParameters) -> bool: return _sync_learned_settings(self, prior)
    async def async_wait_for_keys(self, keys: Collection[str]) -> None:
        if THERMAL_LEARNER_KEYS & set(keys): await self.store.async_wait_for_read()
    def reset_cop(self) -> None:
        self._apply_cop_scale(self._ports.config().cop_scale)
        self.cop_samples = 0
    def reset_solar_aperture(self) -> None:
        self.solar_aperture = fresh_solar_aperture()
        self._ports.publish(solar_aperture_scale=1.0)


    def reset_buffer(self, rate: float) -> None:
        """An explicit rate replaces the learned one; the caller saves."""
        self._apply_buffer_rate(rate)
        self.buffer_cooling_samples = 0
    def adopt_house(self, scale: float, weight: float) -> None:
        """Blend an experiment's scale in at ``weight``; the caller saves."""
        self._apply_house_scale((1.0 - weight) * self.house_heat_loss_scale + weight * scale)
        self.house_heat_loss_samples = max(self.house_heat_loss_samples, int(20 * weight), int(weight > 0.0))

    def observe_water(self, reader: Any, config: Any, running: bool | None, cooling: bool) -> None:
        """This cycle's supply temperature, heat output and COP reading, every cycle, the unreadable one too (#1067)."""
        self._pump_running = running
        flow_meter.observe_water(self.flow_bias, reader, config, running, self._ports.signals(), self._meter, self._ports.measured_power(), cooling)

    def observe_groups(self, state: ThermalState, temps: Sequence[float | None], readings: Sequence[RoomReading]) -> None:
        """This cycle's zone-group thermometers and callings, onto ``state``."""
        params = self._ports.params()
        zone_learning.watch_of(self, params).observe(state, params, temps, readings)

    def held_groups(self) -> Mapping[str, str]:
        """Why each zone group's split stands still."""
        return zone_learning.watch_of(self, self._ports.params()).held

    def replay_model(self, interval: FabricInterval) -> ThermalModel:
        """The live model's copy for a replay of ``interval``."""
        return zone_learning.replay_model(self, self._ports.model(), interval)

    def observe_frequency(self, hz: float, power_kw: float, hz_min: float, hz_max: float) -> None:
        """One admitted sample of the draw at a compressor frequency."""
        self.freq_map.observe(hz, power_kw, hz_min, hz_max)

    def advance_coupling(self, now: datetime) -> None:
        """The wood tank's rate moves with every closing interval, whatever the gates (D14-s3-04)."""
        self.flow_bias.advance_coupling(now, self._ports.state().wood_tank_temperature, self._longest_h(COUPLING_ANCHOR_MAX_H))

    async def async_release_vent(self, now: datetime) -> None:
        """Let go of an open-window latch that no residual can feed any more, and save."""
        if self.vent_cusum.release_if_starved(now, VENT_CUSUM_STARVE_HOURS):
            _LOGGER.info("Open-window detector released: no residuals for %.0f h", VENT_CUSUM_STARVE_HOURS)
            await self.async_save()

    def _longest_h(self, floor: float = HOUSE_LOSS_MAX_SAMPLE_HOURS) -> float:
        """The longest gap that is still one cycle here, hours."""
        return longest_sample_hours(self._ports.config().optimization_interval, floor)

    async def async_load(self) -> None:
        """Load the learned buffer cooling rate and house heat loss scale."""
        try:
            stored = dict(await self.store.async_load() or {})
        except Exception as err:
            _LOGGER.debug("Could not load learned thermal parameters: %s", err)
            return

        sensors = stored.get("heat_loss_zone_entities")
        stored = without_swapped(stored, sensors, live := learner_entities(self._ports.config()))
        self._load_scalars(stored)
        # Re-anchored before anything solves; gated write, last: `updated_at` defeats the hash skip.
        save = self._reanchor(stored) or _needs_anchor_save(stored, self._ports.params(), sensors, live)
        self.measured_cop = MeasuredCop.from_dict(stored.get("measured_cop") if COP_BASELINE_KEY in stored else None)

        # v4.0.0 T4a — the detectors' memory. Absent from every pre-T4
        # payload, and each loader tolerates garbage on its own.
        self.vent_cusum.load(stored.get("vent_cusum"))
        self.cop_health_cusum.load(stored.get(COP_HEALTH_CUSUM_KEY))
        self._ports.load_memory(stored)
        self._load_folds(stored)
        self._ports.refresh_corrections()  # published at the read like the scalars above; a restored fit is seeded from it
        # Last: the store's read fence is every save's and restore's load barrier only while nothing between
        # the read and here awaits; mid-load, this save wrote the COP and T4b defaults (R10-LEARNED-STORE-LOAD).
        if save:
            await self.async_save()

    async def async_save(self) -> None:
        """Persist the learned buffer and building parameters."""
        async def save() -> None:
            # D1-s2-52: wait before the payload; one built in flight is stale.
            await self.store.async_wait_for_read()
            await self.store.async_save(
                self.payload()
            )
        await save_held(self.store, "learned thermal parameters", save)

    def payload(self) -> dict[str, Any]:
        """The thermal-learning store's exact save shape.

        One producer for both the store and the weekly snapshot (#42):
        serialising learned state by any second path is how formats drift.
        """
        return {
            "buffer_cooling_rate": self.buffer_cooling_rate, BUFFER_VOLUME_ANCHOR_KEY: _buffer_volume_anchor(self._ports.params()),
            "buffer_cooling_samples": self.buffer_cooling_samples,
            # What the learners were fitted against, read back on load (_reanchor).
            **self._anchors(),
            "house_heat_loss_scale": self.house_heat_loss_scale,
            "house_heat_loss_samples": self.house_heat_loss_samples,
            "lower_floor_loss_ratio": self.splits[LOWER].ratio,
            "lower_floor_loss_samples": self.splits[LOWER].samples,
            # Every plan is priced through the COP curve, so a learned
            # correction that evaporated on restart silently re-based
            # all costs on the nameplate figure.
            COP_STORE_KEY: self.cop_scale,
            COP_NOMINAL_ANCHOR_KEY: _cop_nominal_anchor(self._ports.params()),
            "cop_samples": self.cop_samples,
            **cop_law.anchor_entry(self._ports.params().cop_map),
            "measured_cop": self.measured_cop.as_dict(),  # the sensor's value, kept across a restart
            # v4.0.0 T4a — the detectors' memory, all additive keys.
            "vent_cusum": self.vent_cusum.as_dict(),
            # Under COP_BASELINE_KEY, so a downgrade reads no baseline and
            # starts afresh, never one mixing measured and inferred samples.
            COP_BASELINE_KEY: {
                cop_law.baseline_key(k): [
                    round(v[0], 4),
                    int(v[1]),
                ]
                for k, v in self.cop_baseline.items()
            },
            COP_HEALTH_CUSUM_KEY: self.cop_health_cusum.as_dict(),
            **self._ports.memory(),
            # T4b learners (#17 #36 #53 #2) — all additive keys, so this
            # payload (and every weekly snapshot of it) stays loadable by
            # any earlier version.
            "capacity_envelope": {
                str(k): [round(float(v[0]), 3), int(v[1])]
                for k, v in self.capacity_envelope.items()
            },
            "solar_aperture": {
                k: round(float(v), 6) for k, v in self.solar_aperture.items()
            },
            SOLAR_APERTURE_ANCHOR_KEY: _solar_aperture_product(self._ports.params()),
            "internal_gains_profile": (
                [round(float(g), 4) for g in self.internal_gains_profile]
                if self.internal_gains_profile is not None
                else None
            ),
            "curve_learner": self.curve_learner.as_dict(),
            # T7 #61 — the kW-per-Hz map (a learner) and the watchdog's
            # stand-down latch (a safety fact, exempt from rollback).
            "freq_map": self.freq_map.as_dict(),
            # #1067: additive, so no store version bump; absent, it stays inert.
            "flow_bias": self.flow_bias.as_dict(),
            "emitter_output": self.emitter_learner.as_dict(),
            "updated_at": dt_util.now().isoformat(),
        }

    async def async_learn(self, prior: ThermalState, *, slab_unsensed: bool, reader: Any = None) -> dict[str, Any]:
        """The elapsed interval's learners; the state's fields the replays seed, by name.

        The interval is closed once, before either fabric learner (``FabricInterval``,
        #2249); closing it advances the baseline, so its time is read first.
        ``slab_unsensed``: the slab advanced from ``prior`` (`_propagated_slab`); with
        zone groups, what no thermometer gives of them. A heat counter's span folds last, on every learner's gates (#2261).
        """
        prior_at, opening = self._last_house_sample_time, self._last_house_sample
        interval = await self._closed_interval()
        await self._ports.interval_closed(interval, opening, prior_at)
        clean = {"lower": await self._async_learn_splits(interval)}
        clean["house"] = await self._async_learn_house(interval)
        if reader is not None:
            await self._async_learn_emitters(reader, prior_at)

        # Observed COP (a power entity only), saved on the house learner's
        # every-10-samples cadence: both share the thermal learning store.
        cop_samples_before = self.cop_samples
        self._learn_cop(self._ports.draw())
        clean["cop"] = self.measured_cop.refusal == COP_REFUSED_SPAN_OPEN
        await self._async_learn_span(clean)
        if self.cop_samples // 10 != cop_samples_before // 10:  # a release can fold several
            await self.async_save()
        await self._ports.interval_learned()
        slabs_c = await self._propagated_slab(prior, prior_at, interval, slab_unsensed)
        return zone_learning.carry(self._ports.params(), self._last_house_sample, slabs_c)

    def observe_valve_shift(self, reader: Any, model: Any, state: ThermalState, now_h: float, *, loop_still: bool = False) -> float:
        """Update the in-memory valve curve shift (Part 4) and return the active offset, K."""
        defrosted = self._ports.defrost_window().peek(dt_util.now()).any_defrost or bool(self._ports.signals().defrosting)
        return valve_store.observe_valve_shift(self.valve_shift, reader, model, state, now_h, loop_still=loop_still, defrosted=defrosted)

    def emitter_diagnostics(self) -> dict[str, Any]:
        """Diagnostics view for the per-zone emitter learner."""
        return self.emitter_learner.diagnostics_view(self._ports.params())

    async def _async_learn_emitters(self, reader: Any, since: datetime | None = None) -> None:
        """Feed this cycle into the per-zone emitter learner and publish learned multipliers."""
        await self.store.async_wait_for_read()
        params, state, cfg = self._ports.params(), self._ports.state(), self._ports.config()
        split, measured = self._ports.commanded_split(), self._ports.measured_power()
        tank_c = reader.read(CONF_BUFFER_TANK_TEMP_ENTITY).ok_value
        pump_on, heat_kw = _emitter_pump_state(self._ports.model(), self.flow_bias.heat_output_kw, state.outdoor_temperature, measured, tank_c, self._pump_running)
        room_frozen = self._ports.frozen(
            CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.SPACE_HEAT,
            since=since, evidence=self.space_evidence(split, room_heat=learning_freeze.ROOM_HEAT_ACCOUNTED),
        ) is not None
        watch = zone_learning.watch_of(self, params) if params.nzone_active else None
        now, ext, signals = dt_util.now(), self._ports.external_heat(), self._ports.signals()
        meter = emitter_learning.CycleMeter(now.timestamp() / 3600.0, heat_kw, self.flow_bias.heat_output_kw is not None, pump_on, self._meter.attribution(split))
        flags = emitter_learning.CycleFlags(
            self._ports.immersion_active() or immersion_over(measured, params, self._ports.commanded_power()),
            bool(self._ports.defrost_window().peek(now).any_defrost or signals.defrosting),
            room_frozen, bool(ext.active or ext.fading), bool(signals.mode_observed and signals.mode.cooling),
            not self._store_admitted(split, since, CONF_BUFFER_TANK_TEMP_ENTITY),
        )
        sample = emitter_learning.build_cycle_sample(params, state, cfg, reader, meter, watch=watch, separable=zone_learning.separable_zones(self, params), flags=flags)
        closed = self.emitter_learner.observe(params, sample)
        self._ports.publish(emitter_output=self.emitter_learner.in_use(params))
        if closed:
            await self.async_save()

    async def async_learn_buffer(self, buffer_temp: float) -> None:
        """Refine the buffer tank standby loss from quiet decay.

        Identical in form to the DHW cooling learner: an idle interval pins the
        time constant through ``UA/C = -ln(ΔT_end / ΔT_start) / Δt``, and the
        result is folded in as a lower envelope because every contaminating
        effect (a space heating call drawing from the tank) can only make the
        tank look leakier than it is.
        """
        now = dt_util.now()
        heating = planned_draw_runs(float(self._ports.action().get("power", 0.0)))

        previous_temp = self._last_buffer_temp_sample
        previous_time = self._last_buffer_sample_time
        heated = self._buffer_heating_since_sample or heating

        self._last_buffer_temp_sample = buffer_temp
        self._last_buffer_sample_time = now
        self._buffer_heating_since_sample = heating

        # An interval that is only *partly* externally heated does not look
        # like an outlier — it looks like a tank that cooled unusually slowly,
        # and COOLING_ALPHA_UP absorbs it rather than rejecting it. So
        # this learner in particular has to be told, not left to infer.
        frozen = self._ports.frozen(CONF_BUFFER_TANK_TEMP_ENTITY, sample=learning_freeze.Sample.STORE, since=previous_time)
        if frozen:
            self._buffer_decay.interrupt()
            self._ports.freezes().note_freeze("buffer", frozen)
            return

        # With a mixing valve the tank is a store the house draws on while the
        # pump is off — that is the feature — so a pump-off interval is not
        # quiet decay, and reading the draw as standby loss would creep the
        # learned rate toward its ceiling and quietly price storage off the
        # table. There is no interval this learner can trust in a throttling
        # mode; the volume-derived prior (or an explicitly configured rate)
        # stands instead.
        if mixing_valve.is_throttling(self._ports.params().mixing_valve_mode):
            return

        dt_h = None if previous_time is None else utc_elapsed_seconds(now, previous_time) / 3600.0
        if previous_temp is None or dt_h is None or heated or dt_h > self._longest_h():
            self._buffer_decay.interrupt()
            return

        fold = self._buffer_decay.fold(
            self.buffer_cooling_rate, previous_temp, buffer_temp, dt_h, self._buffer_bounds(),
            self._ports.params().buffer_room_temp)
        if fold is None:
            return
        observed, rate = fold
        self._apply_buffer_rate(rate)
        self.buffer_cooling_samples += 1

        _LOGGER.debug(
            "Learned buffer cooling: %.2f°C→%.2f°C over %.2fh gives %.2f °C/h, "
            "model now %.2f °C/h (%d samples)",
            previous_temp,
            buffer_temp,
            dt_h,
            observed,
            self.buffer_cooling_rate,
            self.buffer_cooling_samples,
        )
        await self.async_save()

    def track_comfort(self, now: datetime) -> bool:
        """#2's evidence: the day's worst (zone − comfort floor) margin; whether the learner owes a save.

        Measured zone temperatures against the floor the optimizer was
        enforcing at that hour, booked by ``CurveLearner.observe``.
        """
        ctx_config = self._ports.config()
        ctx_params = self._ports.params()
        ctx_state = self._ports.state()
        if not (ctx_config.curve_learning_enabled and heat_curve.commanded(ctx_config)):
            return False
        # An away setback sits deliberately below the normal floor this
        # tracker reads (the lowered floor lives only inside the solve's
        # private ``SolveRecord`` copy), so every vacation, and its recovery,
        # would read as a comfort miss and wipe the learned bias: the comfort kind's own reasons. Same for
        # a tripped window detector, a stale indoor sensor or none bar a whole room list (#2508): no evidence.
        if (self._ports.frozen(CONF_INDOOR_TEMP_ENTITY, *((CONF_LOWER_FLOOR_TEMP_ENTITY,) if ctx_params.two_floors else ()), sample=learning_freeze.Sample.COMFORT, since=self._last_house_sample_time)
                or learner_room_unread(ctx_config, self._ports.rooms_whole_since(ctx_params.two_floors))) is not None:
            return False
        try:
            # The BASE floor, deliberately: #16's confidence margin lifts
            # the floor inside the solve as a cushion against model error,
            # but eating into that cushion is not a comfort miss — only
            # dipping under the floor the user actually configured is.
            floor_c = self._ports.comfort_floor_c(now)
        except Exception:  # noqa: BLE001 - evidence, never operations
            _LOGGER.debug("Curve comfort not tracked this cycle", exc_info=True)
            return False
        margin = worst_zone_margin_k((
            ctx_state.room_temperature,
            ctx_state.upper_floor_temperature,
            ctx_state.lower_floor_temperature,
        ), floor_c)
        return margin is not None and self.curve_learner.observe(now, margin)

    def _load_scalars(self, stored: Mapping[str, Any]) -> None:
        """The four scalar learners and their sample counts: the store loader's and the snapshot restore's one parser
        (a COP scale learned on another law than the one in force is not loaded: ``cop_law.scale_key``, nor one turned off)."""
        params = self._ports.params()
        n = [_stored_learner(stored, key, samples, apply, start) for key, samples, apply, start in (
            (_buffer_load_key(self, stored, params), "buffer_cooling_samples", self._apply_buffer_rate, lambda: self.reset_buffer(_buffer_default_rate(self._ports.config(), params))),
            ("house_heat_loss_scale", "house_heat_loss_samples", self._apply_house_scale, lambda: self._apply_house_scale(DEFAULT_HOUSE_HEAT_LOSS_SCALE)),
            ("lower_floor_loss_ratio", "lower_floor_loss_samples",
             lambda ratio: self._apply_split(LOWER, self.splits[LOWER]._replace(ratio=ratio)), lambda: self._apply_split(LOWER, zone_learning.Split())),
            (_cop_load_key(self, stored, params), "cop_samples", self._apply_cop_scale, self.reset_cop))]
        cur = (self.buffer_cooling_samples, self.house_heat_loss_samples, self.splits[LOWER].samples, self.cop_samples)
        self.buffer_cooling_samples, self.house_heat_loss_samples, lower, self.cop_samples = (c if v is None else v for v, c in zip(n, cur))
        self.splits[LOWER] = self.splits[LOWER]._replace(samples=lower)
        for group, split in zone_learning.stored_splits(stored, params.zone_groups).items():
            self._apply_split(group, split)

    def _load_folds(self, stored: Mapping[str, Any]) -> None:
        """Parse the additive learners' keys (#12 #17 #36 #53 #2).

        One parser for the store loader and the snapshot restore, so the
        two cannot drift apart.
        """
        self.cop_baseline.update(_learned_pairs(stored.get(COP_BASELINE_KEY), cop_law.baseline_bucket))
        self.capacity_envelope.update(_learned_pairs(stored.get("capacity_envelope"), int, least=0))
        _restore_solar_aperture(self, stored)
        self.internal_gains_profile = restored_gains_profile(stored.get("internal_gains_profile"), self.internal_gains_profile)
        raw_curve = stored.get("curve_learner")
        if isinstance(raw_curve, dict) and heat_curve.commanded(self._ports.config()):
            self.curve_learner = CurveLearner.from_dict(raw_curve)
        raw_freq = stored.get("freq_map")
        if isinstance(raw_freq, dict):
            self.freq_map = FrequencyMap.from_dict(raw_freq)
        raw_flow = stored.get("flow_bias")
        if isinstance(raw_flow, dict):
            self.flow_bias = FlowCurveBias.from_dict(raw_flow)
        params = self._ports.params()
        self.emitter_learner.load(stored.get("emitter_output"), params, stored.get("emitter_evidence"), **_emitter_record_trust(self._ports.config()))
        self._ports.publish(emitter_output=self.emitter_learner.in_use(params))
        if HEAT_LOSS_ANCHOR_KEYS[-1] not in stored and starts_apart(self._ports.params()):
            _reopen_losses(self)

    @_refuses_non_finite
    def _apply_cop_scale(self, scale: float) -> None:
        """Clamp the learned COP correction and push it to the model."""
        self.cop_scale = float(np.clip(scale, COP_SCALE_MIN, COP_SCALE_MAX))
        self._ports.publish(cop_scale=self.cop_scale)

    @_refuses_non_finite
    def _apply_buffer_rate(self, rate: float) -> None:
        """Clamp a buffer cooling rate to a plausible range and push it out."""
        low, high = self._buffer_bounds()
        self.buffer_cooling_rate = float(np.clip(rate, low, high))
        self._ports.publish(buffer_cooling_rate=self.buffer_cooling_rate)

    @_refuses_non_finite
    def _apply_house_scale(self, scale: float) -> None:
        """Clamp the house heat loss correction and push it to the model."""
        self.house_heat_loss_scale = float(np.clip(scale, HOUSE_HEAT_LOSS_SCALE_MIN, HOUSE_HEAT_LOSS_SCALE_MAX))
        self._ports.publish(house_heat_loss_scale=self.house_heat_loss_scale)

    def _void(self, learners: Sequence[str], groups: Sequence[str], why: str) -> bool:
        """The one void path (a zone-sensor swap, the reset action): each named learner, and zone group's ratio, to 1.0, no samples."""
        if HEAT_LOSS_LEARNERS[0] in learners:
            self._apply_house_scale(DEFAULT_HOUSE_HEAT_LOSS_SCALE)
            self.house_heat_loss_samples = 0
            reset_joint_gains_moments(self)
        for zone in (*(LOWER for name in learners if name == HEAT_LOSS_LEARNERS[1]), *groups):
            self._apply_split(zone, zone_learning.Split())
        for learner in (*learners, *(f"loss ratio of {group}" for group in groups)):
            _LOGGER.warning("Learned %s reset to the configuration: %s", learner, why)
        return bool(learners or groups)

    def _anchors(self) -> dict[str, Any]:
        """The ``HEAT_LOSS_ANCHOR_KEYS`` as the configuration in force writes them."""
        ctx_config = self._ports.config()
        ctx_params = self._ports.params()
        return heat_loss_anchors(
            ctx_params, ctx_config, self._meter.earned, self.splits[LOWER].ratio
        ) | zone_learning.saved_splits(ctx_params, self.splits)

    def _buffer_bounds(self) -> tuple[float, float]:
        """Plausible cooling-rate range for *this* tank, C/h.

        Volume-dependent, because UA follows surface area while the rate is
        UA/C: a big accumulator loses proportionally far less than a small
        buffer. The flat bounds this replaced floored a 750 L tank around
        17 W/K when a real one is nearer 2, so the learner could never reach
        the truth however long it ran.
        """
        return buffer_cooling_rate_bounds(
            self._ports.params().buffer_tank_volume
        )

    def _close_interval(self) -> FabricInterval | None:
        """Close the elapsed interval for both fabric learners; advance the baseline.

        The one place it moves (``FabricInterval``). ``None`` -- no sample this cycle
        for either -- without a baseline or a trustworthy power, or outside the interval bounds.

        The action that governed the elapsed interval is the one in
        the ``action`` port *right now*: the learners run before this cycle's
        optimization replaces it, so it still holds what the pump was told at
        the previous cycle -- exactly the interval being replayed. The old
        snapshot taken a cycle earlier was one action further back, and under
        bang-bang price scheduling that off-by-one injected a spurious residual
        an order of magnitude above the learning signal. The power is
        the ``space_power`` port's (v4.0.5), whose ``None`` skips the interval:
        a skipped one loses convergence, a wrong power replayed corrupts a persisted parameter.
        """
        now = dt_util.now()
        previous_state, previous_time = self._last_house_sample, self._last_house_sample_time
        power = self._ports.space_power()
        # Snapshot for the next interval before any early return, so a rejected
        # sample does not poison the following one with a stale baseline.
        self._last_house_sample = replace(self._ports.state())
        self._last_house_sample_time = now
        self._ports.advance_rooms(self._ports.params().two_floors, previous_time)  # with the baseline, F1
        zone_learning.watch_of(self, self._ports.params()).close(now)
        if previous_state is None or previous_time is None or power is None:
            return None
        dt_h = utc_elapsed_seconds(now, previous_time) / 3600.0
        if dt_h < HOUSE_LOSS_MIN_SAMPLE_HOURS or dt_h > self._longest_h():
            return None
        return FabricInterval(previous_state, previous_time, now, dt_h, power)

    async def _async_learn_house(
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
        sensor. ``interval`` is the one ``_close_interval`` closed for
        both fabric learners, or a closed counter span with its measured
        ``span_heat_kw``, whose gates held on every cycle
        (``_async_learn_span``). Returns whether this cycle's gates leave
        a span clean (:func:`_replay_gate`).
        """
        ctx_config = self._ports.config()
        ctx_params = self._ports.params()
        ctx_state = self._ports.state()
        observed = ctx_state.room_temperature
        # #2508: no room entity is the raw freeze, so it ranks before the
        # ventilation pass-through below and leaves no counter span clean.
        raw = learner_room_unread(ctx_config, self._ports.rooms_whole_since(ctx_params.two_floors)) or self._ports.frozen(
            CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_THERMAL_POWER_ENTITY,
            sample=learning_freeze.Sample.SPACE_HEAT,
            evidence=self.space_evidence(self._ports.commanded_split(), room_heat=learning_freeze.ROOM_HEAT_ACCOUNTED))
        heat_kw, clean, frozen, fold = self._replay_gate(interval, span_heat_kw, raw)
        # "ventilation" is the one reason to look past: the detector below
        # clears it and needs the residual to see the window close. Any other
        # reason makes the residual untrustworthy, detector included.
        vent_only = frozen == "ventilation"
        if frozen and not vent_only:
            self._ports.freezes().note_freeze("house", frozen)
            return log_skip(clean, "house heat loss", "frozen (%s)", frozen)

        if interval is None or observed is None:
            return log_skip(clean, "house heat loss", "%s", "no room reading" if interval else "no space interval (hot water, heater or power unread)")
        previous_state, previous_time, now, dt_h, previous_power, _replayed = interval

        outdoor = previous_state.outdoor_temperature
        # Same zone as the residual, or the Newton step is taken about a temperature
        # difference the residual does not describe; one params read spans the await.
        params = ctx_params
        if read := zone_learning.watch_of(self, params).over(previous_time, now)[1]:
            observed = _learned_zone_temperature(ctx_state, params, read)
        driving_temp = _learned_zone_temperature(previous_state, params, read, by_loss=True)
        delta_t = driving_temp - outdoor
        if not delta_t >= HOUSE_LOSS_MIN_DELTA:  # not a number: no zone group reads
            return log_skip(clean, "house heat loss", "indoor-outdoor %.1f K below %s K", delta_t, HOUSE_LOSS_MIN_DELTA)

        predicted_state = await self._replay_fabric(interval, heat_kw, "House heat loss")
        if predicted_state is None:
            return log_skip(clean, "house heat loss", "the replay failed")

        # Compare like with like: in two-zone mode the indoor sensor is the upper floor, not the
        # area-weighted average (+0.53 K systematic residual at a 1.5 K split). Zone groups compare as one house.
        predicted_room = _learned_zone_temperature(predicted_state, params, read)
        residual = observed - predicted_room
        if not np.isfinite(residual):
            return clean

        # #26, #2241, #2261: feed the open-window detector per cycle before rejection guards, with heat and sun.
        vent_changed = span_heat_kw is None and self.vent_cusum.update(now, float(residual), (
            previous_power * dt_h, (previous_state.solar_radiation or 0.0) * dt_h / 1000.0))
        if vent_changed:
            _LOGGER.info(
                "Open-window detector %s (stat %.2f)",
                "tripped" if self.vent_cusum.tripped else "released",
                self.vent_cusum.stat,
            )
            await self.async_save()
        if vent_only:
            # The detector has been fed; the learner itself stays frozen
            # until the window closes.
            self._ports.freezes().note_freeze("house", "ventilation")
            return clean
        if not fold:
            return clean
        if loss_residual_rejected(residual, "house heat loss"):
            return clean
        if _unproven_surplus(self, interval, self.house_heat_loss_scale, residual):
            return log_skip(clean, "house heat loss", "%s", "warmer than the emitters' unmeasured strength explains")

        # T4b (#36 #53): sunny intervals inform solar aperture; dark ones (#2223) feed internal gains.
        self._fold_aperture(previous_state, residual, dt_h, heat_kw)
        if is_sunlit_interval(previous_state.solar_radiation):
            return log_skip(clean, "house heat loss", "sunlit interval")
        joint = ctx_config.internal_gains_learning_enabled and self._ports.frozen(
            CONF_INDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.OCCUPANCY,
            evidence=room_source.occupancy_evidence(self._ports.room_sources())) is None
        step = fold_house_heat_loss_step(
            joint_gains_moments(self) if joint else None, self.house_heat_loss_scale, self.internal_gains_profile,
            params, previous_time, residual, delta_t, dt_h,
            trust=loss_trust(self.house_heat_loss_samples, dt_h),
            fallback=(lambda: self._fold_gains(previous_time, previous_state, residual, dt_h),
                      lambda: self.internal_gains_profile),
        )
        if step is None:
            return clean
        target_scale, new_scale, self.internal_gains_profile = step
        self._apply_house_scale(new_scale)
        self.house_heat_loss_samples += 1
        room_source.fold_coefficient(self._ports.room_sources(), ctx_config, params, residual, _zone_capacity(params), dt_h)

        _LOGGER.debug(
            "Learned house heat loss: residual %.3f°C over %.2fh at ΔT=%.1f°C "
            "suggests scale %.3f, model now %.3f (%d samples)",
            residual,
            dt_h,
            delta_t,
            target_scale,
            self.house_heat_loss_scale,
            self.house_heat_loss_samples,
        )
        if self.house_heat_loss_samples % 10 == 0:
            await self.async_save()
        return clean

    def _learn_cop(self, draw: draw_range.DrawRange | None = None) -> None:
        """Fold this interval into the COP learner (``draw``: the running-draw evidence), unless it is turned
        off: then no cycle leaves a counter span clean for it either, so no span folds (#4002)."""
        self.measured_cop.refusal = (self._fold_cop(draw) if learns_cop(self._ports.config())
                                      else COP_REFUSED_LEARNING_OFF)

    def _fold_cop(self, draw: draw_range.DrawRange | None) -> str | None:
        """Compare measured electrical input with modelled thermal output.

        Without a power entity or a heat counter the COP is a curve fitted to
        a nameplate figure every plan's cost runs through. With either the COP
        scale learns; a measured COP needs metered heat too (``cop_sample``).

        Only intervals where the pump is genuinely running carry information;
        at low duty the measured average is dominated by standby draw.
        Returns the code of the guard that refused the interval, or ``None``
        when it folded.
        """
        ctx_config = self._ports.config()
        ctx_params = self._ports.params()
        ctx_state = self._ports.state()
        # #2261: a heat counter folds its COP at the span close, on the two
        # counters' deltas, so a counter is exempt here; its floor is judged there.
        if self._ports.measured_power() is None and not self._meter.counter:
            return COP_REFUSED_NO_POWER
        bias = self.flow_bias  # read first: an open window moves no measured heat
        heat_kw, cop, observed = bias.heat_output_kw, bias.cop_reading, bias.observed
        if self._ports.frozen(CONF_POWER_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_THERMAL_POWER_ENTITY, CONF_COP_ENTITY,
                                 sample=learning_freeze.cop_sample(observed or self._meter.counter),
                                 evidence=self.space_evidence(self._ports.commanded_split(), room_heat=learning_freeze.ROOM_HEAT_EXCLUDED)):
            self.measured_cop.frozen_refusals += 1  # machine_evidence's tally
            return COP_REFUSED_FROZEN

        commanded = self._ports.commanded_power()
        params, measured_heat, priced = ctx_params, probe_install(ctx_config).reads_cop, self.cop_scale
        # Past the freeze gate (a frozen cycle moves no scale), two things happen. First the held intervals
        # ``MeasuredCop.release`` lets out. Then the scale its heat-ask probe owes this cycle (``owed_scale``;
        # owner ruling D4). An experiment's cycle reads as no interval: its row is never admitted.
        experiment = self._ports.action().get("mode") == "system_identification"
        for row in self.measured_cop.release(draw, params, dt_util.now(), measured_heat):
            self._fold_cop_evidence(row.asked_kw, row.drawn_kw, None, row.reference, row.cop_scale)
        if (owed := self.measured_cop.owed_scale(lambda: ctx_config.cop_scale, dt_util.now(), not experiment)) is not None:
            self._apply_cop_scale(owed)
        if refusal := MeasuredCop.judge_floor(commanded, self._ports.measured_power(), params, draw, experiment, draw_range.inside_approach(draw) is not None):
            return refusal

        # In the frosting band the shortfall belongs to the defrost derate,
        # which learns from the same signal (defrost.in_frost_band). The
        # shared gate refuses a live defrost (#944); this refuses one that
        # ended earlier in the window, and the whole band when the flag is
        # not observed (none, unreadable, or past its horizon).
        if in_frost_band(ctx_state.outdoor_temperature):
            window = self._ports.defrost_window().peek(dt_util.now())
            if not window.observed or window.any_defrost:
                return COP_REFUSED_FROST_BAND

        # #11, extended by #1067: a resistive kW is not the compressor
        # being inefficient, and neither is a capped one. One predicate
        # (``draw_distorted``), inherited by everything on this tail.
        if self._ports.draw_distorted():
            return COP_REFUSED_DISTORTED
        if self._meter.counter:
            return COP_REFUSED_SPAN_OPEN

        # v4.0.5: without a heat reading this ratio trains the scale only while the pump
        # plausibly runs the plan: outliers are judged against a walking ratio EWMA (a fixed gate
        # deadlocks past it), a draw off the ask on draw_range's evidence; heat skips both.
        row = CopInterval(commanded, cast(float, self._ports.measured_power()), self._cop_reference(), priced, dt_util.now())
        ewma = self.measured_cop.walk_ratio(row.ratio)
        if not observed and (refusal := self.measured_cop.judge_ratio(ewma, row, params, draw, measured_heat)):
            return refusal
        return self._fold_cop_evidence(commanded, row.drawn_kw, heat_kw, row.reference, observed_cop=cop)

    def _fold_cop_evidence(
        self, commanded: float, electrical_kw: float, heat_kw: float | None,
        reference: tuple[float | None, bool, float | None], read_scale: float | None = None,
        *, observed_cop: float | None = None,
    ) -> str | None:
        """The COP fold's tail on one interval's evidence: a cycle's, a counter span's, or a held one's read at ``read_scale``;
        ``observed_cop``, a COP sensor's figure for it, which answers alone where one is configured (#4002)."""
        install = probe_install(self._ports.config())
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
            modelled_cop, commanded, electrical_kw, heat_kw, self.cop_scale if read_scale is None else read_scale, observed_cop
        )
        if not np.isfinite(observed_cop) or observed_cop <= 0.1:
            return COP_REFUSED_OBSERVED

        self._apply_cop_scale(cop_scale_step(self.cop_scale, target_scale, COP_LEARNING_ALPHA, COP_LEARNING_MAX_STEP))
        self.cop_samples += 1
        _LOGGER.debug(
            "Learned COP: commanded %.2f kW drew %.2f kW, implying COP %.2f "
            "against a modelled %.2f; scale now %.3f (%d samples)",
            commanded, electrical_kw, observed_cop, modelled_cop, self.cop_scale, self.cop_samples,
        )
        if read_scale is not None:
            return None  # a held interval trains the scale alone: the tail below reads THIS cycle's draw, ask and outdoor
        # #12: a measured sample, vetted on this path for frost, immersion, freezes and
        # low duty, feeds the health watch; an inference or estimate trains the scale alone.
        if measured:
            self.measured_cop.record(observed_cop, cop_curve_dhw, cop_dhw_temp, dt_util.now())
            self._observe_cop_health(float(observed_cop), cop_curve_dhw, install.cop_sensor)
            # #17 (gated): and the capacity envelope, for the same reason (D2-s3-03), on a space
            # interval: a hot-water one delivers its heat at the tank's lift (D2-s2-02).
            if not cop_curve_dhw and heat_energy.dhw_share(
                    self._meter.attribution(self._ports.commanded_split())) <= COP_CURVE_SHARE:
                self._fold_capacity(float(observed_cop), heat_kw)
        return None

    def _cop_reference(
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
        ctx_state = self._ports.state()
        outdoor = ctx_state.outdoor_temperature
        bias = self.flow_bias
        heat_kw, a = span or (bias.heat_output_kw, self._meter.attribution(self._ports.commanded_split()))
        observed = heat_kw is not None or bias.cop_reading is not None
        space_ref = (space_reference_cop(self._ports.model(), outdoor, observed, bias.last_supply_c), False, None)
        if not self._ports.signals().mode_observed:
            return space_ref
        duty = heat_energy.cop_duty(a, COP_CURVE_SHARE)
        if duty == heat_energy.SPACE:
            return space_ref
        if duty == heat_energy.DHW:
            at = dhw_reference_temp(self._ports.model().params, float(ctx_state.dhw_temperature),
                                    observed, bias.last_supply_c)
            return self._ports.model().compute_cop_dhw(outdoor, at), True, at
        return None, False, None

    def _observe_cop_health(
        self, observed_cop: float, dhw_curve: bool = False, sensor: bool = False
    ) -> None:
        """#12: the weeks-scale compressor-health watch.

        Baseline per (3 °C outdoor bucket, reference curve), fed only from
        the frost-band- and immersion-guarded samples `_learn_cop`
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
        judged = self._watch_lift(dhw_curve)
        if judged is None:
            return
        lift, curve = judged
        observed_cop = observed_cop / lift
        outdoor = float(self._ports.state().outdoor_temperature)
        # A COP sensor's samples keep baselines of their own (#4002): never a heat meter's.
        bucket = (int(np.floor(outdoor / 3.0)), cop_law.sensor_curve(curve, sensor))
        entry = self.cop_baseline.get(bucket)
        if entry is None:
            self.cop_baseline[bucket] = [float(observed_cop), 1]
            return
        baseline, count = float(entry[0]), int(entry[1])
        if count >= COP_BASELINE_MIN_SAMPLES and baseline > 0.5:
            shortfall = (baseline - float(observed_cop)) / baseline
            changed = self.cop_health_cusum.update(dt_util.now(), shortfall)
            if changed:
                if self.cop_health_cusum.tripped:
                    self._ports.cop_watch(baseline * lift)
                else:
                    self._ports.cop_watch(None)
        # While the watch is tripped the baseline stops absorbing samples:
        # otherwise the EWMA re-anchors to the degraded level within weeks
        # and a permanent fault "recovers" on its own, clearing the issue
        # the user was told clears only when efficiency does.
        if self.cop_health_cusum.tripped:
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

    def _fold_capacity(self, observed_cop: float, heat_kw: float | None = None) -> None:
        """#17: remember the most heat delivered per bucket (upper bound with slow forgetting).

        Fed only from ``_fold_cop_evidence``'s measured space samples. Only near-nameplate commands count, else
        the cap censors itself. A measured ``heat_kw`` (#1955 fold e) floors every load, never
        decays and never counts. Each sample is held at its bucket's floor temperature under the
        COP it was delivered at (behind a throttling valve, at the outlet the pump charges the buffer
        at: D2-s2-02), so the cap round-trips to that heat at the plan's law (#4653).
        """
        ctx_config = self._ports.config()
        ctx_params = self._ports.params()
        ctx_state = self._ports.state()
        drawn_kw = self._ports.measured_power()
        if not ctx_config.capacity_curve_enabled or drawn_kw is None:
            return
        p_max = float(ctx_params.max_electrical_power)
        nameplate = self._ports.commanded_power() >= 0.95 * p_max
        if p_max <= 0.1 or not (nameplate or heat_kw is not None):
            return
        thermal_kw = float(observed_cop) * float(drawn_kw) if heat_kw is None else heat_kw
        if not np.isfinite(thermal_kw) or thermal_kw <= 0.0:
            return
        state = ctx_state
        model = self._ports.model()
        hum = model.params.ambient_humidity
        bucket = int(np.floor(float(state.outdoor_temperature) / 3.0))
        thermal_kw *= model.compute_cop(bucket * 3.0, humidity=hum) / model.compute_cop(  # both floored at 1.0
            float(state.outdoor_temperature), humidity=hum,
            flow_temp=charging_outlet_c(state.buffer_tank_temperature, model.params.charge_offset_space_k, model.params.pump_max_outlet_c))
        entry = self.capacity_envelope.setdefault(bucket, [thermal_kw, 0])
        entry[0] = max(thermal_kw, float(entry[0]) * (CAPACITY_FORGET if nameplate else 1.0))
        entry[1] = int(entry[1]) + int(nameplate)

    def _fold_aperture(
        self, previous_state: ThermalState, residual: float, dt_h: float, heat_kw: float | None = None
    ) -> None:
        """#36: regress the sunny-step residual against modelled Q_solar.

        The slope of implied surplus power on the entered solar gain is
        exactly (true aperture / entered − 1) (``fold_aperture``).
        """
        ctx_config = self._ports.config()
        ctx_params = self._ports.params()
        if not ctx_config.solar_aperture_learning_enabled:
            return
        irradiance = float(previous_state.solar_radiation or 0.0)
        # The aperture is a ratio to its own sensor's sun: no sample on a stale reading or a stand-in (D7-s2-04).
        if irradiance < SOLAR_APERTURE_MIN_IRRADIANCE or replay_freeze(self._ports.frozen(
                CONF_SOLAR_RADIATION_ENTITY, sample=learning_freeze.Sample.SPACE_HEAT,
                evidence=learning_freeze.ACCOUNTED_ROOM_EVIDENCE), ctx_config, heat_kw) is not None:
            return
        capacity = _zone_capacity(ctx_params)
        if capacity <= 1e-6 or dt_h <= 1e-6:
            return
        x = self._ports.model().compute_solar_gain(irradiance)
        y = residual * capacity / dt_h  # implied surplus power, kW
        if x <= 1e-6 or not np.isfinite(y):
            return
        # The gain as entered and the surplus over it: ``x`` holds the scale in force, and a
        # sample measured against it would move with every step of the scale.
        gain = x / ctx_params.solar_aperture_scale
        self.solar_aperture.update(fold_aperture(self.solar_aperture, gain, y + x - gain))

    def _fold_gains(
        self,
        previous_time: datetime | None,
        previous_state: ThermalState,
        residual: float,
        dt_h: float,
    ) -> None:
        """#53: pull the interval's hour toward the residual it produced.

        Only dark intervals feed it — under real sun the same surplus is
        the aperture learner's business (#36). Each hour starts at the
        configured constant and is tethered by ``fabric_learning.fold_internal_gains``'s clip and the
        convergence gate, not by a pull back toward it (D2-s3-11).

        #2223: folded only once the heat-loss level has converged -- the
        residual's ΔT-part is hour-correlated, so the shape would learn it.
        """
        ctx_config = self._ports.config()
        ctx_params = self._ports.params()
        if not ctx_config.internal_gains_learning_enabled or not internal_gains_gate_open(
            self.house_heat_loss_samples
        ):
            return
        # D7-s2-01: the occupied house's gains; an away residual is the empty house's.
        if self._ports.frozen(CONF_INDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.OCCUPANCY,
                                 evidence=room_source.occupancy_evidence(self._ports.room_sources())) is not None:
            return
        if is_sunlit_interval(previous_state.solar_radiation):
            return
        self.internal_gains_profile = fold_internal_gains(
            self.internal_gains_profile, ctx_params, previous_time, residual, dt_h
        )

    async def async_reset(self, learners: Sequence[str] = HEAT_LOSS_LEARNERS) -> None:
        """The reset action: void ``learners`` and save; the button and the service refresh."""
        await self.store.async_wait_for_read()
        self._void(learners, [z for z in self.splits if z != LOWER and HEAT_LOSS_LEARNERS[1] in learners], "reset on request")
        await self.async_save()

    def fold_flow_lift(self, split: tuple[float, float], since: datetime | None = None) -> None:
        """#1067: fold this interval's supply-vs-curve residual into the bias.

        Six gates, and each is somebody else's question already answered:

        * a FRESH supply reading — ``last_supply_c`` is cleared every cycle the
          slot is unconfigured, unreadable or past its horizon, so this is also
          what makes an install that never maps the slot completely inert;
        * the efficiency learner's own duty floor, because below a third of
          nameplate the pump is barely running and the supply pipe is holding
          water the compressor stopped making;
        * learners not frozen, on the outdoor reading the curve is computed from;
        * the draw not distorted — ``draw_distorted``, not a restatement of
          it: a resistive element or a capped compressor is running the plant at
          a supply temperature the compressor did not choose;
        * a space-dominant interval by its attribution (the mode dwell where
          observed, else the commanded split), at the efficiency reference's
          ``COP_CURVE_SHARE``: the curve is a SPACE heating curve, and a hot-water
          interval runs the supply at the tank's charge temperature;
        * no throttling valve on a single-zone house: its supply is the valve's tank charge.

        The charging offsets and the coupling share (R11-OWNER-TWO-TANK-COUPLING-COP) take
        this interval's sample past the first, second and fourth gates and the attribution: a
        hot-water interval and a valve's tank charge are the samples they learn from. Each is
        admitted as a ``Sample.STORE`` over the stores it reads (D7-s2-03).

        ``split``: the closed interval's plan split, which the supply describes, not the plan in force (#3760).
        """
        ctx_config = self._ports.config()
        ctx_params = self._ports.params()
        ctx_state = self._ports.state()
        supply = self.flow_bias.last_supply_c
        if supply is None:
            return
        params, st, cfg = ctx_params, ctx_state, ctx_config
        if split[0] + split[1] < draw_range.power_floor_kw(self._ports.draw(), params) or self._ports.draw_distorted():
            return
        meter = self._meter
        a = meter.attribution(split)
        if a.space + a.dhw <= 1e-6:
            return
        share = heat_energy.dhw_share(a)
        admitted = functools.partial(self._store_admitted, split, since)
        if admitted(CONF_BUFFER_TANK_TEMP_ENTITY if share <= COP_CURVE_SHARE else CONF_DHW_TEMP_ENTITY):
            self.flow_bias.fold_charge(
                share, COP_CURVE_SHARE,
                st.buffer_tank_temperature if cfg.buffer_tank_temp_entity else None,
                st.dhw_temperature if cfg.dhw_temp_entity else None, params.pump_max_outlet_c)
        if admitted(CONF_BUFFER_TANK_TEMP_ENTITY, CONF_POWER_ENTITY, CONF_OUTDOOR_TEMP_ENTITY):
            measured = meter.interval_space_heat_kw(self.flow_bias.heat_output_kw, split, params.dhw_store.capacity_kwh_per_c)
            heat = pump_heat_now_kw(self._ports.model(), measured, st.outdoor_temperature, self._ports.measured_power())
            self.flow_bias.fold_coupling(share, COP_CURVE_SHARE, (params, self._ports.model()), st,
                                           self._ports.measured_power(), heat, self._ports.external_heat())
        if mixing_valve.is_throttling(params.mixing_valve_mode) and not params.several_zones:
            return
        # An unplanned charge runs the supply at the tank's charge temperature (#3760).
        if self._ports.frozen(CONF_OUTDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.PUMP_READING, since=since,
                                  evidence=self.space_evidence(split, room_heat=learning_freeze.ROOM_HEAT_EXCLUDED)) is not None:
            return
        if heat_energy.dhw_share(a) > COP_CURVE_SHARE:
            return
        curve = curve_supply_temp(self._ports.model(), st.outdoor_temperature, self._ports.target_c())
        if curve is None:
            return
        self.flow_bias.observe(supply, curve)
        _LOGGER.debug(
            "Flow-curve bias: supply %.1f °C against a curve of %.1f °C; "
            "bias now %.2f K (%d samples)",
            supply,
            curve,
            self.flow_bias.bias_k,
            self.flow_bias.samples,
        )

    def measured_heat_kw(self) -> float | None:
        """#2016, #2507: the measured heat kW for the interval a learner replays.

        ``None`` leaves the model inferring Q_hp from the draw and its own COP.
        Whether anything was measured is ``flow_meter.read_heat_output_kw``'s,
        with every source ranking and refusal; whether the interval was the
        house's is ``heat_energy.space_heat_kw``'s on its attribution, since the
        meter reads one sum and a hot-water charge is heat the rooms did not get.
        The one place the substitution is decided, so the two interval learners
        and the slab estimate cannot diverge about what the interval delivered.
        """
        return self._meter.interval_space_heat_kw(self.flow_bias.heat_output_kw, self._ports.commanded_split(), self._ports.params().dhw_store.capacity_kwh_per_c)

    async def _replay_interval(self, interval: FabricInterval, label: str, heat_kw: float | None) -> Any:
        """Replay the elapsed interval through the model off the loop, or None on failure (#4500).

        The port builds the arguments inside its latch: a replay whose arguments cannot be built has failed too."""
        room_kw = room_source.interval_kw(self._ports.room_sources(), self._ports.config(), self._ports.params())
        return await self._ports.replay(label, lambda: (
            self.replay_model(interval), interval.state, interval.power, interval.state.outdoor_temperature, self._ports.weather(),
            interval.dt_h, interval.start.hour + interval.start.minute / 60.0, heat_kw, self.flow_bias.house_heat_kw,
            *((None, room_kw, tank_c) if (tank_c := _probed_tank_c(self, interval)) is not None else (None, room_kw) if room_kw is not None else ())))

    async def _closed_interval(self) -> FabricInterval | None:
        """``_close_interval``, the new baseline's unmeasured zones the model's: a lower floor without a sensor, or zone groups.

        The room stand-in opened every replay cold of that zone, learnt as house loss: the replay carries it (``carried_lower_zone``)
        for its readers, the house learner and a counter span opened here, neither folding without a room (``learner_room_unread``).
        Until a replay has carried it this setup (``LOWER_ZONE_CARRIED``), the interval opens at ``lower_zone_at_rest``.
        Zone groups' slabs, and their air where nothing reads it, are carried through intervals the learners skip too (``zone_learning.carried``).
        """
        ctx_config, ctx_params, ctx_state, opening, opened_at = self._ports.config(), self._ports.params(), self._ports.state(), self._last_house_sample, self._last_house_sample_time
        params, interval = ctx_params, self._close_interval()
        if params.nzone_active:
            since = interval or self._space_interval(opening, opened_at, planned=True)
            end = since and await self._replay_fabric(since, self.measured_heat_kw(), "Zone groups")
            self._last_house_sample = zone_learning.carried(params, ctx_state, end, zone_learning.watch_of(self, params).read)
            return interval and interval._replace(replayed=end)
        if opening is not None and params.two_zone_enabled and not ctx_config.lower_floor_temp_entity and learner_room_unread(ctx_config) is None:
            interval = opening_lower_interval(interval, self._ports.model(), self._ports.weather())
            end = interval and await self._replay_interval(interval, "Lower zone carry", self.measured_heat_kw())
            self._last_house_sample = carried_lower_zone(cast(ThermalState, self._last_house_sample), opening, end, self._ports.model())
        return interval

    def _space_interval(self, opening: Any, opened_at: datetime | None, planned: bool = False) -> FabricInterval | None:
        """The time since ``opening`` on the space circuit's mean metered draw, or, ``planned``, on the commanded one where no reading is usable.

        ``None`` without either, and past the learners' sample window.
        """
        now, signals = dt_util.now(), self._ports.signals()
        dt_h = 0.0 if opened_at is None else utc_elapsed_seconds(now, opened_at) / 3600.0
        split = self._meter.slab_space_split(self._ports.commanded_split(), signals.space_heat, signals.mode_observed, self._ports.params().dhw_store.capacity_kwh_per_c)
        kw = draw_range.space_draw_kw(
            self._ports.draw(), self._ports.mean_power(), (split.space, split.dhw), self._ports.params(),
            shared=self._ports.immersion_active() or signals.electric_heat.resistive_heat, space_served=split.served)
        kw = split.space * split.served if kw is None and planned else kw
        if kw is None or opening is None or opened_at is None or not 0.0 < dt_h <= self._longest_h():
            return None
        return FabricInterval(opening, opened_at, now, dt_h, kw)

    async def _propagated_slab(self, prior: Any, prior_at: datetime | None, interval: FabricInterval | None = None, unsensed: bool = True) -> dict[str, float]:
        """The house's slabs nothing read, by the state's fields, advanced from ``prior`` by the heat delivered."""
        params = self._ports.params()
        fields = [field for field in slab_fields(params) if unsensed or field not in read_fields(params)]
        if not fields:
            return {}
        if (carried := zone_learning.house_slab_c(params, self._last_house_sample)) is not None:
            return {"slab_temperature": carried}
        since = self._space_interval(prior_at and slab_prior(prior, interval), prior_at)
        replayed = await self._replay_interval(since, "Slab estimate", self.measured_heat_kw()) if since is not None else None
        planned = self._ports.planned_value or (lambda key: self._ports.planned_slab() if key == "slab_temp_trajectory" else None)
        return slab_estimates(fields, replayed, planned)

    def space_evidence(
        self, split: tuple[float, float], *, room_heat: str = learning_freeze.ROOM_HEAT_UNSEEN,
    ) -> learning_freeze.Evidence:
        """A space-heat ask's evidence for the interval ``split`` planned (#3760, D12-s3-03)."""
        return learning_freeze.Evidence(unplanned_charge=(by := self._meter.attribution(split).by) == heat_energy.TANK, duty_missed=by == heat_energy.MISSED, room_heat=room_heat)

    def _store_admitted(self, split: tuple[float, float], since: datetime | None, *keys: str) -> bool:
        """Whether the interval ``split`` planned may teach a learner of a charged store read through ``keys``."""
        return self._ports.frozen(*keys, sample=learning_freeze.Sample.STORE, evidence=self.space_evidence(split), since=since) is None

    def _replay_gate(
        self, interval: FabricInterval | None, span_heat_kw: float | None, raw: str | None
    ) -> tuple[float | None, bool, str | None, bool]:
        """A fabric learner's ``(heat kW, span clean, freeze, folds)`` for one run (#2261).

        ``raw`` is the learner's ``frozen`` answer; the rule, and the
        inputs it reads, are :func:`heat_energy.replay_gate`'s.
        """
        cfg, heat_kw = self._ports.config(), self.measured_heat_kw()
        return heat_energy.replay_gate(
            span_heat_kw, interval, replay_freeze(raw, cfg, 0.0), replay_freeze(raw, cfg, heat_kw), heat_kw,
            self._meter, self._ports.commanded_split(), probe_install(cfg).heat_sees_dhw,
            self._ports.immersion_active() or self._ports.signals().electric_heat.resistive_heat)

    async def _async_earn_basis(self, heat_kw: float | None) -> None:
        """The first replay of a heat meter's reading earns the ``measured_heat`` basis.

        The earlier basis's evidence is void against it (``HEAT_LOSS_BASES``), so
        the void path runs first, before the replay, and the earned basis is saved.
        """
        meter = self._meter
        if heat_kw is not None and meter.earns_basis(probe_install(self._ports.config()).metered_heat_basis):
            prior = self._anchors()
            meter.earn_basis()
            self._reanchor(prior)
            await self.async_save()

    async def _replay_fabric(self, interval: FabricInterval, heat_kw: float | None, label: str) -> Any:
        """A fabric learner's replay of ``interval`` (:func:`_replay_interval`).

        The first replay of a heat meter's reading earns the ``measured_heat``
        basis before it runs (:func:`_async_earn_basis`).
        """
        await self._async_earn_basis(heat_kw)
        return interval.replayed or await self._replay_interval(interval, label, heat_kw)

    async def _async_learn_splits(self, interval: FabricInterval | None, span_heat_kw: float | None = None) -> bool:
        """Each zone's share of the loss, from its own thermometer (``zone_learning``), on the house learner's contract.

        Frozen with no indoor entity, as the house learner is: the replay couples
        every zone to the first, which then starts at a stand-in. A zone group also
        waits for what ``zone_learning.held_back`` names.
        """
        ctx_config = self._ports.config()
        ctx_params = self._ports.params()
        ctx_state = self._ports.state()
        zones = zone_learning.split_zones(ctx_params, ctx_config)
        if not zones:
            return False
        heat_kw, clean, frozen, fold = self._replay_gate(interval, span_heat_kw, learner_room_unread(
            ctx_config, self._ports.rooms_whole_since(ctx_params.two_floors)) or self._ports.frozen(
            CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, *(key for z in zones for key in z.sensor_keys), CONF_THERMAL_POWER_ENTITY,
            sample=learning_freeze.Sample.SPACE_HEAT,
            evidence=self.space_evidence(self._ports.commanded_split(), room_heat=learning_freeze.ROOM_HEAT_ACCOUNTED)))
        if frozen:
            self._ports.freezes().note_freeze("lower", frozen)
            return clean
        observed, save = ctx_state, False
        if interval is None or not fold or not (open_ := zone_learning.measurable(
                zones, interval.state, zone_learning.watch_of(self, ctx_params).hold(ctx_params, interval.start, interval.end, self._ports.room_report()))):
            return clean
        if (predicted := await self._replay_fabric(interval, heat_kw, "Lower floor loss")) is None:
            return clean
        open_ = zone_learning.quarter_zones(open_, ctx_params, interval.state)
        for zone_id, split, residual, target in zone_learning.fold_splits(
                open_, self.splits, self.house_heat_loss_scale, interval.state, observed, predicted, interval.dt_h):
            if _unproven_surplus(self, interval, self.splits.get(zone_id, zone_learning.Split()).ratio, residual):
                continue
            self._apply_split(zone_id, split)
            _LOGGER.debug("Learned %s loss split: residual %.3f°C over %.2fh suggests ratio %.3f, model now %.3f (%d samples)",
                          zone_id, residual, interval.dt_h, target, split.ratio, split.samples)
            save |= split.samples % 10 == 0
        if save:
            await self.async_save()
        return clean

    def _apply_split(self, zone_id: str, split: zone_learning.Split) -> None:
        """Hold ``split`` and publish its ratio; a non-finite one leaves the split as it was."""
        if math.isfinite(split.ratio):
            self.splits[zone_id] = split._replace(ratio=zone_learning.clipped(split.ratio))
            self._ports.publish(**zone_learning.published(self._ports.params(), self.splits))

    def _reanchor(self, stored: Mapping[str, Any]) -> bool:
        """Re-express the learned scale and ratios against the UA now configured, by ``zone_learning.reanchored``'s law.

        Restoring corrections fitted against other nameplates verbatim left
        the model up to 1.94x wrong (#86). A basis earlier than the one in force
        (G-ID-3: a power meter added, or a measured heat earned,
        ``_async_earn_basis``) voids the evidence, and a stored ``measured_heat``
        restores the earned basis first. A changed zone sensor voids its learner
        first, so the law cannot write it back. Returns whether the stored state
        changed, so callers can gate the one write."""
        self._meter.restore_basis(stored.get("house_heat_loss_basis"))
        live, was = self._anchors(), {zone: split.ratio for zone, split in self.splits.items()}
        swapped = self._void(*zone_learning.swapped(stored, live), "its sensor changed")
        new = zone_learning.reanchored(
            (self.house_heat_loss_scale, self.house_heat_loss_samples), self.splits, was, stored, self._anchors())
        if new is None:  # below the gate, or a store with no anchor, which the caller adopts on its next save
            return bool(swapped)
        (scale, self.house_heat_loss_samples), splits = new
        self._apply_house_scale(scale)
        for zone, split in splits.items():
            self._apply_split(zone, split)
        return True

    async def _async_learn_span(self, clean: dict[str, bool]) -> None:
        """A heat counter's span, folded at its close on every learner's ANDed gates (#2261).

        Which learners it reaches, and on what, is :func:`heat_energy.close_span`'s:
        the space share replays from the span's opening state, and the COP folds
        on the two counters' deltas, judged on the span's duty. A COP sensor's
        readings fold as the span's mean (``FlowCurveBias.observe_cop``, #4002).
        """
        ctx_params = self._ports.params()
        ctx_state = self._ports.state()
        meter = self._meter
        split = self._ports.commanded_split()
        modelled_cop = self._ports.model().compute_cop(ctx_state.outdoor_temperature)
        close = heat_energy.close_span(meter, clean, split, self._last_house_sample, self._last_house_sample_time,
                                       modelled_cop, COP_REFUSED_UNALIGNED, FabricInterval, COP_REFUSED_BLENDED)
        # The span's own evidence; its cycles' facts are already ANDed into ``clean``.
        if frozen := learning_freeze.reason(learning_freeze.Facts(), (), learning_freeze.Sample.SPACE_HEAT,
                                            learning_freeze.Evidence(unplanned_charge=close.unplanned_charge)):
            # One span, one note (it spoils every learner it would reach).
            if close.house or close.lower:
                self._ports.freezes().note_freeze("house" if close.house else "lower", frozen)
            if close.cop:
                self.measured_cop.refusal = COP_REFUSED_FROZEN
            return
        if close.lower:
            await self._async_learn_splits(close.interval, close.space_kw)
        if close.house:
            await self._async_learn_house(close.interval, close.space_kw)
        if close.cop:
            # With no power entity there is no per-cycle draw, so the span judges the floor.
            self.measured_cop.refusal = close.refusal or (None if self._ports.measured_power() is not None else MeasuredCop.judge_floor(close.asked_kw, close.elec_kw, ctx_params, self._ports.draw())) or self._fold_cop_evidence(close.asked_kw, close.elec_kw, close.heat_kw, self._cop_reference(close.reference), observed_cop=self.flow_bias.span_cop)

    def _watch_lift(self, dhw_curve: bool) -> tuple[float, bool | str] | None:
        """#1067: ``(divisor, baseline curve key)`` for a health sample, or ``None``.

        ``_learn_cop`` credits the pump's true COP at the supply it ran
        at, lift included, so one outdoor bucket holding 45 degC and 55 degC
        intervals reads the harder lift as a decline (+18 % at 8 degC). Once the
        plan prices the lift (``flow_curve_cop``), the watch judges a space
        sample at the reference flow instead: divided by the model's own Carnot
        factor at the MEASURED supply. Never the priced curve -- the bucket's
        spread is exactly the supply moving away from it.

        Three answers. ``(1.0, dhw_curve)``, the raw sample into the baseline it
        always went to, with the option off, for a hot-water sample (its curve
        prices its own hot water) and when no supply slot is configured.
        ``(factor, cop_law.lift_curve(cop_map))`` (``"lift"`` or ``"maplift"`` under a COP map) for a normalised space sample, which goes to its OWN
        baseline: a raw and a normalised COP differ by the lift itself, so a
        baseline holding both reads a healthy pump as 31-38 % better or worse
        whenever the option or the slot is toggled, or a store from before the
        option loads. ``None`` -- skip -- when a supply slot IS configured but
        this cycle has no fresh reading, so a dead supply sensor leaves the space
        watch with no input at all: a raw sample there would judge nothing the
        normalised baseline could compare against.
        """
        ctx_config = self._ports.config()
        ctx_params = self._ports.params()
        ctx_state = self._ports.state()
        if dhw_curve or not ctx_params.flow_curve_cop:
            return 1.0, bool(dhw_curve)
        if not ctx_config.heat_pump_supply_temp_entity:
            return 1.0, False
        supply = self.flow_bias.last_supply_c
        if supply is None:
            return None
        return float(self._ports.model().lift_factor(
            float(ctx_state.outdoor_temperature), supply)), cop_law.lift_curve(ctx_params.cop_map)

