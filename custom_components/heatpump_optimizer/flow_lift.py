"""How far the real supply water sits from the model's own curve (#1067).

``ThermalModel.compute_cop`` has always taken a ``flow_temp``, and the only
value ever passed to it is the buffer tank's temperature, gated on
``cop_flow_carnot`` -- which is on only while a mixing valve throttles. On a
direct plant, a monoblock feeding the emitters with no buffer and no valve,
that term is therefore never applied at all. The efficiency learner then
attributes the entire commanded-versus-measured ratio to ``cop_scale``
whatever lift the machine was actually working at, so the one multiplier every
plan's cost runs through walks with the weather: cold weather asks the curve
for hotter water, the machine returns a lower COP for a physical reason the
model was not told about, and ``cop_scale`` absorbs it as if the pump had
degraded.

What this module measures is the difference between the two things that can be
known: the supply temperature the plant actually ran at, and the supply
temperature this model's OWN weather-compensation curve implies for the same
outdoor temperature. Their difference is a bias in kelvin -- an installer
offset, a curve set steeper or flatter than the model's, a fixed-setpoint
plant that ignores weather altogether -- and it is exactly what has to be known
before a lift can be applied to a horizon.

Deliberately not a controller and deliberately not priced. This half of #1067
learns the bias and reports it; applying it to what the solver prices is
W1067-G3's, behind its own flag. The two halves must agree about what "the
curve" is, which is why :func:`curve_supply_temp` exists and is the only place
in the integration that answers that question.

Kept free of Home Assistant imports so it can be unit-tested directly, like
``freq_control`` and ``pump_signals``.
"""
from __future__ import annotations

import copy
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

import numpy as np

from .const import (
    CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
    CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
)
from .valve_store import CHARGE_OFFSET_MIN_K, COUPLING_SPREAD_PRIOR_K, charging_outlet_c, tanks_coupled

if TYPE_CHECKING:
    from datetime import datetime

    from .external_heat import ExternalHeatState
    from .thermal_model import ThermalModel, ThermalParameters, ThermalState

#: Weeks-scale EWMA once the bias is seeded. The same alpha the kW-per-Hz map
#: uses, for the same reason: a curve offset is a property of the
#: installation, so a single odd interval must not move it far.
FLOW_BIAS_ALPHA = 0.1
#: Plain mean until this many samples, then the EWMA. The COP baseline's
#: lesson, repeated in ``freq_control.FrequencyMap``: an EWMA seeded from one
#: outlier distorts its own estimate for dozens of folds afterwards.
FLOW_BIAS_MIN_SAMPLES = 5
#: How far BELOW the curve the bias may travel, in kelvin.
#:
#: A plant running under the model's curve is one whose emitters need less
#: than the model thinks; past 15 K under it the supply would be colder than
#: the room it heats, which is a probe in the wrong pipe rather than a curve.
#: The clamp bounds the ESTIMATE, not the sample.
FLOW_BIAS_CLAMP_K = 15.0
#: The hottest supply a direct heat-pump plant runs at, degC, and therefore
#: how far ABOVE the curve the bias may travel: up to this supply, measured
#: against the curve of the sample it was learned from (D2-s2-02).
#:
#: The upper bound used to be the same 15 K, argued against a curve asking
#: 35 C. The model's own curve (``curve_supply_temp``, an emitter UA backed
#: out of the nameplate at a 15 K design spread) asks 22-28 C of the default
#: houses, so a plant at 40/45/50 C sat 17-27 K above it, pinned the bias at
#: the clamp and was priced at a supply it never ran: COP overstated up to
#: 37 %. Sized against the supply itself, the bound holds every real plant,
#: and the readings no plant produces -- degF adopted raw, a flue or DHW
#: probe in the supply slot -- are refused as samples instead of absorbed.
FLOW_SUPPLY_MAX_C = 75.0


def read_water_temps(reader: Any) -> tuple[float | None, float | None]:
    """This cycle's (supply, return) water temperatures in degC, or ``None``.

    The sibling of ``pump_signals.read_electric_heat``, and read with the
    generic :meth:`~.inputs.InputReader.read` for the same reason every other
    plant temperature is: it applies the entity's own unit (#961, so a US
    instance reporting degF is converted rather than adopted at face value)
    and the horizon in ``INPUT_MAX_AGE_MINUTES``, and it records both slots in
    this cycle's ``InputHealth`` with their entity id and problem. A slot
    nobody can read is therefore visible in the diagnostics; it just does not
    act, which is ``pump_signals``' rule and applies here unchanged.
    """
    supply = reader.read(CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY)
    returned = reader.read(CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)
    return (
        supply.value if supply.ok else None,
        returned.value if returned.ok else None,
    )


def curve_supply_temp(
    model: Any, outdoor_temp: float, indoor_target: float
) -> float | None:
    """The supply temperature this model's weather curve implies, in degC.

    THE one answer to "what is the curve", for both halves of #1067. The bias
    below is learned as a residual against whatever this returns, and W1067-G3
    must apply the lift against exactly the same curve -- a second expression
    of it, however faithful on the day it was written, is a bias learned
    against one curve and spent against another.

    It is ``ThermalModel.flow_target_for_indoor``, reused rather than
    re-derived: that is already the conversion ``simulate_step``
    bounds a dumb valve's delivery with, and it follows the learned heat-loss
    scale, so the curve tracks the house the model has learned rather than the
    one it was configured with. On the nameplate emitters: the evidence moves neither the pump's fallback nor its bias.

    ``None`` for an unusable input rather than a number: a non-finite outdoor
    temperature must produce no sample, not a sample the clamp then absorbs.
    """
    if not np.isfinite(outdoor_temp) or not np.isfinite(indoor_target):
        return None
    curve = float(model.flow_target_for_indoor(indoor_target, outdoor_temp, nameplate=True))
    return curve if np.isfinite(curve) else None


#: The space charging offset's prior, K: the outlet over the buffer it charges,
#: where a supply probe exists but has not yet given FLOW_BIAS_MIN_SAMPLES samples.
#: With no supply probe the offset is 0 (the owner's ruling OD1): an unmeasured
#: spread is not priced.
CHARGE_OFFSET_SPACE_PRIOR_K = 5.0
#: Hot water through a jacket or coil (a separate tank, a wood coil): the usual
#: exchanger approach at rated heat, K. A combi store is charged directly and takes
#: the space prior.
CHARGE_OFFSET_COIL_PRIOR_K = 10.0
#: The learned offsets' bounds, K: the space and the hot-water median.
CHARGE_OFFSET_SPACE_MAX_K = 15.0
CHARGE_OFFSET_DHW_MAX_K = 25.0
#: A hot-water sample with the supply this close to the pump's maximum outlet,
#: K, is dropped: the outlet is held at the ceiling there, not at an offset.
CHARGE_CEILING_BAND_K = 2.0
#: How many recent samples the median is taken over: a day of 15-minute cycles.
CHARGE_OFFSET_WINDOW = 96


def _stored_window(data: Any, high: float) -> list[float]:
    """A stored sample window; empty unless it is a list of finite numbers in [0, ``high``].

    Text is refused as a list and as a sample: a string iterates as its
    characters, so ``"12"`` would read as the samples 1 and 2.
    """
    if not isinstance(data, list) or not all(
            isinstance(x, (int, float)) and not isinstance(x, bool) and 0.0 <= x <= high for x in data):
        return []
    return [float(x) for x in data[-CHARGE_OFFSET_WINDOW:]]


def charge_offset_priors(supply: bool, p: ThermalParameters) -> tuple[float, float]:
    """``(space, hot water)`` charging offsets, K, before any sample, for an
    install with (``supply``) or without a supply probe.

    Both 0 with no supply probe, but a configured pump ceiling opts the hot
    water into the taper at its documented default."""
    space = CHARGE_OFFSET_SPACE_PRIOR_K if supply else 0.0
    if not supply and p.pump_max_outlet_c is None:
        return space, 0.0
    return space, CHARGE_OFFSET_SPACE_PRIOR_K if p.one_store else CHARGE_OFFSET_COIL_PRIOR_K  # no coil between the pump and one store


@dataclass
class ChargeOffset:
    """The pump's outlet above the store it charges, learned as the median of
    (supply - store) over charging samples; the prior below
    FLOW_BIAS_MIN_SAMPLES of them."""

    max_k: float
    samples: list[float] = field(default_factory=list)

    def observe(self, supply: float | None, store: float | None, returned: float | None = None,
                ceiling_c: float | None = None) -> None:
        """Fold one charging sample. Dropped: a missing or non-finite reading,
        a supply not above the return (the pump is not delivering), a
        supply within CHARGE_CEILING_BAND_K of the pump's ceiling, and a
        lead outside [0, FLOW_SUPPLY_MAX_C], which :meth:`restore` refuses."""
        if supply is None or store is None or not np.isfinite(supply) or not np.isfinite(store):
            return
        if returned is not None and not supply > returned:
            return
        if ceiling_c is not None and supply >= ceiling_c - CHARGE_CEILING_BAND_K:
            return
        lead = float(supply) - float(store)
        if 0.0 <= lead <= FLOW_SUPPLY_MAX_C:
            self.samples = (self.samples + [lead])[-CHARGE_OFFSET_WINDOW:]

    def offset_k(self, prior_k: float) -> float:
        """The learned median, clipped to [0, max_k]; ``prior_k`` until enough samples."""
        if len(self.samples) < FLOW_BIAS_MIN_SAMPLES:
            return prior_k
        return float(np.clip(np.median(self.samples), 0.0, self.max_k))

    def as_dict(self) -> list[float]:
        """The sample window, rounded, for the learning store."""
        return [round(x, 3) for x in self.samples]

    def restore(self, data: Any) -> None:
        """Load a stored window whole, or leave the learner empty, at its prior."""
        self.samples = _stored_window(data, FLOW_SUPPLY_MAX_C)


def coupling_phi_sample(c_w_kwh_k: float, d_wood_k_per_h: float, q_wood_loss_kw: float, wood_draw_kw: float,
                        pump_heat_kw: float, spread_k: float, outlet_c: float, wood_c: float) -> float | None:
    """The share of the pump's flow crossing into the wood tank over one interval:
    the heat the tank gained (stored, plus lost, plus drawn) over the pump's
    heat per kelvin of spread times the outlet's lead over the tank.
    ``None`` where that denominator is not positive or an input is non-finite."""
    args = (c_w_kwh_k, d_wood_k_per_h, q_wood_loss_kw, wood_draw_kw, pump_heat_kw, spread_k, outlet_c, wood_c)
    if not all(np.isfinite(args)):
        return None
    denom = pump_heat_kw / spread_k * (outlet_c - wood_c)
    if not denom > 0.0:
        return None
    return float((c_w_kwh_k * d_wood_k_per_h + q_wood_loss_kw + wood_draw_kw) / denom)



def coupling_sample(
    p: ThermalParameters, model: ThermalModel, state: ThermalState, power_kw: float, heat_kw: float,
    wood_rate: tuple[float, float],
) -> float | None:
    """This interval's ``coupling_phi_sample`` for joined tanks: the wood tank's
    measured rate, its loss and the valve's draw from it as the model's own step
    takes them at the measured state; None for separate tanks or no wood reading."""
    if not (tanks_coupled(p) and p.two_tank_modelled) or state.wood_tank_temperature is None:
        return None
    dt_h, d_wood = wood_rate
    probe = copy.copy(model)  # the step's scratch figures stay off the live model
    probe.simulate_step(state, power_kw, state.outdoor_temperature, dt_hours=dt_h, measured_heat_kw=heat_kw)
    offset = p.charge_offset_space_k
    return coupling_phi_sample(
        p.wood_tank_thermal_mass, d_wood, probe._step_wood_loss_kw, probe._step_wood_draw_kw, heat_kw,
        offset if offset >= CHARGE_OFFSET_MIN_K else COUPLING_SPREAD_PRIOR_K,
        charging_outlet_c(state.buffer_tank_temperature, offset, p.pump_max_outlet_c), state.wood_tank_temperature)

#: A wood-tank reading older than this, hours, no longer anchors a rate.
COUPLING_ANCHOR_MAX_H = 1.0


@dataclass
class CouplingShare:
    """The share of the pump's flow that crosses into the wood tank, learned as
    the median of the interval samples (clipped to [0, 1]); None below
    FLOW_BIAS_MIN_SAMPLES of them, where the capacity share is the prior."""

    samples: list[float] = field(default_factory=list)
    #: The previous fold's ``(timestamp s, wood tank degC)``; not persisted.
    _anchor: tuple[float, float] | None = field(default=None, repr=False)
    #: The closing interval's ``(dt hours, wood K per hour)``, or None; not persisted.
    rate: tuple[float, float] | None = None
    #: The closed interval's ``coupling_sample`` arguments until the sample is
    #: taken off the loop (:meth:`async_settle`); not persisted.
    due: tuple[Any, ...] | None = field(default=None, repr=False)

    def advance_wood(self, ts: float, wood_c: float | None, max_h: float = COUPLING_ANCHOR_MAX_H) -> tuple[float, float] | None:
        """Move the anchor to this reading; ``(dt hours, K per hour)`` since the
        last, or None with no usable pair (a missing reading or a gap past the horizon drops it)."""
        self.rate = None
        prev, self._anchor = self._anchor, (ts, float(wood_c)) if wood_c is not None and np.isfinite(wood_c) else None
        if prev is None or self._anchor is None:
            return None
        dt_h = (ts - prev[0]) / 3600.0
        if not 0.0 < dt_h <= max_h:
            return None
        self.rate = (dt_h, (self._anchor[1] - prev[1]) / dt_h)
        return self.rate

    def observe_share(self, sample: float | None) -> None:
        """Fold one sample, clipped to [0, 1] (the median of clipped is the clipped median)."""
        if sample is not None and np.isfinite(sample):
            self.samples = (self.samples + [float(np.clip(sample, 0.0, 1.0))])[-CHARGE_OFFSET_WINDOW:]

    async def async_settle(self, run: Callable[..., Awaitable[float | None]]) -> None:
        """Fold the sample that is due, whose model step ``run`` takes off the event loop (P10)."""
        due, self.due = self.due, None
        if due is not None:
            self.observe_share(await run(coupling_sample, *due))

    def phi(self) -> float | None:
        """The windowed median in [0, 1], or None until enough samples."""
        if len(self.samples) < FLOW_BIAS_MIN_SAMPLES:
            return None
        return float(np.clip(np.median(self.samples), 0.0, 1.0))

    def as_dict(self) -> list[float]:
        """The sample window, rounded, for the learning store."""
        return [round(x, 4) for x in self.samples]

    def restore(self, data: Any) -> None:
        """Load a stored window whole, or leave it empty."""
        self.samples = _stored_window(data, 1.0)


@dataclass
class FlowCurveBias:
    """The learned supply-vs-curve offset, and this cycle's readings.

    Inert with zero evidence: ``bias_k`` is exactly 0.0 at zero samples, so an
    install that never maps the supply slot gets a bias that changes nothing,
    and every arithmetic downstream of it is the arithmetic that ran before
    this existed.

    The readings are the supply temperature and the flow meter's output.
    They ride here rather than on the coordinator because they are this
    feature's inputs and belong beside the thing they feed, and because
    holding them in one place is what lets the fold be a single module-level
    predicate.
    They are deliberately NOT persisted -- see :meth:`as_dict`.
    """

    #: Measured supply minus curve supply, kelvin, from
    #: -:data:`FLOW_BIAS_CLAMP_K` up to :data:`FLOW_SUPPLY_MAX_C` less the
    #: curve. Positive means the plant runs HOTTER than the model's curve
    #: asks for, which costs COP.
    bias_k: float = 0.0
    #: How many residuals have been folded. Zero is the inert state.
    samples: int = 0
    #: This cycle's supply reading in degC, or ``None`` when the slot is
    #: unconfigured, unreadable or past its horizon. ``None`` acts on nothing,
    #: exactly as an absent pump flag does (``pump_signals``).
    last_supply_c: float | None = None
    #: This cycle's thermal output in kW read off the flow meter, or
    #: ``None`` (#2016). Set by ``observe_temps``; not persisted.
    heat_output_kw: float | None = None
    #: This cycle's COP sensor reading (#4002), or ``None``. Not persisted.
    cop_reading: float | None = None
    #: The counter span that closed this cycle: its sensor readings'
    #: electric-weighted mean, or ``None`` (:meth:`observe_cop`). Not persisted.
    span_cop: float | None = None
    #: The open span's sensor COP x electricity and electricity, kWh. Not
    #: persisted: a restart drops a partial span.
    _span: tuple[float, float] = field(default=(0.0, 0.0), repr=False)
    #: This cycle's house-circuit heat in kW (``flow_meter.read_house_heat_kw``),
    #: or ``None``; the interval replay's emitter node. Not persisted.
    house_heat_kw: float | None = None
    #: This cycle's return reading in degC, or ``None``; bounds the charging samples. Not persisted.
    last_return_c: float | None = None
    #: The pump's outlet over the buffer and over the hot-water tank it charges
    #: (R11-OWNER-TWO-TANK-COUPLING-COP), persisted beside the bias.
    charge_space: ChargeOffset = field(default_factory=lambda: ChargeOffset(CHARGE_OFFSET_SPACE_MAX_K))
    charge_dhw: ChargeOffset = field(default_factory=lambda: ChargeOffset(CHARGE_OFFSET_DHW_MAX_K))
    #: The pump's flow share crossing into the wood tank (joined tanks), persisted beside them.
    coupling: CouplingShare = field(default_factory=CouplingShare)

    def observe_temps(
        self,
        supply: float | None,
        heat_output_kw: float | None = None,
        house_heat_kw: float | None = None,
        returned: float | None = None,
    ) -> None:
        """Record this cycle's readings, or clear them: the supply
        water temperature and the flow meter's thermal output.

        Called every cycle, with ``None`` for a slot that was unconfigured,
        unavailable or stale. Clearing rather than keeping is the whole point:
        a supply temperature from forty minutes ago describes a different
        operating point, and "there is a fresh supply reading" is the gate the
        bias fold is taken on.
        """
        self.last_supply_c = (
            float(supply)
            if supply is not None and np.isfinite(supply)
            else None
        )
        self.heat_output_kw = heat_output_kw
        self.house_heat_kw = house_heat_kw
        self.last_return_c = float(returned) if returned is not None and np.isfinite(returned) else None

    @property
    def observed(self) -> bool:
        """This cycle read an observed figure: a heat output or a COP reading."""
        return self.heat_output_kw is not None or self.cop_reading is not None

    def observe_cop(self, cop: float | None, elec_kwh: float | None, turned: bool = False) -> None:
        """Record this cycle's COP reading and weigh it into the open span by the
        cycle's electricity (``None`` off a counter span, or unknown).

        ``turned``: the span turned at this cycle's read, so this reading was
        its last. Its figure, the sensor's heat over the span's electricity,
        is :attr:`span_cop` for this cycle, and the next span starts empty,
        whatever its learners make of it (closed, refused or frozen).
        """
        self.cop_reading, (weighted, elec) = cop, self._span
        if cop is not None and elec_kwh is not None and elec_kwh > 0.0:
            weighted, elec = weighted + cop * elec_kwh, elec + elec_kwh
        self.span_cop = (weighted / elec if elec > 0.0 else None) if turned else None
        self._span = (0.0, 0.0) if turned else (weighted, elec)

    def observe(self, measured_supply: float, curve_supply: float) -> None:
        """Fold one (measured, curve) pair into the bias."""
        if not np.isfinite(measured_supply) or not np.isfinite(curve_supply):
            return
        if measured_supply > FLOW_SUPPLY_MAX_C:
            return
        residual = float(measured_supply) - float(curve_supply)
        if self.samples < FLOW_BIAS_MIN_SAMPLES:
            blended = (self.bias_k * self.samples + residual) / (
                self.samples + 1
            )
        else:
            blended = (
                1.0 - FLOW_BIAS_ALPHA
            ) * self.bias_k + FLOW_BIAS_ALPHA * residual
        self.bias_k = float(
            np.clip(
                blended,
                -FLOW_BIAS_CLAMP_K,
                max(FLOW_SUPPLY_MAX_C - float(curve_supply), 0.0),
            )
        )
        self.samples += 1

    def charge_fields(self, priors: tuple[float, float]) -> dict[str, float | None]:
        """The two charging offsets the model prices at, the priors standing in below enough samples,
        and the learned coupling share (None: the capacity prior)."""
        return {"charge_offset_space_k": self.charge_space.offset_k(priors[0]),
                "charge_offset_dhw_k": self.charge_dhw.offset_k(priors[1]),
                "coupling_phi": self.coupling.phi()}

    def fold_charge(self, dhw_share: float, share_limit: float, buffer_c: float | None,
                    tank_c: float | None, ceiling_c: float | None) -> None:
        """One running interval's charging sample: a space-dominant interval
        samples supply over the buffer, a hot-water one supply over the tank
        (``None`` where that probe is not configured). A supply not above the
        store is no charge, so cooling and an approach not yet past the tank
        give no sample."""
        supply = self.last_supply_c
        if supply is None:
            return
        if dhw_share <= share_limit:
            if buffer_c is not None and supply > buffer_c:
                self.charge_space.observe(supply, buffer_c, self.last_return_c)
        elif dhw_share >= 1.0 - share_limit and tank_c is not None and supply > tank_c:
            self.charge_dhw.observe(supply, tank_c, ceiling_c=ceiling_c)

    def advance_coupling(self, now: datetime, wood_c: float | None, max_h: float = COUPLING_ANCHOR_MAX_H) -> None:
        """Move the coupling share's wood-tank anchor: every closing interval, whatever the gates."""
        self.coupling.advance_wood(now.timestamp(), wood_c, max_h)

    def fold_coupling(self, dhw_share: float, share_limit: float, plant: tuple[ThermalParameters, ThermalModel],
                      state: ThermalState, power_kw: float | None, heat_kw: float | None,
                      detector: ExternalHeatState) -> None:
        """Note one space-dominant interval's ``coupling_sample`` as due, at this instant's state; none while the
        external-heat detector heats, or without the wood tank's rate, a draw or the pump's heat."""
        rate, self.coupling.due = self.coupling.rate, None
        if rate is None or dhw_share > share_limit or power_kw is None or heat_kw is None or detector.heating():
            return
        if tanks_coupled(plant[0]):
            self.coupling.due = (*plant, copy.copy(state), power_kw, heat_kw, rate)

    # -- persistence --------------------------------------------------------

    def as_dict(self) -> dict[str, Any]:
        """The learned state only.

        The readings are absent on purpose. They are one cycle's
        measurement of water that has since cooled, and restoring one hours
        later would hand the bias fold a "fresh" supply temperature
        that is nothing of the kind -- the exact failure the horizons in
        ``INPUT_MAX_AGE_MINUTES`` exist to prevent.
        """
        out: dict[str, Any] = {"bias_k": round(float(self.bias_k), 4), "samples": int(self.samples)}
        if self.charge_space.samples:  # written only once sampled: an unsampled store keeps its document
            out["charge_space"] = self.charge_space.as_dict()
        if self.charge_dhw.samples:
            out["charge_dhw"] = self.charge_dhw.as_dict()
        if self.coupling.samples:
            out["coupling"] = self.coupling.as_dict()
        return out

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "FlowCurveBias":
        """Parse a stored dict; anything unusable restores to inert."""
        learner = cls()
        if not isinstance(data, dict):
            return learner
        learner.charge_space.restore(data.get("charge_space", ()))
        learner.charge_dhw.restore(data.get("charge_dhw", ()))
        learner.coupling.restore(data.get("coupling", ()))
        try:
            bias = float(data.get("bias_k", 0.0))
            samples = int(data.get("samples", 0))
        except (TypeError, ValueError, OverflowError):
            return learner
        if not np.isfinite(bias) or samples < 0:
            return learner
        # Zero samples is the inert state, whatever the stored bias says: a
        # bias with no evidence behind it is exactly 0.0 (the class
        # docstring's promise, and what W1067-G3 is told it may rely on).
        if samples == 0:
            return learner
        # Re-clamped on load rather than trusted: a store written by a build
        # with a wider clamp, or simply corrupt, must not reintroduce a bias
        # this version would never have learned. No heating curve asks for
        # water below 0 degC, so none learns a bias past the supply ceiling.
        learner.bias_k = float(
            np.clip(bias, -FLOW_BIAS_CLAMP_K, FLOW_SUPPLY_MAX_C)
        )
        learner.samples = samples
        return learner

