"""Detect an external heat source feeding the tanks, and how confident we are.

Typically a wood furnace tied into the same buffer. Burning electricity to heat
water that is already being heated for free is the single most expensive
mistake the optimizer can make, and nothing else in the integration stops it.

Everything here is inferred from sensors that already exist; no new hardware is
required. Three signals are used:

* the DHW or buffer tank warming while a power meter or a compressor-frequency
  sensor shows the compressor off (with neither, a rise the pump could have
  made itself is evidence of nothing),
* the tank warming faster than the compressor could possibly manage, which
  catches the case where the heat pump happens to be running too,
* an explicit user-provided entity (a flue thermostat, a stove switch), which
  overrides the inference entirely — anyone who has one will trust it more than
  a heuristic, and rightly so.

**The costs are asymmetric, so the detector is deliberately reluctant.**
Wrongly believing a fire is lit means skipping a cheap-hours charge and either
paying peak prices later or running out of hot water. Wrongly missing one costs
a single unnecessary charge. So activation needs several consecutive
confirmations, while release is quicker, and a decay window keeps the state from
flapping as a fire dies down.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any

from .drift import utc_elapsed_seconds
from .const import (
    CONF_HEATER_ON_POWER_METER,
    EXTERNAL_HEAT_FORECAST_MAX_HOURS,
    HEATER_ON_METER_YES,
    TEMPERATURE_UNIT_TO_C,
    WATER_SPECIFIC_HEAT,
    WOOD_TANK_MIN_MARGIN,
)
from .inputs import normalize_power_kw
from .payload import ExternalHeat, ExternalHeatView
from .pump_signals import PumpSignals
from .thermal_model import delivered_heat_kw
from .valve_store import wood_coupled, wood_coupling_kw

if TYPE_CHECKING:
    from .thermal_model import ThermalModel, ThermalParameters, ThermalState

_LOGGER = logging.getLogger(__name__)

#: The evidence line's prefix when the valve outlet reads above the wood top
#: by more than ``WOOD_TANK_MIN_MARGIN``: the clamped law would read that as
#: a full share (R11-D12-wood-plant W1a).
_NO_MIX = "valve outlet hotter than the wood tank top"


#: A flue probe above this reads a fire burning, degC.
EXTERNAL_HEAT_FLUE_ON_C = 30.0
#: A power sensor in the slot reads "on" above this, kW: over a boiler's
#: reported standby draw (31 W, #4001), under any firing boiler's minimum
#: modulation.
EXTERNAL_HEAT_POWER_ON_KW = 0.1


def reading_of(value: float, unit: Any) -> bool | None:
    """The external-heat slot's number read as on/off by its unit (#4001,
    Markus8510), ``None`` where the unit names nothing this slot can read.

    ``value`` is ``InputReader.read``'s, already in model units. A
    temperature is degC whatever the sensor's unit, and is the flue test. A
    power unit is converted to kW and reads on above
    ``EXTERNAL_HEAT_POWER_ON_KW``. No unit reads 1 as on and any other number
    as a flue probe: a unitless wattage cannot be told from a unitless probe.
    An energy or other unit is ``None``.
    """
    if unit is None:
        # A 0/1 flag: 0 is off by the flue test too, so only 1 needs a branch.
        return value == 1.0 or value > EXTERNAL_HEAT_FLUE_ON_C
    if (unit := str(unit).strip()) in TEMPERATURE_UNIT_TO_C:
        return value > EXTERNAL_HEAT_FLUE_ON_C
    # A power unit in kW, or None for an energy or other unit.
    kw = normalize_power_kw(value, unit)
    return None if kw is None else kw > EXTERNAL_HEAT_POWER_ON_KW


def wood_mean_temperature(
    top: float | None, bottom: float | None
) -> float | None:
    """Bulk wood-tank temperature from its probe pair, or ``None`` unsensed.

    One law for the detector's energy estimate and the two-tank model's
    initial state (issue #40): with both probes, the arithmetic mean; with
    only a top probe, a modestly colder bulk than the top reads — a single
    top probe over-reads a stratified tank, and believing it would promise
    heat the tank does not hold.
    """
    if top is None:
        return None
    if bottom is not None:
        return (top + bottom) / 2.0
    return top - 5.0


def wood_surplus_k(
    top: float | None, bottom: float | None, hp_tank: float | None
) -> float | None:
    """How far the wood tank's bulk is over the level the valve draws it from, K.

    Above 0 the wood tank feeds the house. ``None`` without the wood probes or
    the pump tank's temperature.
    """
    mean = wood_mean_temperature(top, bottom)
    if mean is None or hp_tank is None:
        return None
    return mean - (hp_tank + WOOD_TANK_MIN_MARGIN)


@dataclass
class ExternalHeatConfig:
    """Tuning for the detector. Defaults are conservative on purpose."""

    enabled: bool = False
    #: Minimum rise, in °C/h, that counts as "something is heating this tank".
    #: Below this, sensor quantisation and thermosiphon drift dominate.
    min_rise_c_per_h: float = 1.5
    #: A rise this many times faster than the heat pump could deliver is
    #: evidence even while the pump is running.
    capacity_margin: float = 1.6
    #: Consecutive confirming samples before the state turns on. Two intervals
    #: of agreement rules out a single defrost cycle or a sensor spike.
    confirm_samples: int = 2
    #: Consecutive non-confirming samples before it turns off.
    release_samples: int = 2
    #: After release, how long the state keeps fading rather than clearing.
    #: A fire dies down gradually, and re-planning a full charge the instant
    #: the flames drop is exactly the wrong move.
    decay_minutes: float = 90.0
    #: Below this the compressor counts as off.
    idle_power_kw: float = 0.2
    #: Samples further apart than this say nothing about a rate of change.
    #: Sized from the update interval by the caller: with a fixed 1.0 h window
    #: and a 60-minute interval, every sample pair was rejected and the
    #: detector was permanently blind while appearing configured.
    max_sample_hours: float = 1.0
    min_sample_hours: float = 0.05
    #: Volume of the wood-side tank, liters, for bounding how much free heat
    #: a fire can still back (item 28).
    wood_tank_volume_l: float = 500.0


@dataclass
class ExternalHeatObservation:
    """One sampling of the quantities the detector reasons over."""

    now: datetime
    dhw_temp: float | None = None
    buffer_temp: float | None = None
    #: What the optimizer asked the pump to draw, kW electrical.
    commanded_power_kw: float = 0.0
    #: What the pump actually drew, kW electrical, when a meter exists.
    measured_power_kw: float | None = None
    #: The compressor-frequency sensor's running class, ``None`` without a reading.
    compressor_on: bool | None = None
    #: Fastest rise the heat pump itself could produce in each tank, °C/h.
    dhw_max_rise_c_per_h: float | None = None
    buffer_max_rise_c_per_h: float | None = None
    #: An explicit user entity: ``True``/``False`` when one is configured.
    override: bool | None = None
    #: Wood-furnace topology sensors (item 28), each ``None`` when the entity
    #: is unconfigured or its reading is stale — a stalled hot sensor would
    #: look like an indefinite free fire, so staleness maps to absence.
    outlet_temp: float | None = None
    wood_top: float | None = None
    wood_bottom: float | None = None
    #: The heat-pump tank temperature, the cold side of the mix.
    hp_tank_temp: float | None = None
    #: Current space-heating demand, kW thermal, for scaling the displacement
    #: into an absolute free-heat figure.
    space_demand_kw: float | None = None
    #: A tank's rise that is not evidence of outside heat this interval
    #: (R11-D12-wood-plant W6): the pump's own electric heat or a cooling
    #: mode warms it with the compressor off. See :func:`refused_rises`.
    dhw_rise_refused: bool = False
    buffer_rise_refused: bool = False
    #: The plant and the pump's heat now, kW, from which the joined tanks'
    #: coupling into the wood tank is priced (``valve_store.wood_coupling_kw``);
    #: ``None``: no plant given or no heat known, so no pump-origin heat.
    plant: ThermalParameters | None = None
    pump_heat_kw: float | None = None

    def pump_idle(self, idle_kw: float) -> bool | None:
        """Whether the compressor is off, or ``None`` when nothing measured says.

        Only a measurement answers "off": the meter, else the compressor
        frequency. A plan that commands nothing does not, because a heat pump
        running on its own internal logic heats the tank all the same. A plan
        that commands a draw still reads as running.
        """
        if self.measured_power_kw is not None:
            return self.measured_power_kw <= idle_kw
        if self.compressor_on is not None:
            return not self.compressor_on
        return False if self.commanded_power_kw > idle_kw else None


def pump_origin_after(prev_kwh: float, prev_e: float | None, e: float, coupling_kw: float, dt_h: float) -> float:
    """The pump-origin share of the wood tank's energy: debited pro rata with
    the tank's own energy, credited with the coupling heat, held to ``[0, e]``."""
    if prev_e is not None and 0.0 < prev_e and e < prev_e:
        prev_kwh *= e / prev_e
    return min(max(prev_kwh + coupling_kw * dt_h, 0.0), e)


def fire_share_of(pump_origin_kwh: float, e: float) -> float:
    """The fire's share of the wood tank's energy, ``[0, 1]``; 1 when empty."""
    return min(max(1.0 - pump_origin_kwh / e, 0.0), 1.0) if e > 0.0 else 1.0


def refused_rises(signals: PumpSignals, disinfecting: bool | None) -> dict[str, bool]:
    """Which tank rises are no evidence of outside heat, as observation fields.

    Each input acts only on evidence (``None`` is none, as in
    ``PumpElectricHeat``), so an install configuring none of them reads both
    rises as before. The hot-water rise is refused while the tank's booster
    element or a disinfection program heats it. The buffer rise is refused
    while the space circuit's backup element runs. Each element warms its
    tank with the compressor commanded off, and faster than the compressor
    could. The buffer rise is also refused while the pump is observed cooling
    (the condition of ``FREEZE_COOLING``): an idle cooled buffer warms toward
    room temperature. The hot-water rise still counts then.
    """
    heat = signals.electric_heat
    return {
        "dhw_rise_refused": heat.dhw_booster is True or disinfecting is True,
        "buffer_rise_refused": heat.backup_heater is True or (signals.mode_observed and signals.mode.cooling),
    }


@dataclass
class ExternalHeatState:
    """What the detector currently believes, and why."""

    active: bool = False
    #: Between 0 and 1. Full while confirmed, decaying after release.
    confidence: float = 0.0
    fading: bool = False
    source: str = "none"
    evidence: list[str] = field(default_factory=list)
    since: datetime | None = None
    last_active: datetime | None = None
    #: Observed rise rates, published so a user can check the reasoning.
    dhw_rise_c_per_h: float | None = None
    buffer_rise_c_per_h: float | None = None
    #: How much of the space-heating load the furnace currently covers, 0-1.
    #: A separate field from ``confidence`` on purpose: confidence means "how
    #: recently", this means "how much", and the two must not be conflated.
    displacement: float = 0.0
    #: The displacement scaled to kW thermal, when demand is known.
    free_heat_kw: float = 0.0
    #: Sensible energy left in the wood tank above the useful floor, kWh.
    #: ``None`` when the tank pair is not sensed.
    wood_energy_kwh: float | None = None
    #: Part of ``wood_energy_kwh`` that came from the pump, kWh, and the
    #: fire's share of it; 0 and 1 unless the tanks are joined.
    pump_origin_kwh: float = 0.0
    fire_share: float = 1.0

    def heating(self) -> bool:
        """Whether the external source heats the house now: a fire active or
        fading, any displacement, or any free heat. The savings settlement
        calibrates a wood house from the intervals this reads False."""
        return self.active or self.fading or self.displacement > 0.0 or self.free_heat_kw > 0.0

    def as_dict(self, block_ignored: bool | None = None) -> ExternalHeat:
        """``block_ignored`` is published only when given (the #3862 switch on),
        so an install that never touches the switch publishes what it did."""
        out: ExternalHeat = {
            "active": self.active,
            "confidence": round(self.confidence, 2),
            "fading": self.fading,
            "source": self.source,
            "evidence": list(self.evidence),
            "since": self.since.isoformat() if self.since else None,
            "dhw_rise_c_per_h": (
                round(self.dhw_rise_c_per_h, 2)
                if self.dhw_rise_c_per_h is not None
                else None
            ),
            "buffer_rise_c_per_h": (
                round(self.buffer_rise_c_per_h, 2)
                if self.buffer_rise_c_per_h is not None
                else None
            ),
        } | self._displacement_dict()
        if block_ignored is not None:
            out["block_ignored"] = block_ignored
        return out

    def _displacement_dict(self) -> ExternalHeat:
        """The item-28 fields, present only when the topology produces them.

        Conditional so that a configuration without the wood-furnace sensors
        publishes exactly the dictionary it always did — the golden captures
        of the coordinator's data hold every existing install to that.
        """
        out: ExternalHeat = {}
        if self.displacement > 0.0 or self.free_heat_kw > 0.0:
            out["displacement"] = round(self.displacement, 2)
            out["free_heat_kw"] = round(self.free_heat_kw, 2)
        if self.wood_energy_kwh is not None:
            out["wood_energy_kwh"] = round(self.wood_energy_kwh, 1)
        if self.fire_share < 1.0:
            out["fire_share"] = round(self.fire_share, 3)
            out["pump_origin_kwh"] = round(self.pump_origin_kwh, 1)
        return out


def account_provenance(
    e: float | None, pump_origin_kwh: float, prev: tuple[datetime, float] | None, obs: ExternalHeatObservation,
    max_sample_h: float = 1.0,
) -> tuple[float, float, tuple[datetime, float] | None]:
    """Split the wood tank's energy ``e`` into pump-origin and fire-origin
    (R11-OWNER-TWO-TANK-COUPLING-COP): ``(pump-origin kWh, fire share, next
    anchor)``. Separate tanks, or no tank energy: nothing pump-origin, share 1.
    An unknown coupling credits nothing and keeps the rest."""
    anchor = None if e is None else (obs.now, e)
    dt_h = 0.0 if prev is None else utc_elapsed_seconds(obs.now, prev[0]) / 3600.0
    if not 0.0 < dt_h <= max_sample_h:
        dt_h, prev = 0.0, None
    coupling = wood_coupling_kw(obs.plant, obs.pump_heat_kw, obs.buffer_temp,
                                wood_mean_temperature(obs.wood_top, obs.wood_bottom), dt_h or 1.0)
    if e is None or not wood_coupled(obs.plant):
        return 0.0, 1.0, anchor
    origin = pump_origin_after(pump_origin_kwh, None if prev is None else prev[1], e, coupling or 0.0, dt_h)
    return origin, fire_share_of(origin, e), anchor


def _split_wood_energy(
    e: float | None, held: tuple[float, float], prev: tuple[datetime, float] | None, obs: ExternalHeatObservation,
    max_sample_h: float = 1.0,
) -> tuple[float, float, tuple[datetime, float] | None]:
    """:func:`account_provenance`, except that an unread joined tank keeps its ``held`` split and its anchor."""
    if e is None and wood_coupled(obs.plant):
        return *held, prev
    return account_provenance(e, held[0], prev, obs, max_sample_h)


def element_metered(config: Mapping[str, Any], measured_kw: float | None) -> bool:
    """Whether an electric element beside the pump would show on the meter: it
    reads, and the household has said that the heater is on it. An empty answer
    is no answer: an element nobody mentioned would pass for outside heat."""
    return measured_kw is not None and config.get(CONF_HEATER_ON_POWER_METER) == HEATER_ON_METER_YES


def max_pump_rise(
    detector: ExternalHeatDetector, model: ThermalModel, state: ThermalState, tank: str, measured_kw: float | None, metered: bool
) -> float | None:
    """Fastest the heat pump, and an element the meter reads over its maximum, could warm a tank, °C/h.

    No pump outruns its own heat into a known volume, at the COP of the water
    the rise began from: an external source shows even while the compressor
    runs. Where no meter would show an element (not ``metered``), at the
    outdoor temperature's, which leaves it room.
    """
    params, dhw = model.params, tank == "dhw"
    capacity = params.dhw_store.capacity_kwh_per_c if dhw else params.buffer_tank_thermal_mass
    if capacity <= 1e-6:
        return None
    water = detector.rise_start_c(tank, state.dhw_temperature if dhw else state.buffer_tank_temperature)
    cop = model.marginal_cop(state.outdoor_temperature, tank if metered else "room", water, params.ambient_humidity)
    beside_kw = max(0.0, (measured_kw or 0.0) - params.max_electrical_power)
    return float((delivered_heat_kw(params, cop, params.max_electrical_power) + beside_kw) / capacity)


class ExternalHeatDetector:
    """Hysteretic detector with a decay tail."""

    def __init__(self, config: ExternalHeatConfig | None = None) -> None:
        self.config = config or ExternalHeatConfig()
        self.state = ExternalHeatState()
        self._confirmations = 0
        self._releases = 0
        #: Each tank's last sample, by the store it heats ("dhw", "buffer").
        self._previous: dict[str, tuple[datetime, float]] = {}
        self._prev_wood: tuple[datetime, float] | None = None

    # -- helpers ------------------------------------------------------------

    def _rate(self, tank: str, now: datetime, value: float | None) -> float | None:
        """The tank's rise in °C/h since its last sample, which ``value`` replaces."""
        if value is None:
            return None
        previous, self._previous[tank] = self._previous.get(tank), (now, float(value))
        if previous is None:
            return None
        dt_h = utc_elapsed_seconds(now, previous[0]) / 3600.0
        if dt_h < self.config.min_sample_hours or dt_h > self.config.max_sample_hours:
            return None
        return (float(value) - previous[1]) / dt_h

    def rise_start_c(self, tank: str, now_c: float) -> float:
        """The water the tank's next rate is measured from, ``now_c`` before a
        first sample: the coolest of a rise, so where a pump is quickest."""
        return self._previous[tank][1] if tank in self._previous else now_c

    # -- main entry point ---------------------------------------------------

    def update(self, obs: ExternalHeatObservation) -> ExternalHeatState:
        """Fold one observation in and return the resulting state."""
        state = self._update_activation(obs)
        self._update_displacement(obs)
        return state

    def _update_activation(
        self, obs: ExternalHeatObservation
    ) -> ExternalHeatState:
        """The boolean question: is something else heating the tanks?"""
        cfg = self.config
        state = self.state

        dhw_rate = self._rate("dhw", obs.now, obs.dhw_temp)
        buffer_rate = self._rate("buffer", obs.now, obs.buffer_temp)
        state.dhw_rise_c_per_h = dhw_rate
        state.buffer_rise_c_per_h = buffer_rate

        if not cfg.enabled:
            self._reset()
            return self.state

        # An explicit entity is authoritative and skips the hysteresis: the
        # user's own sensor is not a guess that needs corroborating.
        if obs.override is not None:
            if obs.override:
                self._activate(obs.now, "entity", ["user entity reports active"])
            else:
                self._deactivate(obs.now, source="entity")
            return self.state

        evidence, undecided = self._collect_evidence(obs, dhw_rate, buffer_rate)

        if evidence:
            self._confirmations += 1
            self._releases = 0
            if self._confirmations >= cfg.confirm_samples or state.active:
                self._activate(obs.now, "inferred", evidence)
                return self.state
            # Not yet confirmed: report the partial evidence without acting on
            # it, so a user can see the detector thinking.
            state.evidence = evidence
            state.source = "pending"
            return self.state

        # A rise nobody can attribute is neither a confirmation nor a release.
        if not undecided:
            self._releases += 1
            self._confirmations = 0
        if state.active and self._releases >= cfg.release_samples:
            self._deactivate(obs.now, source="inferred")
        elif not state.active:
            self._decay(obs.now)
        return self.state

    def _collect_evidence(
        self,
        obs: ExternalHeatObservation,
        dhw_rate: float | None,
        buffer_rate: float | None,
    ) -> tuple[list[str], bool]:
        """The evidence of outside heat, and whether a rise could not be attributed.

        A rise past what the pump can deliver is evidence whether it runs or not;
        a slower one is evidence only with the compressor known to be off.
        """
        cfg = self.config
        undecided = False
        evidence: list[str] = []
        idle = obs.pump_idle(cfg.idle_power_kw)

        for name, rate, ceiling, refused in (
            ("DHW tank", dhw_rate, obs.dhw_max_rise_c_per_h, obs.dhw_rise_refused),
            ("buffer tank", buffer_rate, obs.buffer_max_rise_c_per_h, obs.buffer_rise_refused),
        ):
            if refused or rate is None or rate < cfg.min_rise_c_per_h:
                continue
            if idle:
                evidence.append(
                    f"{name} rising {rate:.1f} °C/h with the compressor off"
                )
                continue
            if ceiling is not None and ceiling > 0:
                if rate > ceiling * cfg.capacity_margin:
                    evidence.append(
                        f"{name} rising {rate:.1f} °C/h, beyond the "
                        f"{ceiling:.1f} °C/h the heat pump can deliver"
                    )
            undecided = undecided or idle is None
        return evidence, undecided

    # -- displacement (item 28) --------------------------------------------

    def _update_displacement(self, obs: ExternalHeatObservation) -> None:
        """How much of the space load the furnace covers right now.

        The valve outlet is the only sensor that measures what the house
        actually receives; with the two tank temperatures either side of the
        mix it identifies the mixing fraction directly:
        ``f = (T_outlet − T_hp) / (T_wood − T_hp)``.

        Deliberately reluctant, like everything else here: the displacement
        is zero unless a fire is active or fading (lighting one is human
        behaviour and is never predicted), zero when any needed sensor is
        missing or stale, zero when the wood side is too close to the pump
        side to identify the mix, zero when the outlet reads hotter than the
        wood side by more than that margin (no mix of the two is measured,
        whatever the plumbing), and zero once the wood tank cannot back it.
        """
        state = self.state
        state.evidence = [e for e in state.evidence if not e.startswith(_NO_MIX)]

        # Sensible energy left in the wood tank, when the pair is sensed.
        # The useful floor is the pump-tank side: below that the valve has
        # no reason to prefer wood water. Published even while no fire is
        # active, because "how much is left from the last one" is exactly
        # what a user checks before deciding whether to light another.
        state.wood_energy_kwh = None
        surplus = wood_surplus_k(obs.wood_top, obs.wood_bottom, obs.hp_tank_temp)
        if surplus is not None:
            state.wood_energy_kwh = (
                max(0.0, surplus)
                * self.config.wood_tank_volume_l
                * WATER_SPECIFIC_HEAT
            )

        state.pump_origin_kwh, state.fire_share, self._prev_wood = _split_wood_energy(
            state.wood_energy_kwh, (state.pump_origin_kwh, state.fire_share), self._prev_wood, obs,
            self.config.max_sample_hours)
        state.displacement = 0.0
        state.free_heat_kw = 0.0
        if not (state.active or state.fading):
            return
        if (
            obs.outlet_temp is None
            or obs.hp_tank_temp is None
            or obs.wood_top is None
        ):
            return
        if obs.outlet_temp > obs.wood_top + WOOD_TANK_MIN_MARGIN:
            state.evidence.append(f"{_NO_MIX} ({obs.outlet_temp:.1f} > {obs.wood_top:.1f} °C): no mix is measured")
            return
        denom = obs.wood_top - obs.hp_tank_temp
        if denom < WOOD_TANK_MIN_MARGIN:
            return
        if state.wood_energy_kwh is not None and state.wood_energy_kwh <= 0.0:
            return
        fraction = (obs.outlet_temp - obs.hp_tank_temp) / denom
        state.displacement = min(1.0, max(0.0, fraction))
        if obs.space_demand_kw is not None:
            state.free_heat_kw = state.displacement * max(
                0.0, obs.space_demand_kw
            ) * state.fire_share

    def forecast_free_heat(
        self, n_steps: int, dt_hours: float, tank_modelled: bool = False
    ) -> list[float]:
        """Per-step free-heat forecast for the optimizer, kW.

        Three independent bounds, each of which alone can zero it, because
        the failure is asymmetric — a wrongly promised burn is a cold house
        in winter, hours long:

        * a hard horizon of ``EXTERNAL_HEAT_FORECAST_MAX_HOURS``, whatever
          the detector's own decay says (the DHW suppression's pattern);
        * a linear fade to zero across that horizon, so the tail never
          carries full weight;
        * when the wood tank pair is sensed, the cumulative promise never
          exceeds the energy the tank measurably holds — unless
          ``tank_modelled`` (issue #40): then the tank's stored energy
          enters the solve as its own initial state, and budgeting the
          forecast against it too would count the same heat twice. Rate,
          fade and the hard horizon still apply — they bound the *fire*,
          which is not in any tank yet.
        """
        out = [0.0] * n_steps
        rate = self.state.free_heat_kw
        if rate <= 0.0 or n_steps <= 0 or dt_hours <= 0.0:
            return out
        horizon_steps = min(
            n_steps, int(EXTERNAL_HEAT_FORECAST_MAX_HOURS / dt_hours)
        )
        budget = (
            self.state.wood_energy_kwh
            if self.state.wood_energy_kwh is not None and not tank_modelled
            else float("inf")
        )
        for i in range(horizon_steps):
            fade = 1.0 - i / max(horizon_steps, 1)
            step_kw = rate * fade
            step_kwh = step_kw * dt_hours
            if step_kwh > budget:
                step_kw = max(0.0, budget / dt_hours)
                step_kwh = step_kw * dt_hours
            out[i] = step_kw
            budget -= step_kwh
            if budget <= 0.0:
                break
        return out

    # -- state transitions --------------------------------------------------

    def _activate(self, now: datetime, source: str, evidence: list[str]) -> None:
        state = self.state
        if not state.active:
            state.since = now
            _LOGGER.info(
                "External heat source detected (%s): %s", source, "; ".join(evidence)
            )
        state.active = True
        state.fading = False
        state.confidence = 1.0
        state.source = source
        state.evidence = evidence
        state.last_active = now

    def _deactivate(self, now: datetime, source: str) -> None:
        state = self.state
        if state.active:
            _LOGGER.info("External heat source no longer detected (%s)", source)
            state.last_active = now
        state.active = False
        state.source = source
        state.evidence = []
        state.since = None
        self._decay(now)

    def _decay(self, now: datetime) -> None:
        """Fade confidence after release rather than dropping it cleanly.

        The wood tank pair, when sensed, can only *shorten* this: a tank
        that measurably holds nothing ends the fade immediately (item 28's
        "this fire is spent"), but a tank that still reads warm never
        extends it past the configured window. Believing longer than the
        timer is the expensive failure direction, so measurement is allowed
        to argue for less trust and never for more.
        """
        state = self.state
        cfg = self.config
        spent = state.wood_energy_kwh is not None and state.wood_energy_kwh <= 0.0
        if spent or state.last_active is None or cfg.decay_minutes <= 0:
            state.confidence = 0.0
            state.fading = False
            return
        elapsed = utc_elapsed_seconds(now, state.last_active) / 60.0
        if elapsed < 0.0:  # the clock was set back: the fade starts again, and never outlasts its window
            state.last_active, elapsed = now, 0.0
        remaining = max(0.0, 1.0 - elapsed / cfg.decay_minutes)
        state.confidence = remaining
        state.fading = remaining > 0.0

    def _reset(self) -> None:
        self.state.active = False
        self.state.confidence = 0.0
        self.state.fading = False
        self.state.source = "disabled"
        self.state.evidence = []
        self.state.since = None
        self.state.displacement = 0.0
        self.state.free_heat_kw = 0.0
        self._confirmations = 0
        self._releases = 0

    # -- consumers ----------------------------------------------------------

    @property
    def suppressing(self) -> bool:
        """Whether the optimizer should hold off on electric heating.

        True while active and for the whole decay window afterwards. Coming
        back immediately when the fire dies would re-plan a full charge at
        whatever the price happens to be, which is the behaviour the decay
        exists to prevent.
        """
        return self.state.active or self.state.fading



def ignore_effective(detector: ExternalHeatDetector, ignored: bool) -> bool:
    """Whether the #3862 switch lifts the block: on, with detection enabled."""
    return ignored and detector.config.enabled


def blocking(detector: ExternalHeatDetector, ignored: bool) -> bool:
    """``suppressing`` unless the switch lifts it; the learning freeze reads the raw one."""
    return detector.suppressing and not ignore_effective(detector, ignored)


def view(detector: ExternalHeatDetector, ignored: bool) -> ExternalHeatView:
    """The published detection; ``block_ignored`` only while the switch is on."""
    effective = ignore_effective(detector, ignored) if ignored else None
    return {
        "external_heat_active": detector.state.active,
        "external_heat_suppressing": blocking(detector, ignored),
        "external_heat": detector.state.as_dict(effective),
    }
