"""Active system identification: run an experiment instead of waiting.

Every learner in the integration is passive. Each waits for the house to happen
to do something informative, which is why parameters take weeks to converge and
why the guard thresholds have to be so conservative: normal operation provides
poor excitation, so most observations are ambiguous and get rejected.

Standard practice in process control is to stop waiting and run an experiment.
A deliberate step change gives clean excitation, and the time constant and loss
coefficient fall out in days rather than weeks.

Three constraints shape the design:

**Comfort is a hard constraint on the experiment, not a cost term.** The step
has to be small enough that the occupants do not notice, which directly bounds
how much information can be extracted. That is the trade, and it is not
negotiable — a learning feature that makes the house cold has failed even if
the identification is excellent.

**It must be gated.** Mild outdoor temperature, cheap electricity, night hours,
and explicit user opt-in. Running a step test into a -15 °C evening at peak
tariff would be both expensive and uncomfortable.

**It must be abortable, and must not repeat on a converged house.** Both are
handled here rather than left to the caller.
"""
from __future__ import annotations

import logging
import math
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
from typing import Any, Callable, Sequence, cast

import numpy as np

from .drift import stored_instant, utc_elapsed_seconds
from .const import (
    DEFAULT_OPTIMIZATION_INTERVAL,
    DEFAULT_SLAB_HEAT_TRANSFER,
    DEFAULT_SLAB_THERMAL_MASS,
    EMITTER_RADIATORS,
)
from .draw_range import DrawRange, sweep_rows_at
from . import quiet_windows
from .mixing_valve import is_throttling
from .payload import REASON_SYSTEM_IDENTIFICATION, CurrentAction, SysIdResultView, SysIdView
from .plan_step import PLAN_STEP_MINUTES
from .thermal_model import (
    ThermalModel,
    ThermalParameters,
    ThermalState,
    ceiling_probe_install,
    delivered_heat_kw,
    learner_room_unread,
    planned_draw_runs,
    power_for_heat_kw,
)
from .emitters import (
    BENT_MIN_K, BENT_REPEATS, House, bent, house_emitters, kept_slabs, opened_house, slabs, through_slabs, zone_conductances, zone_heat,
)
from .valve_store import floor_weighted_room
from .zone_groups import with_zone_temperatures, zone_arrays, zone_loss

_LOGGER = logging.getLogger(__name__)

PHASE_IDLE = "idle"
PHASE_ARMED = "armed"
PHASE_SETTLING = "settling"
PHASE_STEP = "step"
PHASE_RELAX = "relax"
PHASE_DONE = "done"
PHASE_ABORTED = "aborted"

#: The comfort allowance a default install gives the experiment, and the
#: reference the confidence scores the achieved excursion against. A DESIGN
#: constant (D7-01): against the configured bound, an install that widens it
#: would score the same experiment lower; against a fixed reference the factor
#: is monotone in the excursion the room made, which identifiability rests on.
DEFAULT_MAX_EXCURSION_C = 0.8

#: How far under the allowance a two-zone step is sized (#1524). The sensor
#: is the light, radiator-fed upper zone and the sizer starts the hidden lower
#: zone and slab at their steady state, so a house a hair off it moves the
#: sensor past a step sized to the bound's edge: a v1 harness night on
#: typical_slab, settled 600 h, peaked 0.8001 K against 0.7999 K predicted.
TWO_ZONE_SIZING_HEADROOM_C = 0.05

#: How far under the allowance every step is sized, for the room sensor's
#: noise (D2-s4-02). The sizer's peak and ``_over_excursion``'s abort were the
#: same bound, so a step sized to the edge left a noiseless peak at it and
#: any reading noise past it: 0.01 degC white noise aborted 11 of 16 light_new
#: nights before a fit ran. 0.15 K is three standard deviations of the
#: 0.05 degC noise the fit is built to tolerate; the abort bound itself is
#: the comfort promise and does not move.
SIZING_NOISE_HEADROOM_C = 0.15

#: The two experiments an arm can run (R10-CEILING-PROBE, #2808). The fit
#: steps a sized heat into the house and identifies it; the ceiling probe
#: commands the configured maximum, so a flow set-point install writes its
#: ceiling and the meter reads the pump's real top into
#: ``draw_range.DrawRange.ceiling``. The probe fits and adopts nothing.
KIND_FIT = "fit"
KIND_PROBE = "ceiling_probe"
#: Days between probes while the store has no learned top, and once it has.
PROBE_DAYS_UNLEARNED = 7.0
PROBE_DAYS_LEARNED = 30.0
#: A probe step shorter than this many cycles meters too few intervals.
PROBE_MIN_CYCLES = 2
PROBE_FLAT_REASON = "a flat price has no cheap hour to probe in"
#: The power-response sweep (R10-DRAW-MAP-EVIDENCE part B): armed only by its
#: own button, it commands up to five levels of the band for one cycle each.
#: The arbiter holds one set-point per level with the power feedback off, so
#: ``draw_range``'s map rows meter the pump's response to a held set-point.
#: It fits and adopts nothing.
KIND_SWEEP = "power_sweep"
#: The levels as fractions of the band, in run order. Low first: the arbiter
#: maps every level on the inlet the sweep starts on and the water warms as
#: it runs, so a low level held late would sit under its own inlet.
SWEEP_FRACTIONS = (0.0, 0.5, 0.25, 1.0, 0.75)
#: A sweep of fewer levels fixes neither the map's level nor its gain.
SWEEP_MIN_LEVELS = 2
#: The ceiling less the floor set-point a sweep needs, K: on a narrower band
#: the levels' set-points round onto each other.
SWEEP_MIN_BAND_K = 8.0
SWEEP_WARM_REASON = "the band between the water and the heating ceiling is too narrow for a sweep"
#: Why a probe or a sweep waits, or ends, at the close of the cheap night hours.
TOO_FEW_HOURS_REASONS = {
    KIND_PROBE: "too few cheap night hours are left for a probe",
    KIND_SWEEP: "too few cheap night hours are left for a sweep",
}
#: How an armed kind is named in the published result.
KIND_LABELS = {KIND_FIT: "fit", KIND_PROBE: "ceiling probe", KIND_SWEEP: "power-response sweep"}
#: One cycle, the length of a sweep level, hours.
CYCLE_HOURS = DEFAULT_OPTIMIZATION_INTERVAL / 60.0


def experiment_interval(configured_min: float, phase: str) -> float:
    """Minutes between updates in ``phase``: the configured ones, or while an experiment runs the longest divisor
    of its 30-minute cycle that is no longer than them, so it never exceeds the configured interval."""
    if phase not in (PHASE_SETTLING, PHASE_STEP, PHASE_RELAX):
        return configured_min
    return max((d for d in (10.0, 15.0, 30.0) if d <= configured_min), default=configured_min)


def _predict_step_excursion(
    baseline: float,
    outdoor: float,
    ua: float,
    capacity: float,
    gains: float,
    step_thermal_kw: float,
    step_hours: float,
    relax_hours: float,
) -> tuple[float, float]:
    """Peak and final |T − baseline| over a first-order step then relax.

    Each phase is one exponential with constant Q, so the extrema are at
    the phase endpoints (heating then cooling is monotonic in each).

    Kept as the one-state control. Production sizing uses
    :func:`_predict_step_excursion_plant` — heat lands in the slab
    (:meth:`ThermalModel.simulate_step`), so this over-predicts the
    room's move and undersizes the experiment (#779).
    """
    if ua <= 1e-9 or capacity <= 1e-9:
        return float("inf"), float("inf")
    tau = capacity / ua

    def _end(temp: float, q: float, hours: float) -> float:
        t_ss = outdoor + (q + gains) / ua
        return float(t_ss + (temp - t_ss) * np.exp(-hours / tau))

    after_step = _end(baseline, step_thermal_kw, step_hours)
    after_relax = _end(after_step, 0.0, relax_hours)
    peak = max(abs(after_step - baseline), abs(after_relax - baseline))
    return peak, abs(after_relax - baseline)


def _sizing_model(
    ua: float,
    capacity: float,
    gains: float,
    slab_thermal_mass: float | None = None,
    slab_heat_transfer: float | None = None,
) -> ThermalModel:
    """Single-zone plant whose UA / room mass / gains match the sizer inputs.

    ``house_heat_loss_scale`` stays 1.0: the caller already folds the
    learned scale into ``ua``. The slab pair is the configured house's own
    (``None`` falls back to the ``ThermalParameters`` defaults): sizing on
    any other slab predicts a different building than the one the step
    heats — the shipped presets carry (0.24, 0.24) to (23.0, 2.0) against
    the defaults (5.0, 0.8), which breached ``max_excursion_c`` on the
    light end (#943). The identified UA remains a room-only lumped figure;
    the sizer does not pretend otherwise. A pair of 0 is a house without a
    slab (:func:`declared_slab`): its heat goes into the room's air.
    """
    if slab_thermal_mass is None:
        slab_thermal_mass = DEFAULT_SLAB_THERMAL_MASS
    if slab_heat_transfer is None:
        slab_heat_transfer = DEFAULT_SLAB_HEAT_TRANSFER
    return ThermalModel(
        ThermalParameters(
            heat_loss_coefficient=ua,
            house_heat_loss_scale=1.0,
            room_thermal_mass=capacity,
            internal_gains=gains,
            slab_thermal_mass=slab_thermal_mass,
            slab_heat_transfer=slab_heat_transfer,
            two_zone_enabled=False,
            lower_floor_emitter=None if slab_thermal_mass else EMITTER_RADIATORS,
        )
    )


def declared_slab(p: ThermalParameters) -> tuple[float, float]:
    """The house's slabs as one: their mass, kWh/K, and what they pass on, kW/K; 0 and 0 without one."""
    held = slabs(p)
    return float(sum(slab.mass for slab in held)), float(sum(slab.transfer for slab in held))


def _zone_heat_loss(plant: ThermalParameters) -> float:
    """The two zones' configured heat loss, the base a two-zone scale multiplies."""
    return float(plant.upper_floor_heat_loss + plant.lower_floor_heat_loss)


def _held_equilibrium(model: ThermalModel, observed: float, outdoor: float) -> tuple[ThermalState, float]:
    """The candidate's steady state and hold heat power (kW), sensor at ``observed``.

    The house held its temperature before the experiment, so the hidden
    stores start where the candidate's own heat balance puts them. One zone:
    a slab sits the hold's offset above the room. Two zones (#1524): the
    sensor is the upper zone, the hold's heat Q splits by
    ``radiator_power_fraction`` between it and the hidden lower zone, each
    through its floor's slab where it has one, and the two zones' balance is linear in (Q, T_lower). Behind a
    throttling valve (R8-P5c) the tank is a hidden store too: wide open, each
    circuit draws its emitter UA times (tank - its zone), so the balance of the
    two zones, the slab and the tank is linear in (Q, T_lower, T_slab, T_tank).
    Zone groups solve the same balance over every group (:func:`_held_groups`).
    """
    p = model.params
    if p.nzone_active:
        return _held_groups(model, observed, outdoor)
    gains = p.internal_gains
    house = house_emitters(p)
    if not p.two_zone_enabled:
        ua = p.heat_loss_coefficient * p.house_heat_loss_scale
        q_hold = ua * (observed - outdoor) - gains
        warm: dict[str, Any] = {
            slab.field: observed + (q_hold - zone_heat(house, [c.share * q_hold for c in house.circuits])[1][0]) / slab.transfer for slab in slabs(p)}
        return ThermalState(
            room_temperature=observed, **warm,
            outdoor_temperature=outdoor,
            upper_floor_temperature=observed,
        ), float(q_hold)
    above, below = floors = house.floors
    k_slab = p.slab_heat_transfer_floored
    area, k_i = p.upper_floor_area_ratio, p.inter_zone_transfer
    u_up = model.effective_heat_loss_coefficient(p.upper_floor_heat_loss)
    u_lo = model.effective_heat_loss_coefficient(p.lower_floor_heat_loss_learned)
    up_rhs = u_up * (observed - outdoor) + k_i * observed - gains * area
    lo_rhs = -u_lo * outdoor - k_i * observed - gains * (1.0 - area)
    if not is_throttling(p.mixing_valve_mode):
        rad = zone_heat(house, [c.share for c in house.circuits])[0][0]
        (q_hold, lower), *_ = np.linalg.lstsq(
            np.array([[rad, k_i], [1.0 - rad, -(u_lo + k_i)]]),
            np.array([up_rhs, lo_rhs]), rcond=None,
        )
        every, beside = zone_heat(house, [c.share * q_hold for c in house.circuits])
        upper_kw, slab = every[0] - beside[0], lower + (every[1] - beside[1]) / k_slab
        tank = ThermalState.buffer_tank_temperature
    else:
        ua, k_b = house.ua, p.buffer_tank_heat_loss_coefficient
        uas = [c.share * ua for c in house.circuits]
        for _ in range(BENT_REPEATS if house.bend else 1):  # a bent circuit's at the last answer
            (_, a_f), (_, a_l) = zone_heat(house, uas)  # the lower floor's circuits: all, and those into its air beside a slab
            a_r, a_f = through_slabs(house, uas)[0], a_f - a_l
            (q_hold, lower, slab, tank), *_ = np.linalg.lstsq(
                np.array([
                    [0.0, k_i, 0.0, a_r],
                    *([[0.0, -(u_lo + k_i + k_slab + a_l), k_slab, a_l], [0.0, k_slab, -(a_f + k_slab), a_f]] if below is not None else
                      [[0.0, -(u_lo + k_i), -a_f, a_f], [0.0, 1.0, -1.0, 0.0]]),  # the lower circuits heat the air itself
                    [1.0, a_l, a_f, -(a_r + a_l + a_f + k_b)],
                ]),
                np.array([up_rhs + a_r * observed, lo_rhs, 0.0, -a_r * observed - p.buffer_room_temp * k_b]),
                rcond=None,
            )
            uas = [bent(c.share * ua, max(tank - (lower if c.zone else observed), BENT_MIN_K), c.bend) for c in house.circuits]
        upper_kw = (a_r - zone_heat(house, uas)[1][0]) * (tank - observed)
    slab_c, upper_slab = kept_slabs(
        floors, (observed if above is None else float(observed + upper_kw / above.transfer), float(slab)), float(slab))
    return ThermalState(
        room_temperature=floor_weighted_room(observed, lower, area),
        slab_temperature=slab_c,
        upper_slab_temperature=upper_slab,
        outdoor_temperature=outdoor,
        upper_floor_temperature=observed,
        lower_floor_temperature=float(lower),
        buffer_tank_temperature=float(tank),
    ), float(q_hold)


def _held_groups(model: ThermalModel, observed: float, outdoor: float) -> tuple[ThermalState, float]:
    """:func:`_held_equilibrium` of zone groups, the first one's thermometer at ``observed``.

    A slab passes on what its emitter gives it, so each group's air takes
    ``share * Q``, or behind a wide-open valve ``draw * (tank - air)``. The groups'
    air is then linear in one figure, ``Q`` or the tank, which ``observed`` fixes.
    """
    p, zones = model.params, zone_arrays(model.params.zone_groups)
    loss = zone_loss(model, [0.0], [0.0])[0]
    free = loss * outdoor + p.internal_gains * zones.area_share
    balance = np.diag(loss + zones.conductance.sum(axis=1)) - zones.conductance
    valved = is_throttling(p.mixing_valve_mode)
    gives = zones.emitter_share
    if valved:
        ua = np.array(zone_conductances(p))
        gives = ua / (1.0 + np.divide(ua, zones.k_slab, out=np.zeros_like(ua), where=zones.is_slab))
        balance = balance + np.diag(gives)
    rest, per_unit = np.linalg.solve(balance, np.stack([free, gives], axis=1)).T
    driver = (observed - rest[0]) / per_unit[0]
    air = rest + per_unit * driver
    heat = gives * (driver - air) if valved else gives * driver
    slab = air + np.divide(heat, zones.k_slab, out=np.zeros_like(air), where=zones.is_slab)
    tank = driver if valved else ThermalState.buffer_tank_temperature
    stood = p.buffer_tank_heat_loss_coefficient * (driver - p.buffer_room_temp) if valved else 0.0
    state = ThermalState(outdoor_temperature=outdoor, buffer_tank_temperature=float(tank))
    return with_zone_temperatures(p, state, air, slab), float(heat.sum() + stood)


def _held_state(model: ThermalModel, observed: float, outdoor: float) -> ThermalState:
    """The candidate's steady state under constant heat, its sensor at ``observed``."""
    return _held_equilibrium(model, observed, outdoor)[0]


#: The published refusal of a two-zone step behind a regulating valve (R8-P5c).
VALVE_REGULATES_REASON = (
    "the mixing valve holds the flow at its curve, so a step charges the "
    "buffer tank and the room sensor cannot see it"
)


def _valve_regulates(
    plant: ThermalParameters | None, observed: float, outdoor: float
) -> bool:
    """Whether a throttling valve sits at its curve at the held state.

    Wide open, the tank is the flow and :func:`_held_state` solves it from the
    sensor. At the curve the valve mixes the flow down to the set-point, so the
    room reads the same at every tank charge above it (the v1 barrier drive's
    heavy_old, valve target 21 C: tanks of 36.45 and 25.65 C read alike) and a
    step only charges the tank: the solve lands on the curve to rounding.
    """
    if plant is None or not is_throttling(plant.mixing_valve_mode):
        return False
    model = ThermalModel(plant)
    flow = model.flow_target_for_indoor(
        plant.mixing_valve_target or plant.comfort_ceiling, outdoor
    )
    return _held_state(model, observed, outdoor).buffer_tank_temperature >= flow - 0.01


def _valve_drive(
    model: ThermalModel, state: ThermalState, q: float, outdoor: float, dt: float,
    measured: bool = False, house: House | None = None,
) -> ThermalState:
    """One step of recorded thermal power ``q`` into the candidate plant.

    ``q`` is what the draw delivers at the coordinator's ``compute_cop(outdoor)``.
    Behind a throttling valve the pump charges the tank, whose temperature is
    the flow and costs COP, so ``q`` is turned back into electrical power and
    the plant prices the lift itself (#1524). A ``measured`` ``q`` is the
    pump's metered heat, which already carries the lift: it charges the tank
    as it is.
    """
    if not is_throttling(model.params.mixing_valve_mode):
        return model.simulate_step(
            state, electrical_power=0.0, outdoor_temp=outdoor, dt_hours=dt,
            external_heat_kw=q, house=house,
        )
    return model.simulate_step(
        state, electrical_power=power_for_heat_kw(model.params, model.compute_cop(outdoor), q),
        outdoor_temp=outdoor, dt_hours=dt, measured_heat_kw=q if measured else None, house=house,
    )


def _predict_step_excursion_plant(
    plant: HousePlant,
    baseline: float,
    outdoor: float,
    step_thermal_kw: float,
    step_hours: float,
    relax_hours: float,
    dt_hours: float = 0.25,
    model: ThermalModel | None = None,
) -> tuple[float, float]:
    """Peak and final |T − baseline| on the two-state plant the model simulates.

    ``plant`` is the configured :class:`HousePlant`: its ``ua``, ``capacity``
    and ``gains`` are required (a caller passes them concretely), the slab
    pair may be ``None``. Heat enters the slab. The room moves only through
    ``slab_heat_transfer``. The one-state exponential treats the same Q as
    landing in the room, so it cannot size this experiment (#779). The
    excursion is the sensor's, ``upper_floor_temperature``, which is the
    room on one zone (#1524), and of zone groups the hottest one's.
    """
    ua = plant.ua
    capacity = plant.capacity
    gains = plant.gains
    slab_thermal_mass = plant.slab_mass
    slab_heat_transfer = plant.slab_transfer
    if (ua is None or capacity is None or gains is None
            or ua <= 1e-9 or capacity <= 1e-9):
        # gains None was unrepresentable before the record (the sizer took it
        # required); a house with no gains is degenerate in the same direction
        # as one with no loss or mass.
        return float("inf"), float("inf")
    if model is None:
        model = _sizing_model(
            ua, capacity, gains, slab_thermal_mass, slab_heat_transfer
        )
    house, state = opened_house(model.params, _held_state(model, baseline, outdoor))
    held = state.zone_temperatures or (baseline,)

    def off() -> float:
        return max(abs(now - was) for now, was in zip(state.zone_temperatures or (state.upper_floor_temperature,), held))

    peak = 0.0
    for q, remaining in ((step_thermal_kw, step_hours), (0.0, relax_hours)):
        while remaining > 1e-12:
            dt = min(dt_hours, remaining)
            state = _valve_drive(model, state, q, outdoor, dt, house=house)
            peak = max(peak, off())
            remaining -= dt
    return peak, off()


@dataclass(frozen=True)
class HousePlant:
    """The configured house the identification sizes its experiment on.

    The five figures are the coordinator's thermal parameters, the learned
    heat-loss scale already folded into ``ua`` (#943). ``None`` mass and
    transfer size on the ``ThermalParameters`` defaults instead of on the
    house it heats. The five used to travel as five positional scalars
    through ``step`` and the sizer (#1776).
    """

    ua: float | None = None
    capacity: float | None = None
    gains: float | None = None
    slab_mass: float | None = None
    slab_transfer: float | None = None
    #: The parameters whose band and derate set what a draw delivers (#4706);
    #: ``None`` (a caller with no pump model): the bare product.
    pump: ThermalParameters | None = field(default=None, compare=False)

    def delivered_heat(self, cop: float, power_kw: float) -> float:
        """The heat, kW, ``power_kw`` delivers at ``cop`` (``delivered_heat_kw``)."""
        return cop * power_kw if self.pump is None else float(delivered_heat_kw(self.pump, cop, power_kw))

    def power_for_heat(self, cop: float, heat_kw: float) -> float:
        """The draw that delivers ``heat_kw``: the inverse of :meth:`delivered_heat`."""
        return heat_kw / cop if self.pump is None else power_for_heat_kw(self.pump, cop, heat_kw)

    @classmethod
    def of_params(cls, p: ThermalParameters) -> "HousePlant":
        """The coordinator's configured plant: the learned heat-loss scale
        folded into ``ua``, and the slab pair the sizing needs (#943). One
        construction, so the wiring cannot drop a field.

        On two zones the house is the zones (R10-TWO-ZONE-HHL): ``ua`` is
        their loss as the dynamics use it (``house_heat_loss_base``) and
        ``capacity`` their mass, as :meth:`SystemIdentification.arm` seeds the
        fit -- the whole-house figures are a single-zone model's, which a
        two-zone install neither runs nor is offered."""
        two_zone = p.two_zone_enabled
        if p.several_zones and p.nzone_active:
            mass = sum(g.thermal_mass_kwh_per_k for g in p.zone_groups)
        else:
            mass = p.upper_floor_thermal_mass + p.lower_floor_thermal_mass if two_zone else p.room_thermal_mass
        slab_mass, slab_transfer = declared_slab(p)
        return cls(
            ua=p.house_heat_loss_base * p.house_heat_loss_scale,
            capacity=mass,
            gains=p.internal_gains,
            slab_mass=slab_mass,
            slab_transfer=slab_transfer,
            pump=p,
        )


@dataclass
class SysIdConfig:
    """Gating conditions and step size; the on/off switch is ``arm``'s argument (ADR-003)."""

    #: Outdoor temperature band in which a step is both safe and informative.
    #: Too cold and the step risks comfort; too mild and ΔT is too small for
    #: the loss coefficient to be identifiable.
    min_outdoor_temp: float = -5.0
    max_outdoor_temp: float = 10.0
    #: Only run when the price is in the cheapest fraction of the horizon.
    max_price_percentile: float = 30.0
    #: Night window, when nobody is moving between rooms opening doors.
    start_hour: int = 23
    end_hour: int = 5
    #: How far the room is allowed to drift during the step, in °C. This is the
    #: comfort constraint, and it is what bounds the achievable accuracy.
    max_excursion_c: float = DEFAULT_MAX_EXCURSION_C
    #: Duration of each phase in hours.
    settle_hours: float = 1.0
    step_hours: float = 2.0
    relax_hours: float = 2.0
    #: Prior for the intercept, from the configuration: the comfort-bounded
    #: excursion (max_excursion_c) keeps the ΔT column nearly constant, so
    #: the intercept is weakly identified from data alone and pure least
    #: squares either rejects noisy nights wholesale or adopts a
    #: selection-biased UA. The fit ridges the intercept toward
    #: gains_prior_kw / thermal_mass_prior instead of toward nothing.
    gains_prior_kw: float = 0.3
    thermal_mass_prior: float = 10.0
    #: Prior width for the room sensor's own drift, °C/h. The drift column
    #: is identifiable from a clean window and hopeless from a short noisy
    #: one, so it gets the same treatment as the intercept: one
    #: pseudo-observation at ZERO, weighed against the data's own residual
    #: scatter. A clean night reports the drift it can see; a 0.10 °C-noise
    #: night at the 30-minute cadence has seven rows and no business
    #: inventing one, and shrinks back to the undrifted fit. 0.02 °C/h is
    #: 0.08 °C over the whole window, a tenth of the comfort allowance --
    #: measured against the alternatives (0.05, 0.1, 0.2) it holds the
    #: completion rate the release already had while more than halving the
    #: adopted UA error at every noise level.
    sensor_drift_prior_c_per_h: float = 0.02
    #: Do not repeat on a house that has already converged.
    min_days_between_runs: float = 30.0
    converged_samples: int = 200


@dataclass
class SysIdSample:
    """One observation during an experiment.

    ``power_kw`` is *thermal* output, not electrical draw. The fit below
    regresses the room's energy balance, in which the input is heat delivered
    into the building; using electrical draw instead would scale both
    identified parameters by the COP, and the error would look entirely
    plausible because the ratio between them — the time constant — stays
    correct.

    A step sample books the heat COMMANDED for the interval that begins at
    ``when`` -- the override the same ``step`` call returns governs it -- not
    a metered draw: the meter's reading of that interval closes it a cycle
    later, and reaches ``draw_range.fold`` (R10-CEILING-PROBE item 10).
    ``measured`` marks a ``power_kw`` overwritten by the pump's measured heat
    of that interval (``SystemIdentification.step``'s ``measured_heat_kw``).
    """

    when: datetime
    room_temp: float
    outdoor_temp: float
    power_kw: float
    phase: str
    measured: bool = False


@dataclass
class SysIdResult:
    """What an experiment identified."""

    completed: bool = False
    #: Time constant of the room, hours.
    time_constant_hours: float | None = None
    #: Heat loss coefficient, kW/°C, on the CONFIGURED zone total the learned
    #: scale multiplies -- the base :func:`_zone_heat_loss` defines, which a
    #: two-zone fit's scale divides into and :func:`adoption_decision` divides
    #: by. NOT the model's effective UA: ``lower_floor_heat_loss_learned``
    #: carries the learned lower-floor split too, so a two-zone house whose
    #: split has left 1 reads BELOW the effective UA its own dynamics use. The
    #: effective figure has its own published surface,
    #: ``house_heat_loss_effective``.
    heat_loss_kw_per_c: float | None = None
    #: Effective thermal capacity, kWh/°C.
    thermal_mass_kwh_per_c: float | None = None
    #: Constant free heat during the experiment (occupancy, appliances,
    #: residual solar), kW. ``None`` when the fit had to run without the
    #: intercept column that identifies it.
    internal_gains_kw: float | None = None
    #: Linear drift of the ROOM SENSOR over the experiment, °C/h, estimated
    #: as a nuisance parameter alongside the house. ``None`` when the fit had
    #: to run without the column that identifies it. A sensor ageing at
    #: 0.10 °C/h is invisible to any noise statistic built on second
    #: differences — a straight line has none — and lands squarely in UA.
    sensor_drift_c_per_h: float | None = None
    #: 0-1; how much the result should be trusted as a prior.
    confidence: float = 0.0
    #: The slab-room fast mode's time constant, hours, from the FITTED room
    #: capacity against the CONFIG slab pair; ``None`` on every one-state
    #: result. Diagnostic: no window separates C_s from k_s (#942), so the
    #: pair is never adopted (#996).
    slab_mode_tau_hours: float | None = None
    #: 95 % profile-likelihood half-width of log UA, the interval the
    #: adoption gate bounds (#1410, supersedes the #942 residual-scatter
    #: precondition). ``None`` when the fit could not place an interval on
    #: UA (a refused fit, or a one-state result whose covariance did not
    #: invert). A wide value means the window cannot pin UA however clean
    #: its residual looks. Not serialized into ``as_dict``: it is an
    #: internal quantity the coordinator reads to decide adoption, not a
    #: published surface (like ``sensor_drift_c_per_h``).
    ua_profile_halfwidth: float | None = None
    #: 95 % half-width of log UA contributed by the intercept prior's OWN
    #: stated width — the term the profile interval above cannot see, because
    #: it holds ``prior_g`` fixed and counts the ridge as data (round-7 D7-01,
    #: #1459: a prior-dominated fit reads as tight). The gate bounds
    #: :func:`slab_ua_adoption_halfwidth` of the two. ``None`` on every
    #: one-state result, whose ridge is data-scaled. Not serialized, like
    #: ``ua_profile_halfwidth``.
    ua_prior_halfwidth: float | None = None
    #: 95 % half-width of log UA contributed by the slab pair the fit is
    #: told (R9-P5): how far one ``SLAB_PAIR_PRIOR_LOG_SD`` of either member
    #: moves the answer. ``None`` on every one-state result. Not serialized.
    ua_told_halfwidth: float | None = None
    #: :func:`_reading_noise_attenuation` (D2-s3-10); ``None`` one-state. Not serialized.
    ua_noise_halfwidth: float | None = None
    #: Every heating sample the fit read was the pump's measured heat, not a
    #: draw times the model's COP. Not serialized.
    heat_metered: bool = False
    reason: str = ""

    def as_dict(self) -> SysIdResultView:
        return {
            "completed": self.completed,
            "time_constant_hours": (
                round(self.time_constant_hours, 2)
                if self.time_constant_hours is not None
                else None
            ),
            "heat_loss_kw_per_c": (
                round(self.heat_loss_kw_per_c, 4)
                if self.heat_loss_kw_per_c is not None
                else None
            ),
            "thermal_mass_kwh_per_c": (
                round(self.thermal_mass_kwh_per_c, 2)
                if self.thermal_mass_kwh_per_c is not None
                else None
            ),
            "internal_gains_kw": (
                round(self.internal_gains_kw, 3)
                if self.internal_gains_kw is not None
                else None
            ),
            "confidence": round(self.confidence, 2),
            "slab_mode_tau_hours": (
                round(self.slab_mode_tau_hours, 4)
                if self.slab_mode_tau_hours is not None
                else None
            ),
            "reason": self.reason,
        }


#: How many time constants of the slab-room fast mode the protocol's own
#: SHORTEST phase must hold before the plant looks single-state to the fit
#: (3 tau is the conventional 95 % settling band). A DESIGN constant, like
#: DEFAULT_MAX_EXCURSION_C: it prices the model class, not a tuning knob.
FAST_MODE_SETTLE_TAUS = 3.0

#: Intercept ridge width for the two-state slab fit, kW (one pseudo-observation
#: ``(G - gains_prior_kw) / width``); UA bias p5/p95 -6.7/+4.2 % vs -91/+112 % unridged.
SLAB_INTERCEPT_PRIOR_SD_KW = 0.1

#: 95 % profile-likelihood log-UA half-width bar (log(1.10) = +/-10 %) above which
#: a fitted heat-loss coefficient is refused by name instead of adopted (#1410).
UA_ADOPTION_HALFWIDTH_BAR = float(np.log(1.10))

#: Weight of :func:`_reading_noise_attenuation` in the adoption interval: a half
#: still admitted biased fits on 0.1 degC quantised readings (D2-s3-10).
READING_NOISE_WEIGHT = 1.0

#: One-sigma log width on the declared slab pair ``(C_s, k_s)`` (#1655).
#: 0.10 keeps 28 of 32 adopting single-zone nights (0.15 keeps 10; 0.25 keeps 3).
SLAB_PAIR_PRIOR_LOG_SD = 0.1
#: One-sigma log width on told COP for unmeasured samples only (#4564); 0.010 (~2 % at 95 %) keeps 6 of 8 derived presets live.
COP_PRIOR_LOG_SD = 0.010
#: One-sigma offset (K) on the told outdoor reading (#4564); 0.15 K (~0.3 K at 95 %) widens on mild nights.
OUTDOOR_BIAS_PRIOR_SD_K = 0.15

#: The 95 % critical value for a one-degree-of-freedom profile-likelihood
#: interval (chi-square), the threshold the interval's cost must stay under.
_PROFILE_CHI2_95 = 3.8414588

#: The 95 % two-sided normal quantile, the linear-model half-width scale
#: (the one-state regression's profile interval coincides with the
#: linearized one).
_Z_975 = 1.959963984540054


def slab_mode_tau_fast(c_r: float, c_s: float, k_s: float) -> float:
    """The slab-room fast mode's time constant, hours.

    One expression for the quantity the #991 gate, the two-state fit's
    published result and the tests all consume: the gate computes it from
    the CONFIG plant at arm time, the fitted arm re-derives it from the
    FITTED room capacity against the config slab pair. Zero when the
    constants are unset — the gate refuses that plant separately.
    """
    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):
        return 0.0
    return c_r * c_s / ((c_r + c_s) * k_s)


def slab_mode_identifiability(params: ThermalParameters) -> tuple[bool, str]:
    """Whether the experiment's own fit can identify this plant (#942, #1329).

    The declared-plant experiment is fitted in the TWO-STATE slab form
    (:meth:`SystemIdentification.identify_slab`): the fit TRUSTS the config
    ``(C_s, k_s)`` pair and rolls the production two-state model over the
    recorded thermal power, so a slab-room fast mode slower than the
    protocol's shortest phase is MODELLED rather than required to settle.
    The one-state regression's predicate (``FAST_MODE_SETTLE_TAUS``) is not
    this gate's requirement (#1329): it gates the cadence-gap fallback
    instead (:func:`slab_mode_one_state_identifiability`).

    What remains at arm time is the two-state rollout's own precondition:
    the configured ``(C_s, k_s)`` pair of each slab must be non-degenerate, or the fit
    has no seed and falls back to the one-state program. A house without a slab
    needs none: the same rollout then puts the heat into the room's air, one state. Whether UA is
    identifiable from the window is decided by the fit's own named guards
    at fit time, not predicted from config.
    """
    c_r = float(params.room_thermal_mass)
    # 1e-6 is the floor a slab's transfer is read with: at it, none was configured.
    if not (c_r > 1e-9 and all(slab.mass > 1e-9 and slab.transfer > 1e-6 for slab in slabs(params))):
        return False, ArmCause("slab_unconfigured")
    return True, "ok"


def slab_mode_one_state_identifiability(
    c_r: float, c_s: float, k_s: float, config: SysIdConfig
) -> tuple[bool, str]:
    """Whether the ONE-STATE regression can read this plant (#991/#942).

    Its one consumer is :meth:`SystemIdentification.identify_slab`'s
    cadence-gap fallback, which reroutes to the one-state regression.

    The plant the optimizer simulates is two-state: heat lands in the slab
    and the room sees only ``k_s·(T_s − T_r)``. ``identify()`` fits ONE
    state to it, which is honest exactly when the slab-room fast mode is
    quick against the protocol's own phases. The fit pools settle, step and
    relax rows, and every phase boundary re-excites the fast mode, so a
    mode that cannot settle within the SHORTEST phase is still visibly
    two-state everywhere the fit looks — the relax rows carry slab
    discharge that a one-state model can only explain with a negative UA,
    which is what the sign guards refuse. Every shipped preset's tau_fast =
    C_r·C_s/((C_r+C_s)·k_s) is 0.9–3.7 h against a 1 h shortest phase, so
    this refuses them all, rightly for the ONE-STATE fit.
    """
    window = config.settle_hours + config.step_hours + config.relax_hours
    settle_band = min(config.settle_hours, config.step_hours, config.relax_hours)
    if c_s == k_s == 0.0 < c_r and settle_band > 1e-9:
        return True, "ok"  # no slab (:func:`declared_slab`): the house is the one state
    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:
        return False, (
            "slab constants not configured; the one-state fit cannot be "
            "interpreted on this plant"
        )
    tau_fast = slab_mode_tau_fast(c_r, c_s, k_s)
    if FAST_MODE_SETTLE_TAUS * tau_fast <= settle_band:
        return True, "ok"
    return False, (
        "slab mode too slow for the excitation window: tau_fast="
        f"{tau_fast:.2f} h needs {FAST_MODE_SETTLE_TAUS * tau_fast:.1f} h to "
        f"settle, but the shortest phase of the {window:.1f} h window is "
        f"{settle_band:.1f} h"
    )


#: The candidate rollout's own integration step, hours, independent of the
#: sample cadence (R9 D7-s2-01, #1672). One explicit-Euler step per 30-min
#: sample is a different plant from the continuous house the room sensor
#: reads: on a noise-free, parameter-exact continuous house it fitted UA
#: 12-25 % low and adopted on 0 of 3 presets. Measured with the D7-s2-01
#: harness at 30 / 15 / 5 / 2 / 1 min: the 5-min step leaves the fitted
#: UA within 1.2 % of a continuous house's, at twice the 30-min cost. A
#: DESIGN constant: it prices the model class, not a tuning knob.
SYSID_ROLLOUT_STEP_HOURS = 1.0 / 12.0


def _candidate_model(
    ua: float,
    room_cap: float,
    gains: float,
    slab_mass: float,
    slab_transfer: float,
    two_zone: ThermalParameters | None,
) -> ThermalModel:
    """The candidate plant :func:`_simulate_slab_path` rolls (see there)."""
    if two_zone is None:
        params = ThermalParameters(
            heat_loss_coefficient=ua,
            house_heat_loss_scale=1.0,
            room_thermal_mass=room_cap,
            internal_gains=gains,
            slab_thermal_mass=slab_mass,
            slab_heat_transfer=slab_transfer,
            two_zone_enabled=False,
            lower_floor_emitter=None if slab_mass else EMITTER_RADIATORS,
            wind_sensitivity=0.0,
        )
    else:
        zones = two_zone.upper_floor_thermal_mass + two_zone.lower_floor_thermal_mass
        params = replace(
            two_zone,
            house_heat_loss_scale=ua / _zone_heat_loss(two_zone),
            upper_floor_thermal_mass=two_zone.upper_floor_thermal_mass * room_cap / zones,
            lower_floor_thermal_mass=two_zone.lower_floor_thermal_mass * room_cap / zones,
            internal_gains=gains,
        )
    return ThermalModel(params)


def _simulate_slab_path(
    ua: float,
    room_cap: float,
    gains: float,
    slab_pair: tuple[float, float],
    first_room_c: float,
    outdoor_c: np.ndarray,
    thermal_kw: np.ndarray,
    dt_hours: np.ndarray,
    two_zone: ThermalParameters | None = None,
    measured: np.ndarray | None = None,
) -> np.ndarray:
    """Roll a candidate two-state plant over the recorded thermal power.

    The candidate is the production ``ThermalModel`` itself — the same
    object the optimizer simulates — with UA, room capacity and free heat
    free and the slab pair trusted from configuration. The hidden stores
    start at the candidate's own steady state (:func:`_held_state`: the
    house held temperature before the experiment), and the sensor starts at
    the first recorded reading. Returns the predicted sensor series, one
    entry per recorded sample.

    ``two_zone`` is the declared two-zone plant (#1524): the candidate is
    then that plant with its zones' heat loss scaled to total ``ua`` and
    their masses to total ``room_cap``, observed through the upper zone the
    coordinator's indoor reading is, with the lower zone hidden. ``measured``
    flags the entries of ``thermal_kw`` that are metered heat (:func:`_valve_drive`).
    """
    model = _candidate_model(ua, room_cap, gains, *slab_pair, two_zone)
    house, state = opened_house(model.params, _held_state(model, first_room_c, float(outdoor_c[0])))
    rooms = [state.upper_floor_temperature]
    flags = np.zeros(len(thermal_kw), dtype=bool) if measured is None else measured
    for q, out, dt, flag in zip(thermal_kw, outdoor_c, dt_hours, flags):
        n_sub = max(1, int(np.ceil(float(dt) / SYSID_ROLLOUT_STEP_HOURS - 1e-9)))
        for _ in range(n_sub):
            state = _valve_drive(model, state, float(q), float(out), float(dt) / n_sub, bool(flag), house)
        rooms.append(state.upper_floor_temperature)
    return np.asarray(rooms)


#: The loose band the two-state solver projects its LOG parameters into. The
#: adoption guards (:func:`_slab_refusal`) are far tighter -- UA in [0.01, 5.0],
#: tau in [0.1, 200] -- so this band only stops the *divergence* the audit
#: measured (R6 D7-03 #1396/#1397): a candidate whose log-UA walks outward
#: makes ``np.exp`` overflow to +inf (an OverflowError inside
#: ``ThermalModel._substeps_and_loss``' ``int(np.ceil(...))``) or, staying
#: finite at ~1e19 kW/K, drives the rollout's substep count to ~2.6e17 and
#: hangs the event loop. ``exp`` over this band is finite and keeps the worst
#: substep count bounded (the loose bound is ~4-5 decades outside the seed on
#: each side, so a legitimate fit never touches it).
SLAB_LOG_UA_LO = float(np.log(1e-4))
SLAB_LOG_UA_HI = float(np.log(1e2))
SLAB_LOG_ROOM_CAP_LO = float(np.log(1e-3))
SLAB_LOG_ROOM_CAP_HI = float(np.log(1e3))


def _fdjac(residual: Callable[[np.ndarray], np.ndarray], x: np.ndarray, value: np.ndarray) -> np.ndarray:
    """Forward-difference Jacobian of ``residual`` at ``x`` (whose value is ``value``).

    Step ``1e-6 * max(|x_i|, 1)`` per parameter: the one spelling the solver
    and the profile interval share (ADR-001).
    """
    jac = np.empty((value.size, x.size))
    for i in range(x.size):
        step = 1e-6 * max(abs(float(x[i])), 1.0)
        bumped = np.asarray(x, dtype=float).copy()
        bumped[i] += step
        jac[:, i] = (residual(bumped) - value) / step
    return jac


def _lm_solve(
    residual: Callable[[np.ndarray], np.ndarray],
    x0: np.ndarray,
    max_iter: int = 60,
    clip: tuple[int, float, float] | None = (2, -5.0, 10.0),
) -> tuple[np.ndarray, float]:
    """Levenberg–Marquardt on a least-squares residual, in plain numpy.

    The integration runs on Home Assistant installs that do not ship
    scipy, so the two-state fit solves its own small (three-parameter)
    problem: forward-difference Jacobian, diagonal Marquardt damping,
    projection of each parameter into its loose band. Returns the
    best point found and its cost; convergence quality is pinned by the
    ensemble test, not by this function's iteration count. ``clip`` is
    ``(index, lo, hi)`` for a single bounded parameter, or ``None`` to
    leave every parameter unconstrained (the profiled sub-problem).
    """
    x = np.asarray(x0, dtype=float).copy()
    value = residual(x)
    cost = float(value @ value)
    damping = 1e-2
    for _ in range(max_iter):
        jac = _fdjac(residual, x, value)
        gram = jac.T @ jac
        gradient = jac.T @ value
        accepted = False
        for _attempt in range(10):
            try:
                delta = np.linalg.solve(
                    gram + damping * np.diag(np.diag(gram) + 1e-12), -gradient
                )
            except np.linalg.LinAlgError:
                damping *= 10.0
                continue
            candidate = x + delta
            # D7-03 (#1396/#1397): the two log parameters get the same loose
            # projection as the linear one, but only in the three-parameter
            # full solve whose layout is [log UA, log C_r, G]. The profiled
            # two-parameter sub-problem is [log C_r, G], where index 0 is not
            # log UA and must not be clipped to the UA band.
            if x.size >= 3:
                candidate[0] = float(np.clip(candidate[0], SLAB_LOG_UA_LO, SLAB_LOG_UA_HI))
                candidate[1] = float(
                    np.clip(candidate[1], SLAB_LOG_ROOM_CAP_LO, SLAB_LOG_ROOM_CAP_HI)
                )
            if clip is not None:
                candidate[clip[0]] = float(
                    np.clip(candidate[clip[0]], clip[1], clip[2])
                )
            next_value = residual(candidate)
            next_cost = float(next_value @ next_value)
            if np.isfinite(next_cost) and next_cost < cost:
                x, value, cost = candidate, next_value, next_cost
                damping = max(damping * 0.3, 1e-12)
                accepted = True
                break
            damping *= 10.0
        if not accepted or float(np.max(np.abs(delta))) < 1e-10:
            break
    return x, cost


def _slab_series(
    usable: list[SysIdSample],
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None:
    """The recorded series the two-state rollout needs, or None.

    ``None`` means fewer than five usable intervals — the one-state fit's
    own floor, so both fits refuse the same starvation.
    """
    rooms = np.asarray([s.room_temp for s in usable], dtype=float)
    outdoors = np.asarray([s.outdoor_temp for s in usable], dtype=float)
    powers = np.asarray([s.power_kw for s in usable], dtype=float)
    measured = np.asarray([s.measured for s in usable], dtype=bool)
    dts = np.asarray(
        [
            utc_elapsed_seconds(b.when, a.when) / 3600.0
            for a, b in zip(usable, usable[1:])
        ],
        dtype=float,
    )
    if len(dts) < 5:
        return None
    return rooms, outdoors, powers, dts, measured


def _slab_refusal(
    ua: float, room_cap: float, gains_kw: float, slab_mass: float
) -> SysIdResult | None:
    """The outcome guards the two-state fit shares with the one-state fit.

    Same bands, same reason strings as :meth:`SystemIdentification.identify`
    — the adoption surface must not move because the model class did.
    Returns the refusal, or ``None`` when the triple is acceptable (with
    the gains CLIPPED into their band, exactly as identify() clips).
    """
    if ua <= 1e-6 or room_cap <= 1e-6:
        return SysIdResult(completed=False, reason="fit gave implausible signs")
    if not (-0.5 <= gains_kw <= 2.0):
        return SysIdResult(
            completed=False, reason="fitted gains outside plausible bounds"
        )
    tau = (room_cap + slab_mass) / ua
    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):
        return SysIdResult(
            completed=False, reason="fitted parameters outside plausible bounds"
        )
    return None


def _r2_confidence(residual: np.ndarray, observed: np.ndarray, samples: int) -> tuple[float, float]:
    """The fit's R² clipped to [0, 1] and tempered by sample count (full at 12), and its residual
    sum of squares: the one confidence base both fits share."""
    ss_res = float(np.sum(np.square(residual)))
    ss_tot = float(np.sum(np.square(observed - np.mean(observed))))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 1e-9 else 0.0
    return float(np.clip(r2, 0.0, 1.0)) * min(1.0, samples / 12.0), ss_res


def _excursion_weight(excursion: float) -> float:
    """Confidence weight for how far the room actually moved: the design
    allowance earns 1.0, and no window drops below 0.3 for being small."""
    return float(np.clip(excursion / DEFAULT_MAX_EXCURSION_C, 0.3, 1.0))


def _snr_weight(series: np.ndarray, noise: float) -> float:
    """Confidence weight for the residual noise against the series' own
    spread (90th minus 10th percentile): SNR >= 4 earns 1.0, SNR <= 1 none."""
    snr = float(np.percentile(series, 90) - np.percentile(series, 10)) / max(noise, 1e-9)
    return float(np.clip((snr - 1.0) / 3.0, 0.0, 1.0))


def _slab_confidence(rooms: np.ndarray, error: np.ndarray) -> float:
    """Confidence for the two-state fit, mirroring identify()'s ingredients.

    R² of the room series, tempered by sample count, by the achieved
    excursion against the design allowance, and by the residual SNR — the
    nonlinear form's stand-in for the one-state noise gate until the wave
    rebuilds that program (a noisy window is discounted, not refused).
    """
    confidence, ss_res = _r2_confidence(error, rooms[1:], len(error))
    confidence *= _excursion_weight(float(np.max(rooms) - np.min(rooms)))
    return confidence * _snr_weight(rooms, float(np.sqrt(ss_res / max(len(error), 1))))


_PathError = Callable[[np.ndarray], np.ndarray]


def _path_error(
    rooms: np.ndarray,
    outdoors: np.ndarray,
    powers: np.ndarray,
    dts: np.ndarray,
    measured: np.ndarray,
    slab_pair: tuple[float, float],
    two_zone: ThermalParameters | None,
) -> _PathError:
    """A candidate ``[log UA, log C_r, G]``'s rollout error on the recorded series.

    The one plant the fit and both interval terms read (#1524).
    """

    def error(x: np.ndarray) -> np.ndarray:
        predicted = _simulate_slab_path(
            float(np.exp(x[0])), float(np.exp(x[1])), float(x[2]),
            slab_pair, float(rooms[0]),
            outdoors[:-1], powers[:-1], dts, two_zone, measured[:-1],
        )
        return np.asarray(predicted[1:] - rooms[1:])

    return error


def _told_path_error(
    series: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray],
    slab_pair: tuple[float, float],
    two_zone: ThermalParameters | None,
) -> Callable[..., _PathError]:
    """:func:`_path_error` with told slab pair ``(m, t)``, unmeasured COP scale, and outdoor offset (R9-P5, #4564)."""
    rooms, outdoors, powers, dts, measured = series

    def told(
        m: float = 1.0,
        t: float = 1.0,
        cop_scale: float = 1.0,
        outdoor_offset: float = 0.0,
    ) -> _PathError:
        scaled_powers = (
            np.where(measured, powers, powers * cop_scale)
            if cop_scale != 1.0
            else powers
        )
        shifted_outdoors = (
            outdoors + outdoor_offset if outdoor_offset != 0.0 else outdoors
        )
        return _path_error(
            rooms, shifted_outdoors, scaled_powers, dts, measured,
            (slab_pair[0] * m, slab_pair[1] * t),
            None if two_zone is None else replace(
                two_zone, slab_thermal_mass=two_zone.slab_thermal_mass * m,
                slab_heat_transfer=two_zone.slab_heat_transfer * t, upper_slab_fit=(m, t),
            ),
        )

    return told


def _ridged(error: _PathError, prior_g: float, width_kw: float) -> _PathError:
    """The fit's residual: the rollout error plus the D2-01 intercept ridge.

    A candidate whose rollout left the finite range reads as a huge finite
    cost instead of poisoning the Jacobian with a NaN, or raising out of the
    fit (R6 D7-03 #1396/#1397). The ridge is ONE pseudo-observation on G,
    weighed against the whole room series through its width ``width_kw``
    (``SLAB_INTERCEPT_PRIOR_SD_KW`` at every caller); deleting the append is
    the mutation the ensemble test flips on. The one spelling of the ridge:
    the fit and every interval the gate reads take it from here.
    """

    def residual(x: np.ndarray) -> np.ndarray:
        e = error(x)
        if not bool(np.all(np.isfinite(e))):
            return np.full(e.size + 1, 1e12, dtype=float)
        return np.append(e, (float(x[2]) - prior_g) / width_kw)

    return residual


def _slab_ua_profile_halfwidth(
    x_hat: np.ndarray, error: _PathError, samples: int, prior_g: float, width_kw: float
) -> float:
    """The two-state fit's UA half-width, as the adoption gate reads it.

    The gate's quantity is the 95 % profile-likelihood interval of log UA,
    resolved by the threshold check at the adoption bar (the rigorous form
    the ruling requires): if the profiled cost at ``x_hat[0] ± bar`` is
    still inside the 95 % threshold, the interval extends beyond the bar and
    this returns ``inf`` (refused by name). Otherwise the interval is inside
    the bar and this returns the linearized (Wald) half-width z_0.975·se --
    the form the ruling accepts as the blend weight, and exact for the
    narrow intervals the gate admits.
    """

    _residual = _ridged(error, prior_g, width_kw)

    def _profiled_cost(t: float) -> float:
        def _inner(y: np.ndarray) -> np.ndarray:
            return _residual(np.array([t, y[0], y[1]]))
        _y, _cost = _lm_solve(
            _inner, np.array([x_hat[1], x_hat[2]]), max_iter=40,
            clip=(1, -5.0, 10.0),
        )
        return _cost

    cost_hat = float(_residual(x_hat) @ _residual(x_hat))
    sigma2 = cost_hat / max(samples - 3, 1)
    threshold = cost_hat + _PROFILE_CHI2_95 * sigma2
    for sign in (1.0, -1.0):
        if _profiled_cost(x_hat[0] + sign * UA_ADOPTION_HALFWIDTH_BAR) <= threshold:
            return float("inf")
    jac = _fdjac(_residual, x_hat, _residual(x_hat))
    cov = np.linalg.inv(jac.T @ jac) * sigma2
    se = float(np.sqrt(max(cov[0, 0], 0.0)))
    return _Z_975 * se


def _one_state_ua_halfwidth(
    solution: np.ndarray,
    gram: np.ndarray,
    col_scale: np.ndarray,
    s_noise: float,
    design: np.ndarray,
) -> float:
    """95 % interval half-width of UA for the one-state (linear) fit.

    UA = beta1 / beta2 with beta1 = UA/C (``solution[0]``) and
    beta2 = 1/C (``solution[1]``). The one-state model is linear, so its
    profile-likelihood interval coincides with the linearized (Wald)
    interval: z_0.975 times the delta-method relative standard error. On
    the main path (``solution`` carries the drift column) the covariance is
    the full normal-equation inverse (ridged and EIV-corrected), unscaled;
    on the two-column fallback it is the plain least-squares inverse of the
    fallback design.
    """
    beta1 = float(solution[0])
    beta2 = float(solution[1])
    if beta2 <= 1e-12:
        return float("inf")
    if solution.shape[0] >= 4:
        cov_s = np.linalg.inv(gram)
        cov = cov_s[:2, :2] * (s_noise ** 2) / np.outer(
            col_scale[:2], col_scale[:2]
        )
    else:
        design2 = design[:, :2]
        cov = np.linalg.inv(design2.T @ design2) * (s_noise ** 2)
    g = np.array([1.0 / beta2, -beta1 / (beta2 ** 2)])
    var_ua = float(g @ cov @ g)
    if not np.isfinite(var_ua) or var_ua < 0.0:
        return float("inf")
    return _Z_975 * float(np.sqrt(var_ua) / abs(beta1 / beta2))


def _slab_ua_prior_halfwidth(
    x_hat: np.ndarray, error: _PathError, prior_g: float, width_kw: float
) -> float:
    """95 % log-UA half-width from shifting ``prior_g`` by ±``width_kw`` (D7-01).

    Local re-solves seeded at ``x_hat`` match the full multi-start refit to six
    decimals at a third of the cost; ``_lm_solve`` projects log UA into finite bounds.
    """

    def _shifted(shifted_prior: float) -> float:
        x, _cost = _lm_solve(
            _ridged(error, shifted_prior, width_kw),
            np.array([float(x_hat[0]), float(x_hat[1]), shifted_prior]),
        )
        return abs(float(x[0]) - float(x_hat[0]))

    return _Z_975 * max(
        _shifted(prior_g + width_kw), _shifted(prior_g - width_kw)
    )


def _slab_ua_told_halfwidth(
    x_hat: np.ndarray, told_error: Callable[..., _PathError], prior_g: float,
    width_kw: float,
) -> float:
    """95 % log-UA half-width from slab pair, unmeasured COP, and outdoor offset (#1655, #4564)."""
    up_s, dn_s = np.exp(SLAB_PAIR_PRIOR_LOG_SD), np.exp(-SLAB_PAIR_PRIOR_LOG_SD)
    up_c, dn_c = np.exp(COP_PRIOR_LOG_SD), np.exp(-COP_PRIOR_LOG_SD)
    axes = (
        ((up_s, 1.0, 1.0, 0.0), (dn_s, 1.0, 1.0, 0.0)),
        ((1.0, up_s, 1.0, 0.0), (1.0, dn_s, 1.0, 0.0)),
        ((1.0, 1.0, up_c, 0.0), (1.0, 1.0, dn_c, 0.0)),
        ((1.0, 1.0, 1.0, OUTDOOR_BIAS_PRIOR_SD_K), (1.0, 1.0, 1.0, -OUTDOOR_BIAS_PRIOR_SD_K)),
    )
    shifts = [
        max(
            abs(float(_lm_solve(_ridged(told_error(*a), prior_g, width_kw), np.asarray(x_hat, float))[0][0]) - float(x_hat[0]))
            for a in scales
        )
        for scales in axes
    ]
    return _Z_975 * math.hypot(*shifts)


def _slab_drift_bias_halfwidth(
    best_x: np.ndarray, path_error: _PathError, dts: np.ndarray, prior_g: float, width_kw: float,
) -> float:
    """``|d log UA|`` from a room-sensor ramp above AR(1)-adjusted 95% F (:data:`_PROFILE_CHI2_95`, #4666)."""
    base_err = path_error(best_x)
    cost3 = float(base_err @ base_err)
    if not np.isfinite(cost3) or cost3 <= 0.0:
        return 0.0
    t_h = np.cumsum(dts)
    def shifted_error(x: np.ndarray) -> np.ndarray:
        return np.asarray(path_error(x[:3]) + x[3] * t_h, float)
    x4, _ = _lm_solve(_ridged(shifted_error, prior_g, width_kw), np.array([*best_x[:3], 0.0], float))
    if not bool(np.all(np.isfinite(x4))):
        return 0.0
    err4 = shifted_error(x4)
    cost4 = float(err4 @ err4)
    if not np.isfinite(cost4):
        return 0.0
    # Smooth discretization residuals (ac1 ~ 0.8-0.87) overstate naive F by (1+rho)/(1-rho); iid noise has rho ~ 0.
    e4c = err4 - float(np.mean(err4))
    rho = float(np.clip(float(e4c[:-1] @ e4c[1:]) / den, 0.0, 0.99)) if e4c.size > 1 and (den := float(e4c @ e4c)) > 0.0 else 0.0
    f_eff = (cost3 - cost4) / max(cost4 / max(int(dts.size) - 4, 1), 1e-18) * (1.0 - rho) / (1.0 + rho)
    return 0.0 if f_eff <= _PROFILE_CHI2_95 else abs(float(x4[0]) - float(best_x[0]))


def _reading_noise_attenuation(rooms: np.ndarray, error: np.ndarray) -> float:
    """The reading noise's attenuation of the fitted UA, a bias in log units (D2-s3-10).

    Reading variance: the residual's, or a quantised sensor's ``d**2 / 12`` (``d``
    the smallest non-zero room step) where larger, over the room series' variance.
    """
    steps = np.abs(np.diff(rooms))
    steps = steps[steps > 0.0]
    quantum_var = float(steps.min()) ** 2 / 12.0 if steps.size else 0.0
    read_var = max(float(np.var(error)), quantum_var)
    spread = float(np.var(rooms))
    return READING_NOISE_WEIGHT * read_var / spread if spread > 0.0 else float("inf")


def slab_ua_adoption_halfwidth(
    profile_halfwidth: float | None,
    prior_halfwidth: float | None,
    told_halfwidth: float | None = None,
    noise_halfwidth: float | None = None,
) -> float | None:
    """The single interval the #1410 adoption gate bounds (D7-01).

    Two sources, combined in quadrature because each is a standard error of
    the same parameter: the fit's own profile-likelihood width
    (:func:`_slab_ua_profile_halfwidth`) and the intercept prior's
    (:func:`_slab_ua_prior_halfwidth`). The gate refuses above
    ``UA_ADOPTION_HALFWIDTH_BAR`` and blends by ``1 − hw / bar``, so a fit
    whose UA is partly the prior's is discounted in proportion -- which is
    what the prior-dominated fits the round-7 audit measured never were.
    The reading noise's attenuation (D2-s3-10) is a bias, so it adds instead.

    A ``None`` profile stays ``None`` (a refused fit, or a result whose
    covariance did not invert) and the gate refuses it, as before. A ``None``
    prior term means the fit published none, which is every ONE-STATE result:
    the linear program's ridge is data-scaled (``prior_rel = s_noise /
    prior_sd``), so it carries no fixed prior for this term to price, and the
    profile form is what the gate reads there exactly as before.
    """
    if profile_halfwidth is None:
        return None
    if prior_halfwidth is None:
        return profile_halfwidth
    spread = float(np.hypot(np.hypot(profile_halfwidth, prior_halfwidth), told_halfwidth or 0.0))
    return spread + (noise_halfwidth or 0.0)


def _declared_night_halfwidth(
    cfg: SysIdConfig,
    slab_prior: tuple[float, float],
    slab_pair: tuple[float, float],
    two_zone: ThermalParameters | None,
    night: tuple[float, float, float],
    settle_rows: int,
    step_kw: float,
) -> float:
    """The gate's interval on the declared plant's own noise-free night.

    ``night`` is ``(baseline, outdoor, dt)``. The declared plant is held at
    its own steady-state hold power for the settle rows already recorded, then
    takes the sized step and relaxes, read at the recorded cadence; the fit's
    exact point is where the gate's told-quantity terms are read (see
    :meth:`SystemIdentification._unadoptable`).
    """
    baseline, outdoor, dt = night
    n_step, n_relax = (int(np.ceil(h / dt - 1e-9)) for h in (cfg.step_hours, cfg.relax_hours))
    (ua0, cr0), g = slab_prior, cfg.gains_prior_kw
    # Solve steady-state hold from the declared plant balance (#4699): a slab
    # plant's room sensor does not move in one 5-min rollout step.
    model = _candidate_model(ua0, cr0, g, *slab_pair, two_zone)
    _held, q_hold = _held_equilibrium(model, baseline, outdoor)
    hold = max(q_hold, 0.0)
    powers = np.array([hold] * settle_rows + [step_kw] * n_step + [0.0] * n_relax)
    outdoors, dts = np.full(powers.size + 1, outdoor), np.full(powers.size, dt)
    rooms = _simulate_slab_path(
        ua0, cr0, g, slab_pair, baseline, outdoors[:-1], powers, dts, two_zone
    )
    told = _told_path_error(
        (rooms, outdoors, np.append(powers, 0.0), dts, np.zeros(powers.size + 1, dtype=bool)), slab_pair, two_zone)
    x0 = np.array([np.log(max(ua0, 1e-3)), np.log(max(cr0, 1e-2)), g])
    w = SLAB_INTERCEPT_PRIOR_SD_KW
    return float(np.hypot(
        _slab_ua_prior_halfwidth(x0, told(1.0, 1.0), g, w), _slab_ua_told_halfwidth(x0, told, g, w)
    ))


@dataclass(frozen=True)
class AdoptionDecision:
    """What :func:`adoption_decision` rules for one finished experiment."""

    admit: bool
    #: The blend weight the adopted scale enters with; 0.0 on a refusal.
    weight: float
    #: The fitted UA over the configured base UA; 0.0 on a refusal, whose
    #: weight is 0.0 too.
    scale: float
    #: Published as the result's reason: "adopted", or why not (#942, #1525).
    reason: str


#: The largest blend weight of a night whose heat came from the model's COP.
UNMETERED_WEIGHT_CAP = 0.5


def adoption_decision(
    result: SysIdResult, params: ThermalParameters
) -> AdoptionDecision:
    """Whether a finished experiment seeds the heat-loss learner, and why.

    The one place the adoption gate lives (#1525): every path returns a
    reason, so a refused fit is published by name instead of staying
    completed with the fit's own "ok" beside a scale that never moved. The
    interval gate is #1410's (with D7-01's prior term), then #942's
    identifiability, then the blend arithmetic's own preconditions.
    ``not hw <= bar`` refuses a NaN width, which ``hw > bar`` admitted.
    """

    def refuse(why: str) -> AdoptionDecision:
        return AdoptionDecision(False, 0.0, 0.0, why)

    if not result.completed:
        return refuse(result.reason)
    hw = slab_ua_adoption_halfwidth(result.ua_profile_halfwidth, result.ua_prior_halfwidth,
                                    result.ua_told_halfwidth, result.ua_noise_halfwidth)
    if hw is None:
        return refuse("the fit placed no interval on the heat-loss coefficient")
    if not hw <= UA_ADOPTION_HALFWIDTH_BAR:
        bar_pct = np.expm1(UA_ADOPTION_HALFWIDTH_BAR) * 100
        width = f"+-{np.expm1(hw) * 100:.0f} %" if np.isfinite(hw) else "unbounded"
        return refuse(
            f"heat-loss interval ({width}) is wider than the "
            f"+-{bar_pct:.0f} % adoption bar"
        )
    identifiable, why = slab_mode_identifiability(params)
    if not identifiable:
        return refuse(why)
    if result.heat_loss_kw_per_c is None:
        return refuse("the fit returned no heat-loss coefficient")
    if params.two_zone_enabled:
        base_u = params.upper_floor_heat_loss + params.lower_floor_heat_loss
    else:
        base_u = params.heat_loss_coefficient
    if not base_u > 1e-6:
        return refuse("no configured heat-loss coefficient to scale")
    # The blend weight comes from the same interval as the gate: a fit at
    # the bar adopts mildly, a pinned one at full weight. A COP told wrong
    # enters UA one to one and no term of one night's interval shows it, so a
    # night whose heat was not metered moves the scale at most half way (D7-s2-01).
    weight = 1.0 - hw / UA_ADOPTION_HALFWIDTH_BAR
    return AdoptionDecision(
        True,
        weight if result.heat_metered else min(weight, UNMETERED_WEIGHT_CAP),
        result.heat_loss_kw_per_c / base_u,
        "adopted",
    )


def night_gains_prior_kw(plant: ThermalParameters, config: SysIdConfig) -> float:
    """The free-heat prior for a night on ``plant`` (#1655), kW.

    The mean of the plant's learned per-hour profile over the configured
    night window, read through :meth:`ThermalModel.internal_gains_at`, which
    answers the configured constant for a plant with no profile.
    """
    span = (config.end_hour - config.start_hour) % 24 or 24
    model = ThermalModel(plant)
    return float(np.mean([
        model.internal_gains_at(config.start_hour + h) for h in range(span)
    ]))


#: Each part of an arm's cause, in English (R11-SEAM-REASON-TEXT-SPLICE).
_ARM_CAUSE_TEXT = {
    "converged": "house already converged",
    "fit_recent": "ran {fit_days} days ago; waiting for the {fit_min_days} day minimum",
    "probe_recent": "the ceiling probe ran {probe_days} days ago, waiting for the {probe_min_days} day minimum",
    "running": "an experiment is already armed or running",
    "sweep_no_flow": "no metered flow set-point to sweep",
    "sweep_narrow": "the configured power band is too narrow to sweep",
    "slab_unconfigured": "slab constants not configured; the two-state slab fit cannot be seeded on this plant",
    "zone_groups": "a fit reads one thermometer, and this house has several zone groups",
    "cannot_arm": "the experiment cannot be armed now",
    "disabled": "disabled",
}
#: ``armable``'s composite refusals: a refused fit, and why the probe cannot run instead.
_NO_FLOW = "no metered flow set-point to probe the ceiling on"
_ARM_CAUSE_TEXT.update({f"{fit}_{probe}": _ARM_CAUSE_TEXT[fit] + sep + text for fit in ("converged", "fit_recent")
                        for probe, sep, text in (("no_flow", ", and ", _NO_FLOW),
                                                 ("probe_recent", "; ", _ARM_CAUSE_TEXT["probe_recent"]))})
#: ``arm_refusal``'s causes, each translated as ``system_identification_not_armed_<key>``.
ARM_REFUSAL_KEYS = ("running", "sweep_no_flow", "sweep_narrow", "slab_unconfigured", "cannot_arm", "converged_no_flow",
                    "fit_recent_no_flow", "converged_probe_recent", "fit_recent_probe_recent")


class ArmCause(str):
    """Why an arm waits or was refused, in the English the result and log carry, keyed (``key``,
    ``values``) so a press raises it in the user's language, as ``DHWWindowError.reason`` does."""

    key: str
    values: dict[str, str]

    def __new__(cls, key: str, **values: str) -> ArmCause:
        cause = super().__new__(cls, _ARM_CAUSE_TEXT[key].format(**values))
        cause.key, cause.values = key, values
        return cause

    def __getnewargs_ex__(self) -> tuple[tuple[str], dict[str, str]]:  # a copy or pickle rebuilds from the key
        return (self.key,), dict(self.values)


def _probe_waits(probe: DrawRange, probe_run: datetime | None, now_s: float) -> ArmCause | None:
    """Why the ceiling probe's clock refuses a run now, or ``None``.

    The clock is the store's newest PROBE sample, which persists, or the
    probe step's start this process saw (``probe_run``), whichever is newer.
    A sweep's sample at the band top is ceiling evidence but no probe run:
    it never postpones one.
    """
    wait = PROBE_DAYS_LEARNED if probe.learned_max_kw(now_s) is not None else PROBE_DAYS_UNLEARNED
    since = max(
        (t for t in (probe.probe_since(), probe_run and probe_run.timestamp()) if t and t <= now_s),  # one ahead of the clock is no run
        default=None,
    )
    if since is None or (now_s - since) / 86400.0 >= wait:
        return None
    days = (now_s - since) / 86400.0
    return ArmCause("probe_recent", probe_days=f"{days:.1f}", probe_min_days=f"{wait:.0f}")


def armable(
    cfg: SysIdConfig,
    now: datetime,
    last_run: datetime | None,
    learner_samples: int,
    probe: DrawRange | None,
    probe_run: datetime | None,
    sweep: Sequence[tuple[int, float]] | None = None,
    probe_missed: bool = False,
) -> tuple[str | None, str]:
    """The kind one arm runs now and why, or ``None`` and why none can (#2808).

    The one place a press becomes a kind. ``probe`` is the install's draw
    store where it can run the ceiling probe or a sweep, else ``None``.

    The sweep's button passes ``sweep``, its candidate levels as (map rows
    held, kW) in run order; no other press arms a sweep. Its reason is the
    run's upper cost bound: every level at the band top.

    Otherwise the ceiling probe first where the pump's top is unlearned and
    the probe's clock allows (R10-DRAW-MAP-EVIDENCE [CE] 2, owner ruling
    2026-11-14). The learned top sets every plan's booked level. The fit only
    refines the house. Then the fit while the house learner is unconverged and its
    own clock allows; then the probe on its clock (``_probe_waits``). An
    install that cannot probe arms as it always did.

    ``probe_missed``: the last probe could not learn the top and no fit has
    armed since, so the probe waits behind the fit.
    """
    if sweep is not None:
        return _sweep_armable(probe, sweep)
    now_s = now.timestamp()
    waits = None if probe is None else _probe_waits(probe, probe_run, now_s)
    if probe is not None and waits is None and not probe_missed and probe.learned_max_kw(now_s) is None:
        return KIND_PROBE, "the pump's top is not learned yet"
    why = _fit_waits(cfg, now, last_run, learner_samples)
    if why is None:
        return KIND_FIT, waits or ""
    if probe is None:
        return None, ArmCause(f"{why.key}_no_flow", **why.values)
    if waits is not None:
        return None, ArmCause(f"{why.key}_{waits.key}", **why.values, **waits.values)
    return KIND_PROBE, ""


def _resumable(kind: str, probe: DrawRange | None, sweep: Sequence[tuple[int, float]] | None) -> tuple[str | None, str]:
    """A stored experiment's kind, or ``None`` and why this install can no
    longer run it. No clock or sample count is read: they gated the press."""
    if kind == KIND_SWEEP:
        return _sweep_armable(probe, sweep or ())
    return (None, ArmCause("cannot_arm")) if kind == KIND_PROBE and probe is None else (kind, "")


def _fit_waits(cfg: SysIdConfig, now: datetime, last_run: datetime | None, learner_samples: int) -> ArmCause | None:
    """Why the fit may not arm now, or ``None``: the house learner converged,
    or the fit's own clock waits."""
    if learner_samples >= cfg.converged_samples:
        return ArmCause("converged")
    days = None if last_run is None else utc_elapsed_seconds(now, last_run) / 86400.0
    if days is None or not 0.0 <= days < cfg.min_days_between_runs:
        return None
    return ArmCause("fit_recent", fit_days=f"{days:.1f}", fit_min_days=f"{cfg.min_days_between_runs:.0f}")


def _sweep_armable(probe: DrawRange | None, sweep: Sequence[tuple[int, float]]) -> tuple[str | None, str]:
    """The sweep button's press: the sweep and its upper cost bound, every
    level at the band top, or why this install cannot run one."""
    if probe is None:
        return None, ArmCause("sweep_no_flow")
    if len(sweep) < SWEEP_MIN_LEVELS:
        return None, ArmCause("sweep_narrow")
    top_kw = max(kw for _rows, kw in sweep)
    return KIND_SWEEP, (
        f"up to {len(sweep) * CYCLE_HOURS * top_kw:.1f} kWh ({len(sweep)} levels of "
        f"{CYCLE_HOURS * 60:.0f} minutes at the {top_kw:.1f} kW band top); the metered "
        "energy follows in the draw diagnostics"
    )


def _whole_bound(cfg: SysIdConfig, two_zone: ThermalParameters | None) -> tuple[float, ThermalModel | None]:
    """The comfort bound a probe or a sweep is searched against, and the
    two-zone model to predict on (``None``: the house's own figures).

    The fit's bound less only the two-zone headroom: neither fits anything,
    so the sensor-noise headroom the fit subtracts
    (``SIZING_NOISE_HEADROOM_C``) has no noise to absorb.
    """
    if two_zone is None:
        return cfg.max_excursion_c, None
    return cfg.max_excursion_c - TWO_ZONE_SIZING_HEADROOM_C, ThermalModel(two_zone)


def sweep_levels_kw(low_kw: float, high_kw: float) -> tuple[float, ...]:
    """The sweep's distinct levels on the band, kW, in run order.

    A level the plan's own rule books as not running
    (``planned_draw_runs``: the bottom of a band with no configured minimum)
    is no level to hold, and a fixed-speed band has one level, not five.
    """
    levels = [low_kw + f * (high_kw - low_kw) for f in SWEEP_FRACTIONS]
    return tuple(kw for i, kw in enumerate(levels) if planned_draw_runs(kw) and kw not in levels[:i])


def sweep_level_count(
    house: HousePlant,
    two_zone: ThermalParameters | None,
    baseline: float,
    outdoor: float,
    top_heat_kw: float,
    cfg: SysIdConfig,
    most: int,
) -> int | None:
    """The most sweep levels, ``most`` down to ``SWEEP_MIN_LEVELS``, tonight's
    comfort bound admits; ``None`` where not even the fewest fit.

    The room is predicted along k levels of one cycle and the relax, twice.
    Every level delivering ``top_heat_kw``, the band top's heat: a held
    set-point commands a draw the pump's own controller sets, up to its top.
    And every level delivering none: a held set-point the inlet reaches stops
    the compressor (design review r12; on the 60 building presets the
    commanded level as the lower bound admitted levels this one refuses,
    ``dev/audit/harnesses/draw_map_sweep.py``). The bound is the probe's.
    """
    bound, model = _whole_bound(cfg, two_zone)

    def fits(k: int) -> bool:
        return all(
            _predict_step_excursion_plant(
                house, baseline, outdoor, q_kw, k * CYCLE_HOURS, cfg.relax_hours, model=model,
            )[0] <= bound
            for q_kw in (top_heat_kw, 0.0)
        )

    return next((k for k in range(most, SWEEP_MIN_LEVELS - 1, -1) if fits(k)), None)


def _in_night(cfg: SysIdConfig, hour: int) -> bool:
    if cfg.start_hour <= cfg.end_hour:
        return cfg.start_hour <= hour < cfg.end_hour
    # The window wraps midnight, which is the normal case.
    return hour >= cfg.start_hour or hour < cfg.end_hour


def _cheap_cutoff(cfg: SysIdConfig, price_horizon: Any) -> float | None:
    """The price an experiment hour may cost at most; ``None`` with no horizon."""
    if price_horizon is None or not len(price_horizon):
        return None
    return float(np.percentile(price_horizon, cfg.max_price_percentile))


def _hour_price_refusal(
    cfg: SysIdConfig, now: datetime, price: float, price_horizon: Any, needs_spread: bool,
) -> str | None:
    """Why this hour or its price refuses an experiment, or ``None``.

    ``needs_spread``: the probe's rule, a flat horizon has no cheap hour.
    """
    if not _in_night(cfg, now.hour):
        return "outside the night window"
    cutoff = _cheap_cutoff(cfg, price_horizon)
    if needs_spread and (cutoff is None or np.ptp(price_horizon) <= 0.0):
        return PROBE_FLAT_REASON
    return "electricity is not cheap enough" if cutoff is not None and price > cutoff else None


def cheap_night_cycles(cfg: SysIdConfig, now: datetime, price_horizon: Any, skip: int = 0) -> int:
    """Whole cycles, counted from ``skip`` cycles after ``now``, that start
    inside the night window with every horizon price in them at or under the
    cheap cutoff; a day at most.

    ``price_horizon`` is per plan step from ``now``. With none, no price
    refuses (as ``conditions_met``); a cycle it does not cover whole is not
    known cheap.
    """
    cutoff = _cheap_cutoff(cfg, price_horizon)
    steps = round(CYCLE_HOURS * 60.0 / PLAN_STEP_MINUTES)
    count = 0
    while count < 24.0 / CYCLE_HOURS and _in_night(cfg, (now + timedelta(hours=(skip + count) * CYCLE_HOURS)).hour):
        span = () if cutoff is None else price_horizon[(skip + count) * steps:(skip + count + 1) * steps]
        if cutoff is not None and (len(span) < steps or float(np.max(span)) > cutoff):
            break
        count += 1
    return count


def sweep_hold_reason(
    experiment: "SystemIdentification", band_k: Callable[[], float | None],
) -> str | None:
    """Why a sweep that has not begun its levels stands down on the water, or ``None``.

    ``band_k`` reads the heating ceiling less the floor set-point now
    (``pump_arbiter.sweep_band_k``); it is called only for a sweep still
    armed or settling. Armed, the sweep waits with this as its hold; through
    the settle, whose end is where the levels are mapped, it ends with it
    (design review r15: the water warms through the settle). Once the levels
    run the floor is held and the live band says nothing.
    """
    if experiment.kind != KIND_SWEEP or experiment.phase not in (PHASE_ARMED, PHASE_SETTLING):
        return None
    band = band_k()
    if band is None:
        return "no flow set-point band is read"
    return SWEEP_WARM_REASON if band < SWEEP_MIN_BAND_K else None


def _sweep_start_refusal(cfg: SysIdConfig, now: datetime, price_horizon: Any, kind: str = KIND_SWEEP) -> str | None:
    """Why an armed probe or sweep whose hour and price pass still waits, or ``None``.

    The fewest levels, or probe cycles, must fit the cheap night hours left once the settle is
    over; the settle itself runs on the plan, and the first step is
    commanded a cycle after it ends (``step``). The chosen count is checked
    again there (``_begin_bounded``).
    """
    settle = math.ceil(cfg.settle_hours / CYCLE_HOURS) + 1
    few = cheap_night_cycles(cfg, now, price_horizon, settle) < (PROBE_MIN_CYCLES if kind == KIND_PROBE else SWEEP_MIN_LEVELS)
    return TOO_FEW_HOURS_REASONS[kind] if few else None


def _may_start(
    experiment: "SystemIdentification", now: datetime, outdoor_temp: float, price: float | None,
    price_horizon: Any, learner_samples: int,
) -> tuple[bool, str]:
    """``conditions_met``, and for a sweep its own start gate, whose refusal
    is published as the armed experiment's hold.

    Every kind's hold is re-derived on every cycle that reaches here: nothing
    stood it down this cycle (``hold_reason``, ``sweep_hold_reason``), so a
    hold from an earlier one no longer describes it. Only a sweep's is then
    set again, by its start gate.
    """
    ok, reason = experiment.conditions_met(now, outdoor_temp, price, price_horizon, learner_samples)
    if experiment.kind == KIND_PROBE and reason == PROBE_FLAT_REASON and _fit_waits(
        experiment.config, now, experiment.last_run, learner_samples,
    ) is None:
        # [CE] 2's precondition: a probe that cannot learn the top yields to the fit.
        experiment.abort(f"{PROBE_FLAT_REASON}; the next press arms the fit")
        experiment.probe_missed = True
    gated = ok and experiment.kind != KIND_FIT
    experiment.held = _sweep_start_refusal(experiment.config, now, price_horizon, experiment.kind) if gated else None
    return ok and experiment.held is None, experiment.held or reason


def _begin_bounded(
    experiment: "SystemIdentification", now: datetime, outdoor_temp: float, max_power_kw: float,
    cop: float, house: HousePlant, price_horizon: Any,
) -> None:
    """Start a probe's or a sweep's step, or abort where none fits.

    Neither sizes a power. A probe steps the configured maximum for the
    longest whole-cycle duration that fits (:func:`probe_step_hours`) and
    ends inside the cheap night hours. A
    sweep runs the most levels the comfort bound and the cheap night hours
    left from the next cycle, its first level's, admit
    (:func:`sweep_level_count`): those with the fewest map rows at the arm,
    in run order.
    """
    baseline, top_heat_kw = experiment._baseline_temp, house.delivered_heat(cop, max_power_kw)
    if experiment.kind == KIND_PROBE:
        left = cheap_night_cycles(experiment.config, now, price_horizon, 1)
        if left < PROBE_MIN_CYCLES:
            experiment.abort(TOO_FEW_HOURS_REASONS[KIND_PROBE])
            return
        hours = None if baseline is None else probe_step_hours(
            house, experiment._two_zone_plant, baseline, outdoor_temp, top_heat_kw,
            replace(experiment.config, step_hours=min(experiment.config.step_hours, left * CYCLE_HOURS)),
        )
        if hours is None:
            experiment.abort("no probe step of two cycles fits within the comfort bound")
            experiment.probe_missed = True
            return
        experiment._step_power, experiment._step_hours, experiment.probe_run = max_power_kw, hours, now
        return
    levels = experiment._sweep
    most = min(len(levels), cheap_night_cycles(experiment.config, now, price_horizon, 1))
    count = None if baseline is None else sweep_level_count(
        house, experiment._two_zone_plant, baseline, outdoor_temp, top_heat_kw, experiment.config, most,
    )
    if count is None:
        experiment.abort(
            "no sweep fits within the comfort bound" if most >= SWEEP_MIN_LEVELS
            else TOO_FEW_HOURS_REASONS[KIND_SWEEP]
        )
        return
    keep = sorted(sorted(range(len(levels)), key=lambda i: levels[i][0])[:count])
    # The level's power is ``_sweep_level``'s to set, at each command.
    experiment._sweep, experiment._step_hours = tuple(levels[i] for i in keep), count * CYCLE_HOURS


def _sweep_level(
    experiment: "SystemIdentification", now: datetime, elapsed: float, price: float | None,
    price_horizon: Any,
) -> bool:
    """Set a sweep's level for the interval starting now; False where the
    sweep ended instead. Another kind's step power stands.

    At a level boundary the hour and the current price are read again: a
    sweep that would run on into a dear hour or past the night window ends
    with the levels it held, whose rows are kept.
    """
    levels = experiment._sweep
    if experiment.kind != KIND_SWEEP:
        return True
    # A level stands CYCLE_HOURS from the first command, however many updates that is.
    if experiment._first_command is None:
        experiment._first_command = elapsed
    index = min(int((elapsed - experiment._first_command) / CYCLE_HOURS + 0.25), len(levels) - 1)
    if index and (price is None or _hour_price_refusal(experiment.config, now, price, price_horizon, False)):
        experiment._sweep = levels[:index]
        experiment._finish(now)
        return False
    experiment._step_power = levels[index][1]
    experiment._levels_held |= {index}
    return True


def _run_reason(experiment: "SystemIdentification", now: datetime) -> str:
    """What a finished probe or sweep publishes: neither fits anything."""
    if experiment.kind == KIND_PROBE:
        ran_h = utc_elapsed_seconds(now, experiment.phase_started or now) / 3600.0  # the last command stands one more interval
        return f"ceiling probe ran {ran_h:.1f} h at {experiment._step_power:.2f} kW"
    return (
        f"power-response sweep held {len(experiment._levels_held)} of "
        f"{round(experiment._step_hours / CYCLE_HOURS)} levels; per-level yield in the draw diagnostics"
    )


def probe_step_hours(
    house: HousePlant,
    two_zone: ThermalParameters | None,
    baseline: float,
    outdoor: float,
    q_kw: float,
    cfg: SysIdConfig,
) -> float | None:
    """The longest probe step, in whole cycles up to ``cfg.step_hours``,
    whose predicted peak stays inside the comfort bound; ``None`` below
    ``PROBE_MIN_CYCLES`` cycles.

    ``q_kw`` is the thermal heat at the configured maximum. The bound is
    :func:`_whole_bound`'s. The peak includes the relax phase's overshoot; the
    relax's final cooling is the plan's, which resumes after a probe.
    """
    cycle = DEFAULT_OPTIMIZATION_INTERVAL / 60.0
    bound, model = _whole_bound(cfg, two_zone)
    for n in range(int(cfg.step_hours / cycle + 1e-9), PROBE_MIN_CYCLES - 1, -1):
        peak, _ = _predict_step_excursion_plant(
            house, baseline, outdoor, q_kw, n * cycle, cfg.relax_hours, model=model,
        )
        if peak <= bound:
            return n * cycle
    return None


def override_action(
    action: CurrentAction, override_kw: float, kind: str, max_power_kw: float,
) -> CurrentAction:
    """The cycle's action with the experiment's command over it.

    The one place the experiment's action is shaped; ``pump_arbiter`` reads
    its ``mode``, ``kind`` and ``power``. The experiment's draw is not the
    plan's. Booked under the overridden plan's reason it would say
    "cheapest hours" or whatever the plan claimed for this step. So the
    experiment names itself as the cause on both channels (T6, #2256).
    """
    return {
        **action,
        "power": float(override_kw),
        "power_normalized": float(override_kw / max(max_power_kw, 0.1)),
        "heat_pump_on": planned_draw_runs(float(override_kw)),
        "mode": "system_identification",
        "kind": kind,
        "space_reason": REASON_SYSTEM_IDENTIFICATION,
        "dhw_reason": REASON_SYSTEM_IDENTIFICATION,
    }


def step_detached(
    experiment: "SystemIdentification", kwargs: dict[str, Any]
) -> tuple[dict[str, Any], float | None]:
    """One :meth:`SystemIdentification.step`, run where the caller sends it.

    D9-s1-03 (P10): a step can size the injection, price the night on the
    declared plant and fit the finished experiment, which is CPU work the
    event loop must not carry. The coordinator ships a copy to the process
    worker and takes back the advanced state and the override. A
    ``measured_heat_kw`` in ``kwargs`` is booked first, over its ``interval_start``
    to the step's ``now`` (:meth:`SystemIdentification.book_measured`).
    """
    experiment.book_measured(kwargs.pop("measured_heat_kw", None), kwargs.pop("interval_start", None), kwargs.get("now"))
    override = experiment.step(**kwargs)
    return vars(experiment), override


def hold_reason(signals: Any, frozen: str | None, config: Any, now: datetime) -> str | None:
    """Why a started or armed experiment stands down this cycle, or ``None``.

    #1523: the experiment is a heat-loss learner, so it stands down on the
    house learner's own freeze (``frozen``: external heat, a defrost, an open
    window, an unusable or unconfigured room or outdoor reading) and on a mode
    that cannot heat. The room half is ``learner_room_unread``. R10-CEILING-PROBE:
    and in a quiet window, whose override the experiment would not honour.
    ``config`` is ``None`` for a host that cannot show its entry.
    """
    if signals.space_blocked:
        return f"heat pump mode {signals.mode.label} cannot heat the house"
    return frozen or learner_room_unread(config) or quiet_windows.quiet_reason(config or {}, now)


class SystemIdentification:
    """State machine driving a step-response experiment."""

    def __init__(self, config: SysIdConfig | None = None) -> None:
        self.config = config or SysIdConfig()
        self.phase: str = PHASE_IDLE
        self.phase_started: datetime | None = None
        self.samples: list[SysIdSample] = []
        self.last_run: datetime | None = None
        self.result: SysIdResult = SysIdResult()
        self._baseline_temp: float | None = None
        self._step_power: float = 0.0
        #: The armed kind; its step length (a probe's is searched); the probe
        #: step's last start; whether the last probe missed the top (a fit's
        #: arm clears it); the last arm press; a freeze's hold (#2808).
        self.kind: str = KIND_FIT
        self._step_hours: float = self.config.step_hours
        #: A sweep's levels as (map rows held at the arm, kW) in run order:
        #: the candidates until the step begins, then the levels it runs.
        self._sweep: tuple[tuple[int, float], ...] = ()
        #: Hours into the step at a sweep's first command, and the levels commanded since.
        self._first_command: float | None = None
        #: When :meth:`step` last returned a command. Not persisted.
        self._commanded_at: datetime | None = None
        self._levels_held: frozenset[int] = frozenset()
        self.probe_run: datetime | None = None
        self.probe_missed: bool = False
        self.last_attempt: datetime | None = None
        self.held: str | None = None
        #: Slab pair (C_s, k_s) and initial-guess room pair (UA, C_r) from
        #: the plant declared at arm time, recorded ONLY when the #991
        #: identifiability gate passed on it. ``_finish`` routes the
        #: experiment to the two-state slab fit exactly when the pair is
        #: present, so the gate's refusals stay in front of the fit and a
        #: harness that declares no plant keeps the one-state regression.
        self._slab_pair: tuple[float, float] | None = None
        self._slab_prior: tuple[float, float] | None = None
        #: Whether the finished experiment's result came from
        #: :meth:`identify_slab` — the routing pin the wave's test reads.
        self._slab_fit_used: bool = False
        #: The declared plant when it is two-zone (#1524): the sizer and the
        #: slab fit then model the upper zone the sensor reads, lower hidden.
        self._two_zone_plant: ThermalParameters | None = None

    # -- control ------------------------------------------------------------

    @property
    def active(self) -> bool:
        return self.phase in (PHASE_ARMED, PHASE_SETTLING, PHASE_STEP, PHASE_RELAX)

    def arm(
        self, now: datetime, plant: ThermalParameters | None = None,
        learner_samples: int = 0, probe: DrawRange | None = None,
        sweep: Sequence[tuple[int, float]] | None = None, *, enabled: bool = True, resume: str | None = None,
    ) -> bool:
        """Arm an experiment, to start when conditions allow.

        :func:`armable` picks the kind; a refusal is published in ``result``,
        and so is the kind armed where there is a reason to give.
        ``probe`` is the install's draw store where it can run the ceiling
        probe (``thermal_model.ceiling_probe_install``), else ``None``;
        ``sweep`` the sweep button's candidate levels.

        ``plant`` is the house the experiment would run on; production always
        declares it, and :func:`slab_mode_identifiability` refuses a fit on
        one with no slab pair (#942, #1329). ``enabled`` is the configuration's
        switch, read per arm (ADR-003). ``resume``: a stored kind, which the press decided (#4456).
        """
        if not enabled:
            _LOGGER.info("System identification is disabled in the configuration")
            return False
        if self.active:
            return False
        self.last_attempt, self.held = now, None
        kind, why = _resumable(resume, probe, sweep) if resume is not None else armable(
            self.config, now, self.last_run, learner_samples, probe, self.probe_run, sweep, self.probe_missed)
        refused = why if kind is None else self.seed_from_plant(kind, plant)
        if kind is None or refused is not None:
            _LOGGER.info("System identification not armed: %s", refused)
            self.result = SysIdResult(completed=False, reason=refused or why)
            return False
        self.kind, self._step_hours, self._sweep = kind, self.config.step_hours, tuple(sweep or ())
        self.probe_missed = self.probe_missed and kind != KIND_FIT
        if why:
            self.result = SysIdResult(completed=False, reason=f"armed the {KIND_LABELS[kind]}: {why}")
        self.phase = PHASE_ARMED
        self.phase_started = now
        self.samples = []
        return True

    def seed_from_plant(self, kind: str, plant: ThermalParameters | None) -> str | None:
        """Seed an experiment of ``kind`` from ``plant``, or answer why its fit cannot run on it."""
        self._slab_pair = self._slab_prior = None
        self._slab_fit_used = False
        self._two_zone_plant = replace(plant) if plant is not None and (plant.two_zone_enabled or plant.several_zones) else None
        if plant is None or kind != KIND_FIT:
            return None
        if plant.nzone_active and plant.several_zones:
            return ArmCause("zone_groups")
        identifiable, why = slab_mode_identifiability(plant)
        if identifiable:
            # The fit may take the two-state form, seeded from the plant's own figures.
            self._slab_pair = declared_slab(plant)
            # #1655 (P5): one night cannot tell free heat it was not told about from
            # heat loss, so the intercept's prior is the house's own learned free heat
            # over the experiment's night window (``night_gains_prior_kw``).
            self.config.gains_prior_kw = night_gains_prior_kw(plant, self.config)
            loss, mass = (float(plant.heat_loss_coefficient), plant.room_thermal_mass) if not plant.two_zone_enabled else (
                _zone_heat_loss(plant), plant.upper_floor_thermal_mass + plant.lower_floor_thermal_mass)
            self._slab_prior = (loss * float(plant.house_heat_loss_scale), float(mass))
        return None if identifiable else why

    def follow_plant(self, plant: ThermalParameters) -> None:
        """Seed a waiting experiment again from the plant just published, so no restart, press or
        learner rollback leaves it on an older one (#4456). A started one keeps its seed."""
        if self.phase == PHASE_ARMED and (why := self.seed_from_plant(self.kind, plant)) is not None:
            self.abort(why)

    def abort(self, reason: str) -> None:
        if not self.active:
            return
        _LOGGER.info("Aborting system identification: %s", reason)
        self.phase = PHASE_ABORTED
        self.result = SysIdResult(completed=False, reason=reason)

    def stand_down(self, reason: str) -> None:
        """The learners' freeze: a started experiment aborts, since its
        interval's heat cannot be attributed; an armed one waits, held."""
        if self.phase == PHASE_ARMED:
            self.held = reason
        else:
            self.abort(reason)

    # -- gating -------------------------------------------------------------

    def conditions_met(
        self,
        now: datetime,
        outdoor_temp: float,
        price: float | None,
        price_horizon: np.ndarray,
        learner_samples: int,
    ) -> tuple[bool, str]:
        """Whether an armed experiment may start right now."""
        cfg = self.config
        if price is None:  # no published price covers now (#2229)
            return False, "no current electricity price"
        if self.kind == KIND_FIT and learner_samples >= cfg.converged_samples:
            return False, "house already converged"
        if not (cfg.min_outdoor_temp <= outdoor_temp <= cfg.max_outdoor_temp):
            return False, "outdoor temperature outside the safe band"

        why = _hour_price_refusal(cfg, now, price, price_horizon, self.kind == KIND_PROBE)
        return why is None, why or "ready"

    # -- execution ----------------------------------------------------------

    def _size_step_power(
        self, max_power_kw: float, cop: float, baseline: float, outdoor_temp: float, house: HousePlant,
    ) -> float | None:
        """Largest electrical step whose predicted excursion fits the bound.

        ``house`` carries ``ua``, ``capacity`` and ``gains`` concretely.
        """
        cfg = self.config
        cop = max(cop, 0.1)
        q_max = house.delivered_heat(cop, max_power_kw)
        # 0.01 kW thermal: the C=8 UA=0.35 kW/K needle is ~0.05 kW wide.
        # Binary search: each trial is a two-state rollout, not a closed form.
        best: float | None = None
        ua, capacity, gains = cast("tuple[float, float, float]", (house.ua, house.capacity, house.gains))
        plant = (
            _sizing_model(ua, capacity, gains, house.slab_mass, house.slab_transfer)
            if self._two_zone_plant is None
            else ThermalModel(self._two_zone_plant)
        )
        full = cfg.max_excursion_c - (
            0.0 if self._two_zone_plant is None else TWO_ZONE_SIZING_HEADROOM_C
        )

        def fits(q: float, bound: float) -> bool:
            peak, final = _predict_step_excursion_plant(
                house, baseline, outdoor_temp, q,
                cfg.step_hours, cfg.relax_hours, model=plant,
            )
            return peak <= bound and final <= bound

        # The noise headroom first. Where the fitting band closes under it --
        # a slab house, whose relax phase cools past a tighter bound at any
        # step small enough to peak under it -- the full bound, as before:
        # an experiment with no margin beats no experiment.
        for bound in (full - SIZING_NOISE_HEADROOM_C, full):
            if fits(q_max, bound):
                return max_power_kw
            lo, hi = 0.0, q_max
            for _restart in range(2):
                while hi - lo > 0.01:
                    q = (lo + hi) / 2.0
                    if fits(q, bound):
                        best = house.power_for_heat(cop, q)
                        lo = q
                    else:
                        hi = q
                if best is not None:
                    break
                # #1524: the fitting steps are a BAND around the hold power
                # (too little heat cools the room past the bound too), so a
                # bisection that stepped under the band read "too cold" as
                # "too big". The restart bisects up from the largest fitting
                # point of a grid.
                grid = [
                    q for q in np.linspace(0.0, q_max, 33)[1:] if fits(q, bound)
                ]
                if not grid:
                    break
                lo, hi, best = grid[-1], grid[-1] + q_max / 32.0, house.power_for_heat(cop, grid[-1])
            if best is not None:
                break
        if best is not None:
            one_peak, _ = _predict_step_excursion(
                baseline, outdoor_temp, ua, capacity, gains, house.delivered_heat(cop, best), cfg.step_hours, cfg.relax_hours,
            )
            _LOGGER.debug(
                "System identification sizer: two-state step %.2f kW; "
                "one-state exponential predicted %.2f K", best, one_peak,
            )
        return best

    def _over_excursion(self, room_temp: float) -> bool:
        base = self._baseline_temp
        return (
            base is not None
            and abs(room_temp - base) > self.config.max_excursion_c
        )

    def _begin_step_phase(
        self, now: datetime, outdoor_temp: float, max_power_kw: float, cop: float, house: HousePlant,
        price_horizon: Any = None,
    ) -> None:
        """Enter PHASE_STEP with a comfort-bounded injection; abort if none fits.

        The fit sizes its power; a probe and a sweep are :func:`_begin_bounded`'s.
        """
        self.phase = PHASE_STEP
        self.phase_started, self._first_command, self._levels_held = now, None, frozenset()
        if self.kind != KIND_FIT:
            _begin_bounded(self, now, outdoor_temp, max_power_kw, max(cop, 0.1), house, price_horizon)
            return
        if (
            house.ua is not None
            and house.capacity is not None
            and house.gains is not None
            and house.ua > 1e-6
            and house.capacity > 1e-6
            and self._baseline_temp is not None
        ):
            why = _valve_regulates(
                self._two_zone_plant, self._baseline_temp, outdoor_temp
            )
            sized = None if why else self._size_step_power(
                max_power_kw, cop, self._baseline_temp, outdoor_temp, house,
            )
            if sized is None:
                self.abort(
                    VALVE_REGULATES_REASON if why
                    else "no step fits within the comfort bound"
                )
                return
            self._step_power = sized
            unadoptable = self._unadoptable(house.delivered_heat(max(cop, 0.1), sized), outdoor_temp)
            if unadoptable:
                self.abort(unadoptable)
                return
        else:
            self._step_power = max_power_kw * 0.3
        _LOGGER.debug("System identification step: injecting %.2f kW", self._step_power)

    def _unadoptable(self, step_kw: float, outdoor: float) -> str | None:
        """Why tonight's own noise-free fit could not be adopted, or ``None``.

        R9 D2-s4-81: on a plant exactly equal to the declaration the fit is
        exact and its profile term vanishes, but the told quantities' terms
        (the intercept prior, the slab pair) do not, and on many derived
        presets they alone put the interval past the bar -- nights the gate
        was always going to refuse, armed and stepped anyway. So before the
        step is injected, :func:`_declared_night_halfwidth` reads the gate's
        interval on the declared plant's own noise-free night. ``None`` where
        no declared plant seeds the fit (the harness-only one-state path).
        """
        rows = [s for s in self.samples if s.phase == PHASE_SETTLING]
        dt = utc_elapsed_seconds(rows[-1].when, rows[-2].when) / 3600.0 if len(rows) > 1 else 0.25
        if (
            self._slab_pair is None or self._slab_prior is None
            or self._baseline_temp is None or not 1e-3 < dt <= 2.0
        ):
            return None
        hw = _declared_night_halfwidth(
            self.config, self._slab_prior, self._slab_pair, self._two_zone_plant,
            (self._baseline_temp, outdoor, dt), len(rows), step_kw,
        )
        if hw <= UA_ADOPTION_HALFWIDTH_BAR:
            return None
        width = f"+-{np.expm1(hw) * 100:.0f} %" if np.isfinite(hw) else "unbounded"
        return (
            f"even a noise-free night on the declared plant places the heat-loss "
            f"interval at {width}, wider than the +-"
            f"{np.expm1(UA_ADOPTION_HALFWIDTH_BAR) * 100:.0f} % adoption bar"
        )

    def step(
        self,
        now: datetime,
        room_temp: float,
        outdoor_temp: float,
        price: float | None,
        price_horizon: np.ndarray,
        learner_samples: int,
        max_power_kw: float,
        cop: float = 1.0,
        plan_power_kw: float = 0.0,
        house: HousePlant = HousePlant(),
    ) -> float | None:
        """Advance the experiment; returns a power override, or ``None``.

        ``None`` means "the optimizer's plan stands". A number overrides it for
        this interval, which is how the step is actually injected. The returned
        value is electrical power, because that is what the rest of the
        integration speaks; ``cop`` converts it to the thermal quantity the fit
        needs.

        ``house`` is the coordinator's configured thermal plant, the learned
        scale already folded into its ``ua``. The sizer builds its plant from
        it, so a caller that omits the slab pair sizes on the
        ``ThermalParameters`` defaults instead of on the house it heats
        (#943).
        """
        cfg = self.config
        if not self.active:
            return None

        if self.phase == PHASE_ARMED:
            ok, reason = _may_start(
                self, now, outdoor_temp, price, price_horizon, learner_samples
            )
            if not ok:
                if "converged" in reason:
                    self.phase = PHASE_IDLE
                    self.result = SysIdResult(completed=False, reason=reason)
                return None
            _LOGGER.info("Starting system identification (%s): %s", self.kind, reason)
            self.phase = PHASE_SETTLING
            self.phase_started = now
            self._baseline_temp = room_temp

        elapsed = (
            utc_elapsed_seconds(now, self.phase_started) / 3600.0
            if self.phase_started
            else 0.0
        )
        self.samples.append(
            SysIdSample(now, room_temp, outdoor_temp, 0.0, self.phase)
        )
        thermal_cop = max(cop, 0.1)
        if self.phase == PHASE_SETTLING:
            # D2-08 / #325: the plan keeps running during settle; record what
            # was actually delivered, not zero, before the rows enter identify().
            self.samples[-1].power_kw = house.delivered_heat(thermal_cop, max(plan_power_kw, 0.0))
            if self._over_excursion(room_temp):
                self.abort("room temperature drifted beyond the allowed excursion")
                return None
            if elapsed >= cfg.settle_hours:
                self._begin_step_phase(now, outdoor_temp, max_power_kw, cop, house, price_horizon)
            return None

        if self._over_excursion(room_temp):
            self.abort("room temperature drifted beyond the allowed excursion")
            return None

        if self.phase == PHASE_STEP:
            if not _sweep_level(self, now, elapsed, price, price_horizon):
                return None
            self.samples[-1].power_kw = house.delivered_heat(thermal_cop, self._step_power)
            if elapsed >= self._step_hours:
                self._end_step(now)
            self._commanded_at = now
            return self._step_power

        if self.phase == PHASE_RELAX:
            if elapsed >= cfg.relax_hours:
                self._finish(now)
            self._commanded_at = now
            return 0.0

        return None

    def book_measured(self, heat_kw: float | None, start: datetime | None, end: datetime | None) -> None:
        """The measured heat of the interval ``start`` to ``end`` closing now
        (``coordinator._interval_measured_heat_kw``), over the estimate on the last sample, which
        the fit pairs with the rate to the one the next :meth:`step` appends. A last sample over half
        that interval, the cycle in force, from ``start`` began another (a skipped step): it, a relax
        sample, an empty series, an ``end`` not past ``start`` and any ``None`` keep the estimate."""
        if heat_kw is not None and start is not None and end is not None and end > start and self.samples and (
                last := self.samples[-1]).phase in (PHASE_SETTLING, PHASE_STEP) and abs(last.when - start) * 2 <= end - start:
            self.samples[-1] = replace(last, power_kw=heat_kw, measured=True)

    def _end_step(self, now: datetime) -> None:
        """A fit relaxes; a probe or a sweep ends, and the plan resumes after this interval."""
        if self.kind != KIND_FIT:
            self._finish(now)
        else:
            self.phase, self.phase_started = PHASE_RELAX, now

    def _finish(self, now: datetime) -> None:
        self.phase = PHASE_DONE
        if self.kind != KIND_FIT:
            # Nothing is fitted: the meter's draws went to the draw store.
            self.result = SysIdResult(completed=False, reason=_run_reason(self, now))
            return
        self.last_run = now
        # An experiment armed on a declared plant is fitted in the two-state
        # form (#942). The one-state branch is HARNESS-ONLY (#1395): production
        # always declares its plant, and one that fails the arm-time gate never
        # finishes, so ``identify()`` is reached only by a harness that drives
        # the state machine without one (pinned in ``tests/features.py``).
        try:
            if self._slab_pair is not None:
                self.result = self.identify_slab()
            else:
                self._slab_fit_used = False
                self.result = self.identify()
        except Exception as err:  # noqa: BLE001 - the fit must fail alone
            # A fit that raises must not fail the coordinator's whole update
            # cycle (R6 D7-03 #1396): the armed night is discarded and a
            # refusal is published, instead of the exception unwinding through
            # _async_update_data. The solver's own bounds stop the measured
            # OverflowError before it reaches here; this is the seam guard for
            # whatever shape the divergence takes next.
            _LOGGER.exception("System identification fit raised: %s", err)
            self._slab_fit_used = False
            self.result = SysIdResult(completed=False, reason="fit raised")
        if self.result.completed:
            _LOGGER.info(
                "System identification complete: tau=%.2f h, UA=%.4f kW/°C, "
                "C=%.2f kWh/°C (confidence %.2f)",
                self.result.time_constant_hours or 0.0,
                self.result.heat_loss_kw_per_c or 0.0,
                self.result.thermal_mass_kwh_per_c or 0.0,
                self.result.confidence,
            )

    # -- fitting ------------------------------------------------------------

    # HARNESS-ONLY (#1395, #1330). The coordinator always arms with a declared
    # plant, so ``_finish`` routes every experiment production can finish to
    # ``identify_slab`` and the production sequence enters ``identify`` zero
    # times. A harness driving the state machine with no declared plant reaches
    # it, which is why it is retained; ``tests/features.py`` pins both halves.
    # The pin is BEHAVIOURAL: ``_finish`` names ``identify``, so
    # ``tests/structure.py``'s ``dead_methods`` census correctly reads 0.
    def _usable_samples(self) -> list[Any]:
        """The samples both fits read: settling, step and relax, never the
        phases before the experiment holds its setpoint."""
        return [
            s
            for s in self.samples
            if s.phase in (PHASE_SETTLING, PHASE_STEP, PHASE_RELAX)
        ]

    def identify(self) -> SysIdResult:
        """Fit a first-order model to the recorded step response.

        During the experiment the room obeys

            C·dT/dt = Q + G - UA·(T - T_out)

        with G the constant free heat (occupancy, appliances, residual
        solar). Regressing dT/dt on (T - T_out), Q and a constant gives
        UA/C, 1/C and G/C directly, which is a plain least-squares problem.
        It is solved over settle, step and relax: settle is a known-input
        hour the step used to throw away; relax carries UA (no input to
        confound it); the step carries C.

        The intercept column is not decoration. Relax-phase samples carry
        ``power_kw = 0`` while the gains keep heating the room, so a fit
        without it pushed G into the other two coefficients and biased both
        UA and C — the exact parameters the experiment exists to pin. When
        the data cannot support three columns (rank < 3) the fit degrades
        to the historical two-column form rather than failing outright,
        and reports no gains figure. Harness-only: see the note above (#1395).
        """
        usable = self._usable_samples()
        if len(usable) < 6:
            return SysIdResult(completed=False, reason="not enough samples")

        rows = []
        targets = []
        row_dts = []
        t_zero = usable[0].when
        for previous, current in zip(usable, usable[1:]):
            dt_h = utc_elapsed_seconds(current.when, previous.when) / 3600.0
            if dt_h <= 1e-3 or dt_h > 2.0:
                continue
            rate = (current.room_temp - previous.room_temp) / dt_h
            delta = previous.room_temp - previous.outdoor_temp
            since = utc_elapsed_seconds(previous.when, t_zero) / 3600.0
            # D2-07: the fourth column is elapsed time, and it is there to
            # catch a drifting ROOM SENSOR. A sensor ageing at d °C/h adds
            # d·t to every reading, which enters the regression twice — the
            # rate gains a constant d, the ΔT column gains a ramp d·t — and
            # the identity
            #     rate = -(UA/C)·Δ + Q/C + (G/C + d) + (UA/C)·d·t
            # shows the ramp has nowhere to go in a three-column fit but
            # into UA. Estimating d as a nuisance parameter costs one degree
            # of freedom and leaves UA alone. On an undrifting sensor the
            # column fits zero, so this is inert where there is nothing to
            # correct.
            rows.append([-delta, previous.power_kw, 1.0, since])
            targets.append(rate)
            row_dts.append(dt_h)

        if len(rows) < 5:
            return SysIdResult(completed=False, reason="not enough usable intervals")

        a = np.asarray(rows, dtype=float)
        b = np.asarray(targets, dtype=float)
        dts = np.asarray(row_dts, dtype=float)
        # Centre the drift column: uncentred it is strongly correlated with
        # the intercept, and the ΔT/intercept pair is already the collinear
        # one this fit has to survive. The centring is undone in the
        # coefficient algebra below.
        t_mean = float(np.mean(a[:, 3]))
        a[:, 3] -= t_mean
        gains_kw: float | None = None
        drift_c_per_h: float | None = None
        # The comfort constraint bounds the room's excursion, which keeps the
        # ΔT column nearly constant — near-collinear with the intercept — so
        # with realistic sensor noise the unregularized three-column fit is
        # ill-conditioned: it either fails the outcome guards on almost every
        # night (the feature silently dead) or the survivors carry a
        # selection-biased UA (v4.0.5 review, measured ~+34%). A ridge pulls
        # the intercept toward the CONFIGURED gains — a genuine prior, not
        # zero — with weight equal to a quarter of the samples, so a night
        # with real information still moves it and a noisy one cannot run.
        prior_icpt = self.config.gains_prior_kw / max(
            self.config.thermal_mass_prior, 0.1
        )
        # Bayesian weighting, calibrated by the data's own residual noise: a
        # first unregularized pass measures the scatter s, and the prior
        # then enters as ONE pseudo-observation whose uncertainty is a
        # generous ±0.5 kW on the gains. Clean data (s → 0) out-weighs the
        # prior and recovers the truth exactly; a noisy night leans on the
        # prior instead of handing the collinear intercept the noise.
        prior_sd = 0.5 / max(self.config.thermal_mass_prior, 0.1)
        n_cols = a.shape[1]
        try:
            pass1, *_ = np.linalg.lstsq(a, b, rcond=None)
            resid = b - a @ pass1
            dof = max(len(rows) - n_cols, 1)
            s_noise = float(np.sqrt(np.sum(resid**2) / dof))
        except np.linalg.LinAlgError:
            return SysIdResult(completed=False, reason="fit failed")
        # --- D2-01: errors-in-variables correction -------------------------
        # The previous room reading (``usable[i - 1].room_temp``) sits on BOTH
        # sides of the regression -- in the rate (divided by dt) and in the
        # delta column -- so sensor noise covaries the two and biases the UA/C
        # slope UPWARD (the audit measured +44 % at 0.05 °C noise, +108 % at
        # 0.10 °C, and biased fits cleared the 0.3 adoption gate). The noise
        # variance is estimated from the room series itself and the KNOWN bias
        # terms are subtracted from the normal equations: the delta column's
        # own noise deflates X'X by n*sigma^2, and the rate/regressor noise
        # covariance shifts X'y by sigma^2 * sum(1/dt). Clean data estimates
        # sigma^2 ~ 0 and the correction vanishes; a window whose noise exceeds
        # a third of the delta column's spread is refused outright -- there is
        # no honest fit to be had there.
        #
        # sigma^2 from second differences WITHIN a phase only: the step->
        # relax transition is a genuine kink in the signal (power drops to
        # zero), and one boundary second difference would swamp a whole
        # night of sensor noise.
        #
        # D2-07: the plant's OWN curvature is removed first. A second
        # difference of a smooth exponential is h^2*T'', not zero, and
        # within a phase Q is constant so T'' = -(UA/C)*T' -- a quantity the
        # first pass already estimated. Left in, that curvature is read as
        # sensor noise: it triggered the errors-in-variables correction on
        # perfectly clean data (measured: the noise-free UA null moved from
        # +0.0000 to -0.0002) and, on a house whose response is genuinely
        # curved, it is what the refusal gate would fire on.
        k_hat = max(float(pass1[0]), 0.0)
        sigma2 = 0.0
        d2_all = []
        for i in range(1, len(usable) - 1):
            if usable[i - 1].phase == usable[i].phase == usable[i + 1].phase:
                h_prev = utc_elapsed_seconds(
                    usable[i].when, usable[i - 1].when
                ) / 3600.0
                if h_prev <= 1e-6:
                    continue
                curvature = (
                    -k_hat
                    * h_prev
                    * (usable[i + 1].room_temp - usable[i - 1].room_temp)
                    / 2.0
                )
                d2_all.append(
                    usable[i + 1].room_temp
                    - 2.0 * usable[i].room_temp
                    + usable[i - 1].room_temp
                    - curvature
                )
        if len(d2_all) >= 3:
            sigma2 = float(
                np.sum(np.square(d2_all)) / (6.0 * len(d2_all))
            )
        n_rows = float(len(rows))
        x1_spread2 = float(np.var(a[:, 0])) * n_rows / max(n_rows - 1.0, 1.0)
        if sigma2 > 0.0 and sigma2 > x1_spread2 / 9.0:
            return SysIdResult(
                completed=False,
                reason="sensor noise dominates the excursion",
            )
        # --- end correction; solve via normal equations ---------------------
        # Column equilibration before the normal-equation solve: the columns
        # live at wildly different scales (delta ~20, power ~10, constant 1,
        # elapsed hours ~2), and an explicit Gram of that is needlessly
        # ill-conditioned in float64. Normalising each column by its own
        # norm keeps the solve honest; the correction and prior terms are
        # applied in the SAME scaled units.
        #
        # D2-07: the data weight enters only as a ratio against the prior's
        # weight, so the solve carries the RATIO s_noise/prior_sd: clean data
        # out-weighs the prior and recovers the truth exactly, with no floor on
        # s_noise (a 1e-3 floor moved a noise-free window's UA by -1.58 %) and
        # no 1e9 to make the solve singular.
        col_scale = np.maximum(
            np.sqrt(np.mean(np.square(a), axis=0)), 1e-12
        )
        a_s = a / col_scale
        gram = a_s.T @ a_s
        rhs = a_s.T @ b
        if sigma2 > 0.0:
            gram[0, 0] -= n_rows * sigma2 / (col_scale[0] ** 2)
            rhs[0] -= sigma2 * float(np.sum(1.0 / dts)) / col_scale[0]
        # The prior enters as its own pseudo-observation, exactly as the
        # stacked row did -- same algebra, normal-equation form, weighed
        # against the data through ``prior_rel = s_noise / prior_sd`` below.
        #
        # D2-07: the right-hand side term had one factor of col_scale[2] too
        # many, which is not a scaling nicety -- it made the prior pull the
        # intercept toward prior_icpt/col_scale[2], i.e. toward ZERO gains,
        # the exact thing the comment above says it exists not to do. On the
        # D7-01 harness's first-order positive control that alone moved the
        # identified UA from -8.06 % to -16.21 %.
        prior_rel = s_noise / prior_sd
        gram[2, 2] += (prior_rel / col_scale[2]) ** 2
        rhs[2] += (prior_rel / col_scale[2]) * prior_rel * prior_icpt
        # The drift column's own shrinkage prior, mean zero. Its coefficient
        # is (UA/C)·d, so the width in coefficient units is the configured
        # drift width times the slope the first pass already found (clamped
        # to the plausible time-constant band, because a wild first pass must
        # shrink the drift harder, never less).
        k_prior = float(np.clip(k_hat, 1.0 / 200.0, 1.0 / 0.1))
        drift_sd = k_prior * max(
            self.config.sensor_drift_prior_c_per_h, 1e-6
        )
        drift_rel = s_noise / drift_sd
        gram[3, 3] += (drift_rel / col_scale[3]) ** 2
        try:
            solution = np.linalg.solve(gram, rhs)
            rank = n_cols
        except np.linalg.LinAlgError:
            solution = None
        if solution is not None:
            # Undo the column scaling on the coefficients.
            solution = solution / col_scale
        if solution is None or not np.all(np.isfinite(solution)) or rank < n_cols:
            # The constant cannot be separated (e.g. ΔT barely moved, so
            # the delta column is itself nearly constant). Fall back to
            # the two-column fit rather than discarding the experiment.
            a = a[:, :2]
            try:
                solution, _, rank, _ = np.linalg.lstsq(
                    a, b, rcond=None
                )
            except np.linalg.LinAlgError:
                return SysIdResult(completed=False, reason="fit failed")
            if rank < 2:
                # Both regressors moved together, so they cannot be
                # separated. This is exactly the ambiguity the experiment
                # exists to break: the step was too small or too short.
                return SysIdResult(
                    completed=False,
                    reason="step gave insufficient excitation",
                )
            gains_kw = None
            drift_c_per_h = None

        ua_over_c, one_over_c = float(solution[0]), float(solution[1])
        if one_over_c <= 1e-6 or ua_over_c <= 1e-6:
            return SysIdResult(completed=False, reason="fit gave implausible signs")

        capacity = 1.0 / one_over_c
        ua = ua_over_c * capacity
        tau = 1.0 / ua_over_c
        # #1410: the adopted parameter's own interval; the one-state model is
        # linear, so the profile interval coincides with the linearized one.
        ua_profile_halfwidth = _one_state_ua_halfwidth(
            solution, gram, col_scale, s_noise, a
        )
        if solution.shape[0] >= 4:
            # rate carries (UA/C)·d on the centred elapsed column, so the
            # sensor's drift falls straight out of the ratio.
            drift_c_per_h = float(solution[3]) / ua_over_c
        if solution.shape[0] >= 3:
            # The intercept holds G/C + d·(1 + (UA/C)·t̄) once the elapsed
            # column is centred at t̄; the free heat is what is left of it
            # after the sensor's own drift is taken back out.
            gains_over_c = float(solution[2])
            if drift_c_per_h is not None:
                gains_over_c -= drift_c_per_h * (1.0 + ua_over_c * t_mean)
            gains_kw = gains_over_c * capacity
            # Sanity bound: a hair of negative gains is regression noise and
            # clips to zero; far outside the band means the "constant" was a
            # drifting contaminant (sun through a window, a door), and a fit
            # whose intercept is absorbing an unmodelled input has no claim
            # on the other two coefficients either.
            if not (-0.5 <= gains_kw <= 2.0):
                # Rejecting, not clipping: a triple whose intercept was
                # clipped no longer satisfies the regression it came from,
                # so UA and C would carry the unclipped intercept's bias.
                return SysIdResult(
                    completed=False,
                    reason="fitted gains outside plausible bounds",
                )
            gains_kw = float(np.clip(gains_kw, 0.0, 2.0))

        # Confidence from how well the fit explains the data, tempered by how
        # much data there was.
        confidence, _ = _r2_confidence(b - a @ solution, b, len(rows))
        # The intercept's identifiability scales with how far ΔT actually
        # moved, which R² cannot see (a flat fit explains flat data well):
        # the excursion, with the fitted drift's own ramp taken out, over the
        # default comfort allowance that caps it (DEFAULT_MAX_EXCURSION_C).
        deltas = -a[:, 0]
        if drift_c_per_h is not None and a.shape[1] >= 4:
            deltas = deltas - drift_c_per_h * a[:, 3]
        excursion = float(np.max(deltas) - np.min(deltas)) if len(deltas) else 0.0
        confidence *= _excursion_weight(excursion)
        # D2-03: the drift ridge (sensor_drift_prior_c_per_h) pulls the fitted
        # drift short of a real ramp once 0.02 °C of sensor noise is present,
        # so `excursion` is part plant, part uncorrected drift. A window cannot
        # separate them where the drift's own span is a large share of that
        # movement, so the weight is tempered by the share. The settle
        # cross-check below skips exactly these fits (D2-14).
        if drift_c_per_h is not None and a.shape[1] >= 4 and excursion > 1e-9:
            t_span = float(np.max(a[:, 3]) - np.min(a[:, 3]))
            drift_span = abs(float(drift_c_per_h)) * t_span
            confidence *= float(np.clip(
                (excursion - drift_span) / excursion, 0.0, 1.0
            ))
        # D2-01's gate half: the residual noise against the rate signal, the
        # spread of the target column, since a noisy window can still look
        # self-consistent to R². SNR ≥ 4 earns full weight; SNR ≤ 1 none.
        confidence *= _snr_weight(b, s_noise)

        if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):
            return SysIdResult(
                completed=False, reason="fitted parameters outside plausible bounds"
            )

        # R3-D2-03: a drift the ridge shrank to ~0 leaves its ramp in UA
        # under clean rate residuals. The tell is a settle of three rows or
        # more whose own (Q+G)/ΔT disagrees with the fit.
        if (
            drift_c_per_h is not None
            and abs(drift_c_per_h) < self.config.sensor_drift_prior_c_per_h
            and gains_kw is not None
        ):
            settle = [s for s in usable if s.phase == PHASE_SETTLING]
            if len(settle) >= 3:
                last = settle[-1]
                den = last.room_temp - last.outdoor_temp
                if abs(den) > 1e-6:
                    ua_ss = (last.power_kw + gains_kw) / den
                    if ua_ss > 0.0 and abs(ua_ss - ua) / ua > 0.10:
                        return SysIdResult(
                            completed=False,
                            reason="the settle's own heat loss disagrees with the fit",
                        )

        return SysIdResult(
            completed=True,
            time_constant_hours=tau,
            heat_loss_kw_per_c=ua,
            thermal_mass_kwh_per_c=capacity,
            internal_gains_kw=gains_kw,
            sensor_drift_c_per_h=drift_c_per_h,
            ua_profile_halfwidth=ua_profile_halfwidth,
            confidence=confidence,
            reason="ok",
        )

    def identify_slab(self) -> SysIdResult:
        """Fit the two-state plant ``(UA, C_r, G)`` with the declared slab pair ``(C_s, k_s)`` trusted.

        Appends the ridge pseudo-observation ``(G - gains_prior_kw) / SLAB_INTERCEPT_PRIOR_SD_KW``
        (UA bias p5/p95 -6.7/+4.2 % vs -91/+112 % unridged at sigma=0.01 C). Omits the one-state
        EIV correction, drift column, and settle cross-check; publishes UA's interval terms
        (profile, prior, told quantities, reading noise, sensor drift) for the +/-10 % adoption
        gate, total capacity ``C_r + C_s``, and re-derived ``slab_mode_tau_hours``.
        A house of radiators alone has no slab: the pair is 0, the rollout is one state, and
        the capacity is ``C_r``. One sensor cannot tell two slabs apart: they share the told pair's factors.
        """
        self._slab_fit_used = True
        if self._slab_pair is None or self._slab_prior is None:
            # Called without an arm-time plant (a harness replaying samples
            # directly): the one-state regression is what the pre-wave tree
            # ran on that path, and it stays what runs there. This is the other
            # harness-only route to ``identify()`` (#1395): production cannot
            # arrive without a plant, so neither branch is a production path.
            self._slab_fit_used = False
            return self.identify()
        usable = self._usable_samples()
        if len(usable) < 6:
            return SysIdResult(completed=False, reason="not enough samples")
        series = _slab_series(usable)
        if series is None:
            return SysIdResult(
                completed=False, reason="not enough usable intervals"
            )
        rooms, _, _, dts, _ = series
        slab_mass, slab_transfer = self._slab_pair
        ua0, cr0 = self._slab_prior
        if bool(np.any((dts <= 1e-3) | (dts > 2.0))):
            # A cadence gap breaks the rollout's state chain, and the answer
            # is NOT the one-state regression: the arm was granted on a
            # DECLARED two-state plant (see _finish), so identify() fits the
            # model class this experiment exists to replace: where the #991
            # predicate passes (heavy_old at k_s x100), a one-state fit of the
            # two-state plant was adopted at +7.29 % UA bias (#1330). The
            # predicate check stays FIRST, its naming right for the slow-slab
            # plants it refuses (#942); the path it admits is refused BY NAME,
            # with a reason about the slab mode that caused it.
            self._slab_fit_used = False
            one_state_ok, one_state_why = slab_mode_one_state_identifiability(
                float(cr0), float(slab_mass), float(slab_transfer), self.config
            )
            if not one_state_ok:
                return SysIdResult(completed=False, reason=one_state_why)
            return SysIdResult(
                completed=False,
                reason=(
                    "cadence gap breaks the two-state rollout on a declared "
                    "plant; the one-state regression is not the model that "
                    "was armed for"
                ),
            )
        told_error = _told_path_error(
            series, (slab_mass, slab_transfer), self._two_zone_plant
        )
        error = told_error(1.0, 1.0)
        residual = _ridged(error, self.config.gains_prior_kw, SLAB_INTERCEPT_PRIOR_SD_KW)
        prior_g = self.config.gains_prior_kw

        # Multi-start over the room-capacity decade: the cost surface has a
        # competing local minimum along C_r (measured while porting: a 3x
        # seed parked at −61 % UA noise-free where the true basin sits at
        # 0), and the declared plant's figures seed only one point of it.
        best_x: np.ndarray | None = None
        best_cost = float("inf")
        for mult in (1.0 / 3.0, 1.0, 3.0):
            x0 = np.array(
                [
                    np.log(max(ua0, 1e-3)),
                    np.log(max(cr0 * mult, 1e-2)),
                    prior_g,
                ]
            )
            x, cost = _lm_solve(residual, x0)
            if cost < best_cost:
                best_x, best_cost = x, cost
        if best_x is None or not bool(np.all(np.isfinite(best_x))):
            return SysIdResult(completed=False, reason="fit failed")
        return replace(
            self._slab_outcome(best_x, rooms, dts, error, slab_mass, slab_transfer, told_error),
            heat_metered=all(s.measured or not s.power_kw > 0.0 for s in usable),
        )

    def _slab_outcome(
        self,
        best_x: np.ndarray,
        rooms: np.ndarray,
        dts: np.ndarray,
        path_error: _PathError,
        slab_mass: float,
        slab_transfer: float,
        told_error: Callable[..., _PathError],
    ) -> SysIdResult:
        """Guard and package the converged two-state fit (the wave's act 2).

        Between the solver and the result, UA's interval terms (profile, prior,
        told quantities, reading noise, sensor drift) are published for the adoption gate, and tau_fast re-derives.
        """
        ua = float(np.exp(best_x[0]))
        room_cap = float(np.exp(best_x[1]))
        gains_kw = float(best_x[2])
        refusal = _slab_refusal(ua, room_cap, gains_kw, slab_mass)
        if refusal is not None:
            return refusal
        gains_kw = float(np.clip(gains_kw, 0.0, 2.0))
        capacity = room_cap + slab_mass
        error = path_error(np.array([best_x[0], best_x[1], gains_kw]))
        prior_g, width = self.config.gains_prior_kw, SLAB_INTERCEPT_PRIOR_SD_KW
        profile_halfwidth = _slab_ua_profile_halfwidth(best_x, path_error, int(rooms.size), prior_g, width)
        prior_halfwidth = _slab_ua_prior_halfwidth(best_x, path_error, prior_g, width)
        noise_halfwidth = _reading_noise_attenuation(rooms, error) + _slab_drift_bias_halfwidth(
            best_x, path_error, dts, prior_g, width
        )
        return SysIdResult(
            completed=True,
            time_constant_hours=capacity / ua,
            heat_loss_kw_per_c=ua,
            thermal_mass_kwh_per_c=capacity,
            internal_gains_kw=gains_kw,
            sensor_drift_c_per_h=None,
            slab_mode_tau_hours=slab_mode_tau_fast(
                room_cap, slab_mass, slab_transfer
            ),
            ua_profile_halfwidth=profile_halfwidth,
            ua_prior_halfwidth=prior_halfwidth,
            ua_told_halfwidth=_slab_ua_told_halfwidth(best_x, told_error, prior_g, width),
            ua_noise_halfwidth=noise_halfwidth,
            confidence=_slab_confidence(rooms, error),
            reason="ok",
        )

    def as_dict(self) -> SysIdView:
        return {
            "phase": self.phase,
            "active": self.active,
            "samples": len(self.samples),
            "last_run": self.last_run.isoformat() if self.last_run else None,
            "kind": self.kind,
            "held": self.held,
            "last_attempt": self.last_attempt.isoformat() if self.last_attempt else None,
            "result": self.result.as_dict(),
        }

    def interval_in_force(self, configured_min: float, now: datetime) -> float:
        """Minutes until the next scheduled update, never longer than the configured ones.

        The experiment's interval while it runs, and for the command it ended on, which is due one like the others."""
        due = experiment_interval(configured_min, PHASE_STEP)
        stands = self._commanded_at is not None and 0.0 <= utc_elapsed_seconds(now, self._commanded_at) < 60.0 * due
        return due if stands else experiment_interval(configured_min, self.phase)

    def state_dict(self) -> dict[str, Any]:
        """Arm-gating fields persisted across restarts (active runs restore armed)."""
        return {"phase": PHASE_ARMED if self.active else PHASE_IDLE, "kind": self.kind,
                "last_run": self.last_run.isoformat() if self.last_run else None,
                "probe_run": self.probe_run.isoformat() if self.probe_run else None,
                "probe_missed": bool(self.probe_missed),
                "last_attempt": self.last_attempt.isoformat() if self.last_attempt else None}

    def restore_state(self, raw: Any, *, now: datetime, config: Any, plant: ThermalParameters, draw: DrawRange) -> None:
        """Restore arm-gating history and re-arm, as its stored kind, an experiment that was active at unload."""
        if not isinstance(raw, Mapping): return
        zone = now.tzinfo
        if (kind := raw.get("kind")) in (KIND_FIT, KIND_PROBE, KIND_SWEEP): self.kind = kind
        if (last_run := stored_instant(raw.get("last_run"), zone)) is not None: self.last_run = last_run
        if (probe_run := stored_instant(raw.get("probe_run"), zone)) is not None: self.probe_run = probe_run
        if isinstance(raw.get("probe_missed"), bool): self.probe_missed = raw["probe_missed"]
        last_attempt = stored_instant(raw.get("last_attempt"), zone)
        if raw.get("phase") == PHASE_ARMED and kind == self.kind and not self.active:
            arm_from_config(self, now, config, plant, 0, draw, sweep=kind == KIND_SWEEP, resume=kind)
        if last_attempt is not None: self.last_attempt = last_attempt


def arm_from_config(
    ident: SystemIdentification, now: datetime, config: Any, plant: ThermalParameters,
    learner_samples: int, draw: DrawRange, sweep: bool = False, *, resume: str | None = None,
) -> bool:
    """Arm ``ident`` from the entry's configuration (the coordinator's one call).

    The switch is the configuration's; the draw store is the probe's only
    where the install can run it (``thermal_model.ceiling_probe_install``).
    ``sweep``: the press was the sweep button's. Its candidate levels are
    the hub's band, which the arbiter maps an experiment's step on, each
    beside the sweep rows the store already holds for it. ``resume``: a stored kind.
    """
    probe = draw if ceiling_probe_install(config) else None
    levels = None if not sweep else tuple(
        (sweep_rows_at(draw, kw), kw)
        for kw in sweep_levels_kw(plant.min_electrical_power, plant.max_electrical_power)
    )
    armed = ident.arm(now, plant=plant, learner_samples=learner_samples, probe=probe, sweep=levels,
                      enabled=config.system_identification_enabled, resume=resume)
    if armed:
        _LOGGER.info(
            "System identification armed (%s); it will start at the next mild, cheap night hour",
            ident.kind,
        )
    return armed


#: ``arm_refusal``'s answer when the options page has the experiment off.
ARM_REFUSED_DISABLED = ArmCause("disabled")


def arm_refusal(
    ident: SystemIdentification, now: datetime, config: Any, plant: ThermalParameters,
    learner_samples: int, draw: DrawRange, sweep: bool = False,
) -> ArmCause | None:
    """``arm_from_config``, answering why nothing was armed (``None``: armed).

    The press that asked must hear a refusal (D10-s1-02): ``ARM_REFUSED_DISABLED``
    with the option off, else the reason ``arm`` published in ``result``, else
    the experiment already running.
    """
    if arm_from_config(ident, now, config, plant, learner_samples, draw, sweep):
        return None
    if not config.system_identification_enabled:
        return ARM_REFUSED_DISABLED
    if ident.active:
        return ArmCause("running")
    reason = ident.result.reason
    return reason if isinstance(reason, ArmCause) and reason.key in ARM_REFUSAL_KEYS else ArmCause("cannot_arm")
