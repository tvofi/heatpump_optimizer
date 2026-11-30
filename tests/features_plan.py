"""Feature checks of the plan seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).

    PYTHONPATH=tests/hastub python tests/features_plan.py

The frozen feature script takes no new span and no new line
(dev/audit/harnesses/features_freeze.py). A span whose production modules
are mostly the plan seam's runs here instead, in its own process. Its
fixtures are built below rather than imported: a seam script shares no
process and no kill path with the frozen file.

The span here is R11-OWNER-MODE-LEGS (#3859): the minimum heating and
hot-water mode legs, through ``duty_legs`` (the plan rule), ``duty_switch``
(the execution check) and ``optimizer`` (the solve's availability).

The span 'R11 seam actuation writes' (#3897) drives each write rail the step
tick added, at its own branch, through ``pump_arbiter`` and ``freq_control``.
"""
from __future__ import annotations

import asyncio as _asyncio
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path as _DsPath
from types import SimpleNamespace

import numpy as np
from homeassistant.util import dt as _sa_dt

from harness import FakeEntry as _DsFakeEntry, FakeHass, FakeState, Results, UTC

from heatpump_optimizer import boost as boost_mod
from heatpump_optimizer import duty_legs as _ds_legs
from heatpump_optimizer import duty_switch as _ds_mod
from heatpump_optimizer import frost_hold as _ml_frost_hold
from heatpump_optimizer import optimizer as _dsp_om
from heatpump_optimizer import pump_arbiter as _sa_pa
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer import running_signal as _ds_rs
from heatpump_optimizer.entry_config import EntryConfig as _DsConfig
from heatpump_optimizer.freq_control import FREQ_MIN_SAMPLES
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _DspOpt, OptimizationConfig as _DspCfg
from heatpump_optimizer.thermal_model import ThermalModel as _DspTM, ThermalParameters as _DspTP

R = Results("Feature modules: the plan seam")

R.section("minimum heating and hot-water mode legs (R11-OWNER-MODE-LEGS, #3859)")
# The fixtures, rebuilt from the duty-switch sections of tests/features.py: the
# arbiter's coordinator surface, a plan of steps, and the split ``_share`` serves.
_DS_T0 = datetime(2026, 1, 10, 0, 0, tzinfo=UTC)
_DS_OPTS = ("Heating", "DHW (Hot Water)", "Heating + DHW")
_DS_LEG = {"d": _ds_legs.DHW, "s": _ds_legs.SPACE}
_ML_OFF = {"mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0}


class _DsArb:
    """The arbiter's coordinator surface: a both step split hot water first, then a space step."""

    def __init__(self, extra=None, entry_id=None):
        self.hass = FakeHass({
            "select.pump_mode": FakeState("Heating + DHW", attributes={"options": list(_DS_OPTS)}),
            "sensor.freq": FakeState("40"),
            "binary_sensor.defrost": FakeState("on"),
        })
        self._config = {
            "pump_duty_mode": "control", "heat_pump_mode_entity": "select.pump_mode",
            "compressor_freq_sensor": "sensor.freq", **_ML_OFF, **(extra or {}),
        }
        self.plan = SimpleNamespace(
            timestamps=[_DS_T0, _DS_T0 + timedelta(minutes=15)], power_schedule=[1.0, 1.5],
            dhw_power_schedule=[1.0, 0.0], optimal_setpoints=[21.0, 21.0])
        self.params = SimpleNamespace(
            dhw_setpoint=48.0, dhw_max_temp=60.0, dhw_cycle_temp=None, min_electrical_power=1.0,
            max_electrical_power=5.0)
        # A FakeEntry, weak-referenceable as a real entry is: off_restore keys its record on it.
        self.entry = _DsFakeEntry(entry_id=entry_id or f"ds{id(self)}")
        self.passes = 0
        self.mode, self.disinfecting, self.room_c = "auto", False, 20.0
        self.defrosting, self.tank_c, self.action = None, 45.0, {"heat_pump_on": True}

    def signal(self):
        """The coordinator's attach of the running signal, over this surface's frequency source."""
        _ds_rs.attach(_ds_rs.signal_for(self), *_ds_rs.source(
            self.hass, _DsConfig.from_mapping(self._config), lambda: self.params, lambda kw: False))
        return _ds_rs.signal_for(self)

    def arbiter_inputs(self):
        self.passes += 1
        # The coordinator attaches the running signal at the first pass's frozen clock.
        self.signal()
        return _sa_pa.ArbiterInputs(
            hass=self.hass, config=self._config, mode=self.mode, plan=self.plan, plan_stale=False,
            entry_released=False, state=SimpleNamespace(
                outdoor_temperature=2.0, room_temperature=self.room_c, dhw_temperature=self.tank_c),
            thermal=SimpleNamespace(params=self.params), params=self.params,
            action=self.action, measured_power_kw=None, disinfecting=self.disinfecting,
            defrosting=self.defrosting)


def _ds_plan(*steps):
    """A plan of (start second, space kW, hot-water kW) steps."""
    return SimpleNamespace(
        timestamps=[_DS_T0 + timedelta(seconds=s) for s, _space, _dhw in steps],
        power_schedule=[space for _s, space, _dhw in steps], dhw_power_schedule=[dhw for _s, _space, dhw in steps],
        optimal_setpoints=[21.0] * len(steps))


def _ds_split(learner, plan=None, minutes=range(15), between=None, c=None):
    """The duty ``_share`` serves at each minute of ``minutes``; ``between(c, minute)`` runs before each read."""
    if c is None:
        c = _DsArb()
        rec = _ds_mod.record_for(c)
        rec.learner, rec.loaded = learner, True
    c.plan = plan or c.plan
    out = ""
    for m in minutes:
        if between is not None:
            between(c, m)
        out += str(_sa_pa._share(c, c.arbiter_inputs(), "both", _DS_T0 + timedelta(minutes=m)))[0]
    return out


def _dsp_opt():
    """A solver over an install with hot water and a buffer tank, no stop priced."""
    params = _DspTP()
    params.mixing_valve_mode = "none"
    params.buffer_tank_volume = 750.0
    params.min_electrical_power, params.max_electrical_power = 1.5, 5.5
    params.dhw_enabled = True
    cfg = _DspCfg(clamp_planned_levels=False, cycling_cost=0.3)
    cfg.duty_switch_stop_probability, cfg.duty_switch_off_seconds = (0.0, 0.0), (0.0, 0.0)
    cfg.duty_switch_unlatched = (False, False)
    return _DspOpt(_DspTM(params), cfg)


_ds_pkg = _DsPath("custom_components/heatpump_optimizer")

# --- R11-OWNER-MODE-LEGS (#3859): minimum heating and hot-water mode legs ------
# Design: design/R11-OWNER-MODE-LEGS 0e59437a. Two rules, each driven through
# the production symbols. The plan rule is ``duty_legs``'s R1/R2 to a fixed
# point, idle continuing the mode. The execution check is
# ``duty_switch.served_leg``: no leaving a young leg, and no entering a leg the
# plan keeps for less than its minimum.
# Every number is invented. tests/features.py's duty-switch checks run with both
# options at 0, the null control that reproduces today's writes.
_ML_ON = {"mode_leg_heat_min_minutes": 10, "mode_leg_dhw_min_minutes": 10}


def _ml_rule(heat=0.0, dhw=0.0, before=_ds_legs.IDLE):
    return _ds_legs.LegRule("dhw", None, heat, dhw, before)


def _ml_legs(space_kw, dhw_kw, **rule):
    """Each step's legs as ``duty:minutes`` strings."""
    return [" ".join(f"{d}:{m:g}" for d, m in step)
            for step in _ds_legs.plan_legs(space_kw, dhw_kw, rule=_ml_rule(**rule))]


def _ml_writes(plans, options=_ML_ON, until_s=1740, every=60, hook=None):
    """Mode writes ``(second, mode)`` of passes every ``every`` s from 00:00, each plan in ``plans``
    (second -> plan) adopted by a pass at that second, the cycle's; ``hook(c, second)`` runs first."""
    c = _DsArb(options)
    _ds_mod.record_for(c).loaded = True
    writes = []

    async def run():
        for s in sorted(set(range(0, until_s + 1, every)) | set(plans)):
            now = _DS_T0 + timedelta(seconds=s)
            _sa_dt.freeze(now)
            c.plan = plans.get(s, c.plan)
            if hook is not None:
                hook(c, s)
            await _sa_pa.apply(c, now)
            mode = _sa_pa.state_for(c).written.get("mode")
            if mode and (not writes or writes[-1][1] != mode[0]):
                writes.append((s, mode[0]))
                c.hass.states.set("select.pump_mode", FakeState(
                    next(o for o in _DS_OPTS if _sa_pa.pump_mode.resolve(o) == mode[0]),
                    attributes={"options": list(_DS_OPTS)}))
    try:
        _asyncio.run(run())
    finally:
        _sa_dt.freeze(None)
    return writes


_ML_H, _ML_D, _ML_HD = _sa_pa.pump_mode.MODE_HEAT, _sa_pa.pump_mode.MODE_DHW, _sa_pa.pump_mode.MODE_HEAT_DHW
_ml_space2 = _ds_plan((0, 1.0, 0.0), (900, 1.0, 0.0))
# T1: a re-solve at 00:09:48 turns the executing space step into a both step whose
# hot-water leg (10 min, dhw 2.0 of 3.0 kW) ends 12 s later.
_ml_t1_both = _ds_plan((0, 1.0, 2.0), (900, 1.0, 0.0))
_ml_t1 = {name: _ml_writes(plans, options) for name, (plans, options) in {
    "fixed": ({0: _ml_space2, 588: _ml_t1_both}, _ML_ON),
    "off": ({0: _ml_space2, 588: _ml_t1_both}, {}),
    "adopted at 00:00": ({0: _ml_t1_both}, _ML_ON),
}.items()}
R.check(
    "T1, a cycle pass inside a re-solved both step does not enter a hot-water leg the plan leaves 12 s later: "
    "one Heating write; with the options at 0 the cycle writes hot water and the tick Heating 12 s on; null "
    "control, the same plan adopted at 00:00 writes hot water at 00:00 and Heating at 00:10",
    _ml_t1 == {"fixed": [(0, _ML_H)], "off": [(0, _ML_H), (588, _ML_D), (600, _ML_H)],
               "adopted at 00:00": [(0, _ML_D), (600, _ML_H)]},
    str(_ml_t1),
)
# T1b: a re-solve changes the executing step's single duty: 00:00 becomes a hot-water
# step with 4 min left (00:11) or 11 min left (00:04, the null).
_ml_t1b_dhw = _ds_plan((0, 0.0, 1.0), (900, 1.0, 0.0))
_ml_t1b = {name: _ml_writes(plans, options) for name, (plans, options) in {
    "fixed": ({0: _ml_space2, 660: _ml_t1b_dhw}, _ML_ON),
    "off": ({0: _ml_space2, 660: _ml_t1b_dhw}, {}),
    "re-solved at 00:04": ({0: _ml_space2, 240: _ml_t1b_dhw}, _ML_ON),
    "next step idle": ({0: _ml_space2, 660: _ds_plan((0, 0.0, 1.0), (900, 0.0, 0.0))}, _ML_ON),
}.items()}
R.check(
    "T1b, a re-solve's single duty is entered only if the plan keeps it for its minimum: hot water with 4 min "
    "left is not written (with the options at 0 it is, for a 4-min leg); null controls, 11 min left is written "
    "at once and left for Heating at the step's end, and 4 min followed by an idle step, which keeps the mode, "
    "is written",
    _ml_t1b == {"fixed": [(0, _ML_H)], "off": [(0, _ML_H), (660, _ML_D), (900, _ML_H)],
                "re-solved at 00:04": [(0, _ML_H), (240, _ML_D), (900, _ML_H)],
                "next step idle": [(0, _ML_H), (660, _ML_D)]},
    str(_ml_t1b),
)
# T2: hot water written at 00:00; a re-solve a minute later makes the step space.
_ml_dhw2 = _ds_plan((0, 0.0, 1.0), (900, 0.0, 1.0))


def _ml_boost_space(c, s):
    if s == 60:
        boost_mod.held_for(c).set(boost_mod.CHANNEL_SPACE, True, _DS_T0 + timedelta(seconds=s))


_ml_t2 = {
    "fixed": _ml_writes({0: _ml_dhw2, 60: _ml_space2}),
    "off": _ml_writes({0: _ml_dhw2, 60: _ml_space2}, {}),
    "leg already 10.5 min old": _ml_writes({0: _ml_dhw2, 630: _ml_space2}),
    "space boost": _ml_writes({0: _ml_dhw2}, hook=_ml_boost_space),
}
R.check(
    "T2, a hot-water leg younger than its minimum is not left: the re-solve at 00:01 switches to Heating at "
    "00:10, not 00:01 (options at 0: 00:01); null controls, a leg already past its minimum and a space boost "
    "pressed at 00:01 switch at once",
    _ml_t2 == {"fixed": [(0, _ML_D), (600, _ML_H)], "off": [(0, _ML_D), (60, _ML_H)],
               "leg already 10.5 min old": [(0, _ML_D), (630, _ML_H)],
               "space boost": [(0, _ML_D), (60, _ML_HD)]},
    str(_ml_t2),
)
# T3, R1: (space, both with a 6-min hot-water share, space); null, after a hot-water step.
_ml_t3 = {m: _ml_legs([1.0, 1.5, 1.0], [0.0, 1.0, 0.0], dhw=m)[1] for m in (0, 10, 12, 15)}
_ml_t3_null = {m: _ml_legs([0.0, 1.5, 1.0], [1.0, 1.0, 0.0], dhw=m)[1] for m in (0, 10, 12, 15)}
R.check(
    "T3, R1: a lone 6-min hot-water leg is lengthened to M = 10 (heating 5), and served whole hot water at "
    "M = 12 (heating 3 < SPLIT_MIN_MINUTES) and 15; null control, the same step after a hot-water step is "
    "unchanged at every M",
    _ml_t3 == {0: "dhw:6 space:9", 10: "dhw:10 space:5", 12: "dhw:15", 15: "dhw:15"}
    and set(_ml_t3_null.values()) == {"dhw:6 space:9"} and _ds_legs.SPLIT_MIN_MINUTES == 5.0,
    f"{_ml_t3} {_ml_t3_null}",
)
# T4, R2: (dhw, both with hot water 8 and heating 7, dhw); null, the next step space.
_ml_t4 = (_ml_legs([0.0, 7.0, 0.0], [1.0, 8.0, 1.0], heat=10), _ml_legs([0.0, 7.0, 1.0], [1.0, 8.0, 0.0], heat=10),
          _ml_legs([0.0, 7.0, 0.0], [1.0, 8.0, 1.0], heat=7))
R.check(
    "T4, R2: a 7-min heating leg between hot-water legs is served as hot water at N = 10; null controls, the "
    "next step serving space keeps the split, and N = 7 keeps it",
    _ml_t4 == (["dhw:15"] * 3, ["dhw:15", "dhw:8 space:7", "space:15"], ["dhw:15", "dhw:8 space:7", "dhw:15"]),
    str(_ml_t4),
)
# T5: a cascade. (space, both hot water 6 heating 9, dhw) at M = 10, N = 8: R1 lengthens the
# hot-water leg to 10, which leaves a 5-min heating leg between hot-water legs that R2 then merges.
_ml_t5 = (_ml_legs([1.0, 1.5, 0.0], [0.0, 1.0, 1.0], heat=8, dhw=10),
          _ml_legs([1.0, 1.5, 0.0], [0.0, 1.0, 1.0], dhw=10), _ml_legs([1.0, 1.5, 0.0], [0.0, 1.0, 1.0], heat=8))
R.check(
    "T5, the rule runs to a fixed point: R1's lengthening leaves a 5-min heating leg between hot-water legs, "
    "which R2 merges; controls, R1 alone stops at that leg and R2 alone (9 >= 8) merges nothing",
    _ml_t5 == (["space:15", "dhw:15", "dhw:15"], ["space:15", "dhw:10 space:5", "dhw:15"],
               ["space:15", "dhw:6 space:9", "dhw:15"]),
    str(_ml_t5),
)
# T6: idle continues the mode.
_ml_t6 = (_ml_legs([0.0, 5.0, 0.0, 0.0], [1.0, 10.0, 0.0, 1.0], heat=10), _ml_legs([0.0, 5.0, 0.0], [1.0, 10.0, 1.0], heat=10))
R.check(
    "T6, an idle step continues the heating leg before it: (dhw, both with heating 5, idle, dhw) is not "
    "merged; null control, without the idle step it is",
    _ml_t6 == (["dhw:15", "dhw:10 space:5", "idle:15", "dhw:15"], ["dhw:15", "dhw:15", "dhw:15"]),
    str(_ml_t6),
)
# T6b: R2's two sides, each alone. (a) a DHW-first both step at the plan's end, heating 9 < N = 10,
# nothing to its right; null, a hot-water step after it. (b) a space-first rule: an idle step, then a
# both step with heating 9 first; null, a hot-water step in place of the idle one.
_ml_space_first = _ds_legs.LegRule("space", None, 10.0, 0.0, _ds_legs.IDLE)


def _ml_space_first_legs(space_kw, dhw_kw):
    return [" ".join(f"{d}:{m:g}" for d, m in step)
            for step in _ds_legs.plan_legs(space_kw, dhw_kw, rule=_ml_space_first)]


_ml_space_first_fed = {before: _ds_legs.LegRule("space", None, 10.0, 0.0, before)
                       for before in (_ds_legs.DHW, _ds_legs.SPACE)}
# T6d: R2's sides at the plan's two edges, space first. (a) step 0's heating leg has the pump's leg
# on its left; null, the pump in heating. (b) the plan's last step's heating leg has its own
# hot-water leg on its right; null, N = 9.
_ml_t6d = tuple([" ".join(f"{d}:{m:g}" for d, m in step) for step in _ds_legs.plan_legs(space, dhw, rule=rule)]
                for space, dhw, rule in (
                    ([1.5, 0.0], [1.0, 1.0], _ml_space_first_fed[_ds_legs.DHW]),
                    ([1.5, 0.0], [1.0, 1.0], _ml_space_first_fed[_ds_legs.SPACE]),
                    ([0.0, 1.5], [1.0, 1.0], _ml_space_first),
                    ([0.0, 1.5], [1.0, 1.0], _ds_legs.LegRule("space", None, 9.0, 0.0, _ds_legs.IDLE))))
R.check(
    "T6d, R2 reads the plan's edges: a space-first heating leg in step 0 after the pump's hot-water leg, and one "
    "in the last step before its own hot-water leg, merge at N = 10; null controls, the pump in heating and N = 9 "
    "keep them",
    _ml_t6d == (["dhw:15", "dhw:15"], ["space:9 dhw:6", "dhw:15"], ["dhw:15", "dhw:15"], ["dhw:15", "space:9 dhw:6"]),
    str(_ml_t6d),
)
# T6e: leg_minimum's refusals and bounds, and the rule over a batch equal to it per row.
_ml_t6e_min = [_ds_legs.leg_minimum(v) for v in (None, "abc", float("nan"), -1.0, 7.5, 20.0)]
_ml_t6e_rows = ([1.0, 1.5, 0.0, 0.0], [0.0, 1.5, 1.0, 0.0])
_ml_t6e_dhw = ([0.0, 1.0, 1.0, 1.0], [1.0, 1.0, 0.0, 1.0])
_ml_t6e_rule = _ml_rule(heat=10, dhw=10)
_ml_t6e_batch = _ds_legs.leg_ends(np.array(_ml_t6e_rows), np.array(_ml_t6e_dhw), rule=_ml_t6e_rule)
_ml_t6e_each = [_ds_legs.leg_ends(np.array(s), np.array(d), rule=_ml_t6e_rule) for s, d in zip(_ml_t6e_rows, _ml_t6e_dhw)]
R.check(
    "T6e, a minimum leg that is not a finite number is 0 and one outside 0..LEG_MIN_MAX_MINUTES is clamped; the "
    "rule over a two-row batch equals it per row, and the rows differ, so the batch cannot pass by repeating one",
    _ml_t6e_min == [0.0, 0.0, 0.0, 0.0, 7.5, _ds_legs.LEG_MIN_MAX_MINUTES] and _ds_legs.LEG_MIN_MAX_MINUTES == 15.0
    and all(np.array_equal(_ml_t6e_batch[k][i], _ml_t6e_each[i][k]) for i in range(2) for k in range(3))
    and not np.array_equal(_ml_t6e_each[0][0], _ml_t6e_each[1][0]),
    f"{_ml_t6e_min} {_ml_t6e_batch} {_ml_t6e_each}",
)
_ml_t6b = (_ml_legs([1.5], [1.0], heat=10), _ml_legs([1.5, 0.0], [1.0, 1.0], heat=10),
           _ml_space_first_legs([0.0, 1.5, 0.0], [0.0, 1.0, 1.0]),
           _ml_space_first_legs([0.0, 1.5, 0.0], [1.0, 1.0, 1.0]))
R.check(
    "T6b, R2 merges a heating leg only with hot water on both sides: a 9-min heating leg at the plan's end, "
    "nothing to its right, is kept at N = 10, and so is a space-first 9-min heating leg after an idle step; null "
    "controls, a hot-water step after the first and in place of the idle step before the second merge each",
    _ml_t6b == (["dhw:6 space:9"], ["dhw:15", "dhw:15"], ["idle:15", "space:9 dhw:6", "dhw:15"],
                ["dhw:15", "dhw:15", "dhw:15"]),
    str(_ml_t6b),
)
# T6c: idle steps continue the leg the pump is in. The pump in hot water, two idle steps, then a
# DHW-first both step with a 6-min hot-water leg at M = 10. The leg joins the pump's, of unknown
# length, so it is not lengthened. Null control: the pump in heating lengthens it.
_ml_t6c = (_ml_legs([0.0, 0.0, 1.5], [0.0, 0.0, 1.0], dhw=10, before=_ds_legs.DHW),
           _ml_legs([0.0, 0.0, 1.5], [0.0, 0.0, 1.0], dhw=10, before=_ds_legs.SPACE))
R.check(
    "T6c, idle steps between the pump's hot-water leg and step 2's 6-min hot-water leg join the two, so M = 10 "
    "does not lengthen it; null control, the pump in heating lengthens it to 10",
    _ml_t6c == (["idle:15", "idle:15", "dhw:6 space:9"], ["idle:15", "idle:15", "dhw:10 space:5"]),
    str(_ml_t6c),
)


def _ml_short(legs, heat, dhw, before):
    """Legs on the mode timeline under their minimum: hot-water runs under ``dhw``, heating runs under
    ``heat`` between hot-water runs, idle continuing the run before it and ``before`` ahead of the plan.
    A property of the output, not the rule's formula."""
    runs, code = [], {"dhw": "dhw", "space": "space", "idle": None}
    for step in legs:
        for duty, minutes in step:
            mode = code[duty] or (runs[-1][0] if runs else before)
            if runs and runs[-1][0] == mode:
                runs[-1][1] += minutes
            else:
                runs.append([mode, minutes])
    if runs and before is not None and runs[0][0] == before:
        runs[0][1] = float("inf")  # joined to the leg the pump is in, of unknown length
    out = [r for r in runs if r[0] == "dhw" and r[1] < dhw - 1e-9]
    return out + [r for i, r in enumerate(runs[1:-1], 1)
                  if r[0] == "space" and r[1] < heat - 1e-9 and runs[i - 1][0] == runs[i + 1][0] == "dhw"]


_ml_rng = np.random.default_rng(3859)
_ml_t7 = {"fixed": 0, "off": 0, "plans": 0}
for _ml_i in range(400):
    _ml_n = 12
    _ml_sp = np.where(_ml_rng.random(_ml_n) < 0.7, _ml_rng.uniform(0.5, 4.0, _ml_n), 0.0)
    _ml_dh = np.where(_ml_rng.random(_ml_n) < 0.5, _ml_rng.uniform(0.5, 4.0, _ml_n), 0.0)
    _ml_m, _ml_nn = (float(_ml_rng.choice([5, 10, 12, 15])) for _ in range(2))
    _ml_b = int(_ml_rng.choice([_ds_legs.IDLE, _ds_legs.SPACE, _ds_legs.DHW]))
    _ml_bn = {_ds_legs.IDLE: None, _ds_legs.SPACE: "space", _ds_legs.DHW: "dhw"}[_ml_b]
    _ml_t7["plans"] += 1
    _ml_t7["fixed"] += bool(_ml_short(_ds_legs.plan_legs(_ml_sp, _ml_dh, rule=_ml_rule(_ml_nn, _ml_m, _ml_b)),
                                      _ml_nn, _ml_m, _ml_bn))
    _ml_t7["off"] += bool(_ml_short(_ds_legs.plan_legs(_ml_sp, _ml_dh, rule=_ml_rule(0.0, 0.0, _ml_b)),
                                    _ml_nn, _ml_m, _ml_bn))
R.check(
    "T7, 400 seeded random 12-step plans with M and N drawn from {5, 10, 12, 15}: no plan has a leg under its "
    "minimum; null control, the same plans under the rule with both minimums at 0 have such legs, so the "
    "generator reaches the case",
    _ml_t7["fixed"] == 0 and _ml_t7["off"] > 0 and _ml_t7["plans"] == 400,
    str(_ml_t7),
)
# T7b: the default rule is free. Both minimums 0 serve today's legs without running
# the fixed point, the cost the solve's batch path pays per candidate. A minimum
# stops at its first pass that changes nothing: one change and one confirming pass.
_ml_t7b_runs, _ml_t7b_real = [], _ds_legs._mode_runs


def _ml_t7b_count(*args, **kwargs):
    _ml_t7b_runs.append(1)
    return _ml_t7b_real(*args, **kwargs)


_ml_t7b = {}
_ds_legs._mode_runs = _ml_t7b_count
try:
    for _ml_t7b_name, _ml_t7b_rule in (("off", {}), ("heat 10", {"heat": 10.0}), ("dhw 10", {"dhw": 10.0})):
        _ml_t7b_runs.clear()
        _ml_legs([1.0, 1.0, 0.0], [0.0, 1.0, 1.0], **_ml_t7b_rule)
        _ml_t7b[_ml_t7b_name] = len(_ml_t7b_runs)
finally:
    _ds_legs._mode_runs = _ml_t7b_real
R.check(
    "T7b, a rule with both minimums 0 serves its plan without one run computation, and a heating or a "
    "hot-water minimum of 10 stops after the pass that changes nothing (2 runs, not the cap's 7); null "
    "control, each minimum runs the fixed point",
    _ml_t7b == {"off": 0, "heat 10": 2, "dhw 10": 2},
    str(_ml_t7b),
)
# T8: availability. R1 at M = 10 on a 6-min hot-water share moves 4 heating minutes;
# R2 removes a step's heating; an untouched plan prices nothing.
_ml_t8_r1 = _ds_legs.availability(np.array([1.0, 1.5, 1.0]), np.array([0.0, 1.0, 0.0]), 0.0, rule=_ml_rule(dhw=10))
_ml_t8_r2 = _ds_legs.availability(np.array([0.0, 7.0, 0.0]), np.array([1.0, 8.0, 1.0]), 0.0, rule=_ml_rule(heat=10))
_ml_t8_clamped = _ds_legs.delivered_space(np.array([0.0, 7.0, 0.0]), np.array([1.0, 8.0, 1.0]), _ml_t8_r2, 1.0)
_ml_t8_dc = _ds_legs.space_headroom(15.0, np.array([1.0, 8.0, 1.0]), _ml_t8_r2, None)
_ml_t8_null = [_ds_legs.availability(np.array([1.0, 1.5, 1.0]), np.array([0.0, 1.0, 0.0]), 0.0, rule=r)
               for r in (_ml_rule(), _ml_rule(heat=10, dhw=6))]
R.check(
    "T8, the plan prices what is served: an R1 step's heating availability is 1 - (M - x)/15 (x = 6, M = 10), "
    "an R2 step delivers no space heat on a clamped install and leaves no space headroom on a duty-cycle one; "
    "null control, a rule that moves nothing gives None, today's arrays",
    np.allclose(_ml_t8_r1, [1.0, 1.0 - 4.0 / 15.0, 1.0]) and _ml_t8_clamped[1] == 0.0 and _ml_t8_dc[1] == 0.0
    and _ml_t8_null == [None, None],
    f"{_ml_t8_r1} {_ml_t8_r2} {_ml_t8_clamped} {_ml_t8_dc} {_ml_t8_null}",
)
# T9: the arbiter serves, minute by minute, the legs the planner's leg_ends reads.
_ml_t9_plans = {
    "R2 sandwich": _ds_plan((0, 7.0, 8.0), (900, 0.0, 1.0)),
    "R1 lengthened": _ds_plan((0, 1.5, 1.0), (900, 1.0, 0.0)),
    "joined to the pump's hot-water leg": _ds_plan((0, 1.0, 1.0), (900, 1.0, 0.0)),
}


def _ml_t9(plan, before):
    c = _DsArb(_ML_ON)
    rec = _ds_mod.record_for(c)
    rec.loaded, rec.solve_before = True, before
    served = _ds_split(None, plan, c=c)
    rule = _ml_rule(10, 10, before)
    first, last, _two = _ds_legs.leg_ends(plan.power_schedule, plan.dhw_power_schedule, rule=rule)
    legs = _ds_legs.plan_legs(plan.power_schedule, plan.dhw_power_schedule, rule=rule)[0]
    timeline = "".join((legs[0][0] if m < legs[0][1] else legs[-1][0])[0] for m in range(15))
    return served, timeline, (_DS_LEG[served[0]], _DS_LEG[served[-1]]) == (int(first[0]), int(last[0]))


_ml_t9_runs = {name: _ml_t9(plan, before) for (name, plan), before in zip(
    _ml_t9_plans.items(), (_ds_legs.DHW, _ds_legs.SPACE, _ds_legs.DHW))}
R.check(
    "T9, arbiter and planner read one rule: the duty served each minute of a both step equals plan_legs' "
    "timeline and leg_ends' first and last leg, for a merged step, a lengthened one, and a 7.5-min hot-water "
    "leg joined to the hot-water leg the pump is in, which is today's split",
    all(served == timeline and ends for served, timeline, ends in _ml_t9_runs.values())
    and [served for served, _t, _e in _ml_t9_runs.values()] == ["d" * 15, "d" * 10 + "s" * 5, "d" * 8 + "s" * 7],
    str(_ml_t9_runs),
)


def _ml_hook(what):
    def hook(c, s):
        if s != 60:
            return
        at = _DS_T0 + timedelta(seconds=s)
        if what == "block":
            boost_mod.held_for(c).set(boost_mod.CHANNEL_DHW, True, at, block=True)
        elif what == "disinfection":
            c.disinfecting = True
        elif what == "comfort":
            c.mode = "comfort"
        elif what == "boost":
            boost_mod.held_for(c).set(boost_mod.CHANNEL_SPACE, True, at)
    return hook


_ml_t10 = {what: _ml_writes({0: _ml_dhw2, 60: _ml_space2}, hook=_ml_hook(what), until_s=300)
           for what in ("none", "boost", "block", "disinfection", "comfort")}
R.check(
    "T10, a boost, a hot-water block, a disinfection hold and a mode the plan does not command are never held: "
    "each writes its own mode at 00:01 over a 1-min hot-water leg; null control, without one the leg is held "
    "past 00:05",
    _ml_t10 == {"none": [(0, _ML_D)], "boost": [(0, _ML_D), (60, _ML_H)], "block": [(0, _ML_D), (60, _ML_H)],
                "disinfection": [(0, _ML_D), (60, _ML_HD)], "comfort": [(0, _ML_D), (60, _ML_HD)]},
    str(_ml_t10),
)
# T11: the options. Absent is 10; out of range or not a number is 10; 0 and 15 are kept.
_ml_cfg = {repr(v): (_DsConfig.from_mapping({"mode_leg_heat_min_minutes": v}).mode_leg_heat_min_minutes,
                     _DsConfig.from_mapping({"mode_leg_dhw_min_minutes": v}).mode_leg_dhw_min_minutes)
           for v in (0, 15, 15.5, -1, "x", None, float("nan"))}
from heatpump_optimizer import config_flow as _ml_cf, const as _ml_const  # noqa: E402
from heatpump_optimizer import optimizer as _ml_om  # noqa: E402

_ml_rows = {f.key: (f.step, f.default, f.widget.config["min"], f.widget.config["max"]) for f in _ml_cf._OPTION_FIELDS
            if f.key in (_ml_const.CONF_MODE_LEG_HEAT_MIN_MINUTES, _ml_const.CONF_MODE_LEG_DHW_MIN_MINUTES)}
_ml_texts = {name: json.loads((_ds_pkg / name).read_text())["options"]["step"]["entities_pump"]
             for name in ("strings.json", "translations/en.json", "translations/sv.json", "translations/de.json")}
_ml_c13 = _DsArb({"mode_leg_heat_min_minutes": 13, "mode_leg_dhw_min_minutes": 12})
_ml_fields = _ds_mod.planner_fields(_ml_c13, _DsConfig.from_mapping(_ml_c13._config))
_ml_solve = _ml_om._leg_rule(SimpleNamespace(config=_ml_om.OptimizationConfig(**_ml_fields)))
_ml_arb = _ds_mod.leg_rule(_ds_mod.record_for(_ml_c13), _DsConfig.from_mapping(_ml_c13._config))
R.check(
    "T11, the options: absent reads 10 (DEFAULT_MODE_LEG_MIN_MINUTES); 0 and 15 are kept, and 15.5, -1, text, "
    "None and NaN read the default; both rows sit on the entities_pump page with default 10 and bounds "
    "0..LEG_MIN_MAX_MINUTES, labelled and described in strings.json and the three translations; N = 13 and "
    "M = 12 reach both the solve's rule and the arbiter's",
    _DsConfig.from_mapping({}).mode_leg_heat_min_minutes == _DsConfig.from_mapping({}).mode_leg_dhw_min_minutes
    == _ml_const.DEFAULT_MODE_LEG_MIN_MINUTES == 10.0
    and _ml_cfg == {"0": (0.0, 0.0), "15": (15.0, 15.0), "15.5": (10.0, 10.0), "-1": (10.0, 10.0),
                    "'x'": (10.0, 10.0), "None": (10.0, 10.0), "nan": (10.0, 10.0)}
    and set(_ml_rows.values()) == {("entities_pump", 10.0, 0, _ds_legs.LEG_MIN_MAX_MINUTES)} and len(_ml_rows) == 2
    and _ds_legs.LEG_MIN_MAX_MINUTES == 15
    and all(key in text[part] for text in _ml_texts.values() for part in ("data", "data_description")
            for key in _ml_rows)
    and (_ml_solve.heat_min, _ml_solve.dhw_min) == (_ml_arb.heat_min, _ml_arb.dhw_min) == (13.0, 12.0),
    f"{_ml_cfg} {_ml_rows} {_ml_solve} {_ml_arb}",
)
# The left neighbour: the leg the pump is in as a solve starts is step 0's left in both rules.
_ml_bc = _DsArb(_ML_ON)
_ml_brec = _ds_mod.record_for(_ml_bc)
_ml_brec.leg = (_ML_D, _DS_T0, _ML_H)
_ml_before = (_ds_mod.planner_fields(_ml_bc, _DsConfig.from_mapping(_ml_bc._config))["duty_leg_before"],
              _ml_brec.solve_before,
              _ml_legs([1.5, 1.0], [1.0, 0.0], dhw=10, before=_ds_legs.DHW)[0],
              _ml_legs([1.5, 1.0], [1.0, 0.0], dhw=10, before=_ds_legs.SPACE)[0])
R.check(
    "the leg the pump is in reaches the solve as step 0's left neighbour and the arbiter reads it back: a pump in "
    "hot water joins step 0's 6-min hot-water leg to it (unchanged); null control, a pump in heating lengthens it",
    _ml_before == (_ds_legs.DHW, _ds_legs.DHW, "dhw:6 space:9", "dhw:10 space:5"),
    str(_ml_before),
)
# The solve's own rule carries it (#3869 review, block 2): optimizer._leg_rule's
# legs, priced from OptimizationConfig.duty_leg_before, are the arbiter's. A rule
# that dropped the neighbour would price a lengthened hot-water leg the arbiter,
# which reads rec.solve_before, never serves.
_ml_solve_legs = {
    before: " ".join(f"{d}:{m:g}" for d, m in _ds_legs.plan_legs(
        [1.5, 1.0], [1.0, 0.0], rule=_ml_om._leg_rule(SimpleNamespace(config=_ml_om.OptimizationConfig(
            mode_leg_heat_min_minutes=0.0, mode_leg_dhw_min_minutes=10.0, duty_leg_before=before))))[0])
    for before in (_ds_legs.DHW, _ds_legs.SPACE)
}
R.check(
    "the solve's leg rule (optimizer._leg_rule) joins step 0's 6-min hot-water leg to a pump in hot water; "
    "null control, a pump in heating lengthens it to 10",
    _ml_solve_legs == {_ds_legs.DHW: "dhw:6 space:9", _ds_legs.SPACE: "dhw:10 space:5"},
    str(_ml_solve_legs),
)
# The leg record: heard from every landed mode write, before the store is loaded.
_ml_rc = _ds_mod._Record(None, None)
_ds_mod.note_mode_write(_ml_rc, _DS_T0, None, _ML_H, _ds_mod.SwitchContext())
_ds_mod.note_mode_write(_ml_rc, _DS_T0 + timedelta(minutes=1), _ML_H, _ML_H, _ds_mod.SwitchContext())
_ml_leg1 = _ml_rc.leg
_ds_mod.note_mode_write(_ml_rc, _DS_T0 + timedelta(minutes=2), _ML_H, _ML_D, _ds_mod.SwitchContext())
R.check(
    "the leg record starts at a mode change and not at a re-send, names the mode before it, and is kept by a "
    "record whose store is not read (a restart's empty record holds nothing)",
    _ml_leg1 == (_ML_H, _DS_T0, None) and _ml_rc.leg == (_ML_D, _DS_T0 + timedelta(minutes=2), _ML_H)
    and not _ml_rc.loaded,
    f"{_ml_leg1} {_ml_rc.leg}",
)
# A leg whose stamp is ahead of now has an unknowable age and holds nothing.
_ml_fut = _ds_mod._Record(None, None, leg=(_ML_D, _DS_T0 + timedelta(minutes=5), _ML_H))
_ml_fut_duty = _ds_mod._kept_leg(_ml_fut, "space", _DS_T0, _ml_rule(10, 10),
                                 _ds_legs.plan_legs([1.0, 1.0], [0.0, 0.0]), _DS_T0)
_ml_now_duty = _ds_mod._kept_leg(_ds_mod._Record(None, None, leg=(_ML_D, _DS_T0, _ML_H)), "space",
                                 _DS_T0 + timedelta(minutes=5), _ml_rule(10, 10),
                                 _ds_legs.plan_legs([1.0, 1.0], [0.0, 0.0]), _DS_T0)
R.check(
    "a hot-water leg stamped ahead of the reading clock is not held (its age is unknowable, never 0); null "
    "control, the same leg 5 min old is held",
    _ml_fut_duty == "space" and _ml_now_duty == "dhw",
    f"{_ml_fut_duty} {_ml_now_duty}",
)
# The minimum legs keep only a single duty: idle and an unknown duty pass a young
# hot-water leg through (#3869 review, round 4: each bound below was unpinned).
_ml_young = _ds_mod._Record(None, None, leg=(_ML_D, _DS_T0, _ML_H))
_ml_space_plan = _ds_legs.plan_legs([1.0, 1.0], [0.0, 0.0])
_ml_pass = [_ds_mod._kept_leg(_ml_young, wanted, _DS_T0 + timedelta(minutes=2), _ml_rule(10, 10), _ml_space_plan,
                              _DS_T0) for wanted in ("idle", None, "space")]
R.check(
    "a 2-min hot-water leg under a 10-min minimum passes idle and an unknown duty through unchanged; "
    "null control, it holds against heating",
    _ml_pass == ["idle", None, "dhw"],
    str(_ml_pass),
)
# The hot-water minimum's two ends: a leg entered this instant is held, and one
# exactly the minimum old is not.
_ml_ends = [_ds_mod._kept_leg(_ml_young, "space", _DS_T0 + timedelta(minutes=m), _ml_rule(0, 10), _ml_space_plan,
                              _DS_T0) for m in (0, 10)]
R.check(
    "a hot-water leg is held from the instant it starts (age 0) and released when exactly its 10-min minimum old",
    _ml_ends == ["dhw", "space"],
    str(_ml_ends),
)
# Entering heating needs the plan to keep it at least the heating minimum: a
# space-first step of 10 min heating keeps exactly 10 and is entered; one of 9 is not.
_ml_old = _ds_mod._Record(None, None, leg=(_ML_D, _DS_T0 - timedelta(minutes=30), _ML_H))
_ml_enter = [_ds_mod._kept_leg(_ml_old, "space", _DS_T0, _ml_rule(10, 10),
                               _ds_legs.plan_legs([space], [1.0], rule=_ds_legs.LegRule("space", None)), _DS_T0)
             for space in (2.0, 1.5)]
R.check(
    "a heating leg the plan keeps exactly the 10-min heating minimum is entered; null control, one kept 9 min is "
    "not, and the 30-min-old hot-water leg stays",
    _ml_enter == ["space", "dhw"],
    str(_ml_enter),
)
# A heating minimum of 0 keeps nothing: heating is entered even where the plan's
# step holds hot water, at the step's start and 5 min into it.
_ml_zero = [_ds_mod._kept_leg(_ml_old, "space", _DS_T0 + timedelta(minutes=m), _ml_rule(0, 10),
                              _ds_legs.plan_legs([0.0], [1.0]), _DS_T0) for m in (0, 5)]
R.check(
    "with a heating minimum of 0, heating is entered from an old hot-water leg though the plan's step holds hot "
    "water, at the step's start and 5 min into it",
    _ml_zero == ["space", "space"],
    str(_ml_zero),
)
# Heating's share of a step never goes below 0. Take a step whose heating leg
# the hot-water minimum shortened from 10 to 5 min, moving 1/3 of it. Charged a
# stop's lost time of 0.8 of a step, it keeps 0, not -0.13.
_ml_avail = [float(_ds_legs.availability([2.0], [1.0], lost, rule=_ml_rule(0, 10))[0]) for lost in (0.8, 0.2)]
R.check(
    "a step that loses 1/3 to the hot-water minimum and 0.8 to a stop leaves heating a share of 0, never negative; "
    "null control, a 0.2 stop leaves 1 - 1/3 - 0.2",
    _ml_avail[0] == 0.0 and abs(_ml_avail[1] - (1.0 - 5.0 / 15.0 - 0.2)) < 1e-12,
    str(_ml_avail),
)

# R11-OWNER-MODE-LEGS: a solve prices the heating minutes the minimum legs move
# to hot water even where no stop is priced; a 7.5-min heating leg between
# hot-water legs at N = 10 is served as hot water.
_dsp_ml_opt = _dsp_opt()
_dsp_ml_opt.config.mode_leg_heat_min_minutes = 10.0
_dsp_ml = (_dsp_om._stop_availability(_dsp_ml_opt, np.array([0.0, 2.0, 0.0]), np.array([1.0, 2.0, 1.0]), 5.5),
           _dsp_om._stop_availability(_dsp_opt(), np.array([0.0, 2.0, 0.0]), np.array([1.0, 2.0, 1.0]), 5.5))
R.check(
    "a solve with no stop priced reads the minimum legs' availability (half of a merged both step's heating "
    "minutes gone); null control, the same solve with the options at 0 reads None, today's arrays",
    _dsp_ml[0] is not None and _dsp_ml[0].tolist() == [1.0, 0.5, 1.0] and _dsp_ml[1] is None,
    str(_dsp_ml),
)

# T2f (R11-OWNER-FROST-HOLD's pin, built here as #3869 merges second): a frost hold standing while a hot-water leg
# younger than its minimum is latched writes the frost row (Heating) at once, and does not keep the hot-water leg.
# The hold is set by the production writer ``frost_hold.gate`` on the pass's OFF, as the coordinator's supply gate
# does; with no outdoor reading the latch is set. Every number is invented.
_ML_FROST = {**_ML_ON, "frost_hold": True, "frost_hold_below_c": 2.0, "heat_pump_switch_entity": "switch.hp"}


def _ml_frost_from(second):
    def hook(c, s):
        c.hass.states.set("switch.hp", FakeState("on"))
        if s >= second:
            _ml_frost_hold.gate(_sa_pa.state_for(c), c.arbiter_inputs, False, _DS_T0 + timedelta(seconds=s))
    return hook


_ml_t2f = {
    "frost": _ml_writes({0: _ml_dhw2, 60: _ml_space2}, _ML_FROST, hook=_ml_frost_from(60)),
    "no frost": _ml_writes({0: _ml_dhw2, 60: _ml_space2}, _ML_FROST, hook=_ml_frost_from(10 ** 6)),
    "frost, leg already 10.5 min old": _ml_writes({0: _ml_dhw2, 630: _ml_space2}, _ML_FROST, hook=_ml_frost_from(630)),
}
R.check(
    "T2f, a frost hold standing at 00:01 over a hot-water leg 1 min old writes Heating at 00:01, not at 00:10 "
    "when the leg's minimum ends; null controls, the same re-solve with no hold keeps hot water to 00:10, and "
    "a hold over a leg already 10.5 min old writes Heating at once",
    _ml_t2f == {"frost": [(0, _ML_D), (60, _ML_H)], "no frost": [(0, _ML_D), (600, _ML_H)],
                "frost, leg already 10.5 min old": [(0, _ML_D), (630, _ML_H)]},
    str(_ml_t2f),
)


# The supply-switch rule-three plant, as the frozen script's "supply switch: minimum
# run and pause, restart" span builds it: one pass's inputs at ``minute`` past
# _SA_T0, and a boost state with nothing active.
_SA_T0 = datetime(2026, 1, 10, 6, 0, tzinfo=UTC)


def _sh_inputs(minute, *, dhw=False, cold=False, disinfecting=False, state="off", nodhw=False):
    hass = FakeHass({"switch.hp": FakeState(state, last_updated=_SA_T0 - timedelta(hours=1))})
    plan = SimpleNamespace(
        timestamps=[_SA_T0, _SA_T0 + timedelta(minutes=15)],
        power_schedule=[0.0 if dhw else 1.5, 0.0], dhw_power_schedule=[1.5 if dhw else 0.0, 0.0])
    return lambda: _sa_pa.ArbiterInputs(
        hass=hass, config={"heat_pump_switch_entity": "switch.hp"}, mode="auto", plan=plan,
        plan_stale=False, entry_released=False,
        state=SimpleNamespace(dhw_temperature=40.0 if cold == "edge" else 35.0 if cold else 50.0),
        thermal=None, params=SimpleNamespace(dhw_min_temp=40.0) if nodhw else SimpleNamespace(dhw_enabled=True, dhw_min_temp=40.0),
        action={"heat_pump_on": True}, measured_power_kw=None, disinfecting=disinfecting)


_sh_none = SimpleNamespace(active=lambda _c, _n: False)


R.section("R11 seam actuation writes — the added write rails, each driven at its own branch")
# Each check drives one rail #3897 added and reads the value the rail decides;
# the arm beside it is its null control (the same drive the rail lets through).
import asyncio as _rb_asyncio  # noqa: E402
from datetime import timedelta as _rb_td  # noqa: E402
from types import SimpleNamespace as _rb_ns  # noqa: E402
from harness import FakeEntry as _rb_entry, FakeHass as _rb_hass  # noqa: E402
from heatpump_optimizer import pump_arbiter as _rb_pa  # noqa: E402
from heatpump_optimizer.const import CONF_ECL110_DISPLACE_SET_TOPIC as _rb_set_key  # noqa: E402


def _rb_coord(states=None, **extra):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", **extra}
    return Coord(_rb_hass(dict(states or {})), _rb_entry(data=cfg))


def _rb_freq(attrs=True, **extra):
    """A control-stage coordinator whose map has evidence for 45 Hz at 2 kW."""
    state = FakeState("45", attributes={"min": 20.0, "max": 120.0} if attrs else {})
    c = _rb_coord({"number.freq": state}, compressor_freq_entity="number.freq",
                  freq_control_mode="control", **extra)
    c._measured_power = 2.0
    c._current_action = {"power": 1.5, "dhw_power": 0.5}
    for _ in range(FREQ_MIN_SAMPLES + 1):
        c._freq_map.observe(45.0, 2.0, 20.0, 120.0)
    c._freq_last_write = None
    return c


def _rb_sent(c):
    return [d["value"] for dom, svc, d in c.hass.services.calls if (dom, svc) == ("number", "set_value")]


# coordinator._command_frequency: a write the watchdog dedups stamps no rate
# limit — else the next real change waits five minutes for a write never made.
_rb_dd = _rb_freq()
_rb_dd_ret = _rb_asyncio.run(_rb_dd._command_frequency())
_rb_dd_first = (_rb_sent(_rb_dd), _rb_dd._freq_last_write is not None, _rb_dd_ret)
_rb_dd._freq_last_write = None
_rb_asyncio.run(_rb_dd._command_frequency())
R.check(
    "a deduplicated frequency write stamps no rate limit; null control, the first write sent, stamped "
    "and returned False (sent, so nothing pending for the step tick)",
    _rb_dd_first[:2] == ([45.0], True) and _rb_dd_first[2] is False and _rb_sent(_rb_dd) == [45.0] and _rb_dd._freq_last_write is None,
    f"first={_rb_dd_first} sent={_rb_sent(_rb_dd)} stamp={_rb_dd._freq_last_write}",
)

# A send that raises records nothing: no stamp, no command.
_rb_er = _rb_freq()


async def _rb_boom(*_a, **_k):
    raise RuntimeError("number.set_value failed")


_rb_er.hass.services.async_call = _rb_boom
_rb_asyncio.run(_rb_er._command_frequency())
R.check(
    "a frequency send that raises stamps no rate limit and records no command",
    _rb_er._freq_last_write is None and _rb_er._freq_watchdog.commanded is None,
    f"stamp={_rb_er._freq_last_write} commanded={_rb_er._freq_watchdog.commanded}",
)

# The clamp to the stage's range holds whatever the map answers, on an entity
# stating no range of its own (where the grid snap clamps nothing).
_rb_cl = {}
for _rb_ans in (130.0, 60.0):
    _rb_c = _rb_freq(attrs=False, compressor_freq_min_hz=20.0, compressor_freq_max_hz=100.0)
    _rb_c._freq_map.recommend = lambda *_a, _v=_rb_ans: _v
    _rb_asyncio.run(_rb_c._command_frequency())
    _rb_cl[_rb_ans] = _rb_sent(_rb_c)
R.check(
    "a map answer above the configured maximum is written at the maximum; null control, one inside it unchanged",
    _rb_cl == {130.0: [100.0], 60.0: [60.0]},
    repr(_rb_cl),
)

# coordinator.async_publish_ecl110_command: at a step boundary an unchanged
# displace and supply publish nothing; a changed one, or a non-boundary call, does.
_rb_ecl = _rb_coord(**{_rb_set_key: "ecl110/displace/set"})


def _rb_pubs():
    return sum(1 for dom, svc, _d in _rb_ecl.hass.services.calls if (dom, svc) == ("mqtt", "publish"))


_rb_asyncio.run(_rb_ecl.async_publish_ecl110_command(5.0, True))
_rb_e0 = _rb_pubs()
_rb_asyncio.run(_rb_ecl.async_publish_ecl110_command(5.0, True, boundary=True))
_rb_e1 = _rb_pubs()
_rb_asyncio.run(_rb_ecl.async_publish_ecl110_command(5.0, True))
_rb_e2 = _rb_pubs()
_rb_asyncio.run(_rb_ecl.async_publish_ecl110_command(6.0, True, boundary=True))
_rb_e3 = _rb_pubs()
R.check(
    "an unchanged ECL110 command at a step boundary publishes nothing; null controls, a non-boundary "
    "repeat and a changed boundary value each publish",
    _rb_e0 > 0 and _rb_e1 == _rb_e0 and _rb_e2 > _rb_e1 and _rb_e3 > _rb_e2,
    f"{(_rb_e0, _rb_e1, _rb_e2, _rb_e3)}",
)

# coordinator._cut_action: the re-cut (no optimizer) re-lays the boost overlay;
# a cut by the cycle's optimizer leaves the overlay to the cycle.
_rb_cut = _rb_coord()
_rb_laid = []
_rb_cut._overlay_boost = lambda: _rb_laid.append("overlay")
_rb_cut._optimization_result = None
_rb_cut._cut_action()
_rb_cut._cut_action(_rb_ns())
R.check(
    "a re-cut re-lays the boost overlay, a cut by the optimizer does not",
    _rb_laid == ["overlay"],
    repr(_rb_laid),
)

_rb_t0 = _SA_T0 + _rb_td(minutes=3)


# pump_arbiter.step_transition: where the step's tail ran, the transition does
# not publish again; at a step already cut, it publishes and runs no tail.
async def _rb_transition(cut):
    held = _rb_pa.ArbiterState()
    inp = _sh_inputs(3)()
    ran, published = [], []

    async def _tail(**kw):
        ran.append(kw.get("reason"))
        return False

    async def _publish():
        published.append(True)

    async def _write(_on):
        return None

    held.wiring = _rb_pa.SupplyWiring(lambda: inp, _sh_none, _write, tail=_tail)
    if cut:
        held.step_cut = _rb_pa.plan_step_start(_rb_t0)
    await _rb_pa.step_transition(held, _publish, "peak_guard", _rb_t0)
    return ran, published


_rb_tr = {_rb_k: _rb_asyncio.run(_rb_transition(_rb_k)) for _rb_k in (False, True)}
R.check(
    "a transition that ran the step's tail does not publish again; null control, at a step already cut it publishes",
    _rb_tr == {False: (["peak_guard"], []), True: ([], [True])},
    repr(_rb_tr),
)


R.section("#3795: the seen-sets hold the persisted retention window")
# The fixtures this span's checks read from tests/features.py, rebuilt here (a seam script shares no process with the frozen file).
def _t2_quarterly(day, base=1.0):
    """The same day at 15-minute resolution, all 96 marks present."""
    return [
        {
            "starts_at": f"{day}T{h:02d}:{15 * q:02d}:00",
            "total": base + 0.5 * (h % 6) + 0.1 * q,
        }
        for h in range(24)
        for q in range(4)
    ]
# -- #3795: the seen-sets hold the persisted retention window, no more -----
# `store_payload` keeps the newest days of each set, so a restart bounded
# them and an uptime did not: one long-lived learner kept every day it had
# ever folded. The window is read off the payload (what a restart keeps),
# never restated here, and the production constant is checked against it.
from datetime import date as _ret_date, timedelta as _ret_timedelta  # noqa: E402

from heatpump_optimizer import price_model as _ret_pm  # noqa: E402


def _ret_days(count):
    return [
        (_ret_date(2026, 1, 1) + _ret_timedelta(days=d)).isoformat()
        for d in range(count)
    ]


def _ret_folded(count):
    """One learner, never restarted, folding `count` quarter-resolution days."""
    learner = _ret_pm.PriceShapeLearner()
    for day in _ret_days(count):
        learner.fold(_t2_quarterly(day))
    return learner


_RET_BEYOND = 30
_ret_probe = _ret_pm.PriceShapeLearner()
_ret_probe.days_seen = set(_ret_days(1000))
_RET_WINDOW = len(_ret_probe.store_payload()["days_seen"])
R.check(
    "#3795: the retention constant is the window the payload persists",
    getattr(_ret_pm, "DAYS_SEEN_RETENTION", None) == _RET_WINDOW
    and 0 < _RET_WINDOW < 1000,
    f"constant {getattr(_ret_pm, 'DAYS_SEEN_RETENTION', None)!r} "
    f"payload keeps {_RET_WINDOW}",
)

_ret_long = _ret_folded(_RET_WINDOW + _RET_BEYOND)
_ret_newest = set(_ret_days(_RET_WINDOW + _RET_BEYOND)[-_RET_WINDOW:])
R.check(
    "#3795: after window+N folded days both seen-sets hold the newest window",
    _ret_long.days_seen == _ret_newest
    and _ret_long.quarter_days_seen == _ret_newest,
    f"days {len(_ret_long.days_seen)} qdays {len(_ret_long.quarter_days_seen)} "
    f"window {_RET_WINDOW} -- an uptime must hold what a restart would",
)
R.check(
    "#3795: the bound re-folds nothing -- every day entered the model once",
    sum(_ret_long.model.days) == _RET_WINDOW + _RET_BEYOND
    and sum(_ret_long.model.quarter_days) == _RET_WINDOW + _RET_BEYOND
    and _ret_long.fold(_t2_quarterly(max(_ret_newest))) is False,
    f"model days {_ret_long.model.days} quarter days "
    f"{_ret_long.model.quarter_days} over {_RET_WINDOW + _RET_BEYOND} folds",
)

_ret_loaded = _ret_pm.PriceShapeLearner()
_ret_loaded.restore(
    {
        "model": {},
        "days_seen": _ret_days(_RET_WINDOW + _RET_BEYOND),
        "quarter_days_seen": _ret_days(_RET_WINDOW + _RET_BEYOND),
    }
)
R.check(
    "#3795: a stored list longer than the window is pruned on load",
    _ret_loaded.days_seen == _ret_newest
    and _ret_loaded.quarter_days_seen == _ret_newest,
    f"days {len(_ret_loaded.days_seen)} qdays "
    f"{len(_ret_loaded.quarter_days_seen)} window {_RET_WINDOW}",
)

# Null control: inside the window the bound evicts nothing, on either path.
_ret_exact = _ret_folded(_RET_WINDOW)
_ret_exact_loaded = _ret_pm.PriceShapeLearner()
_ret_exact_loaded.restore(
    {"model": {}, "days_seen": _ret_days(_RET_WINDOW),
     "quarter_days_seen": _ret_days(_RET_WINDOW - 1)}
)
R.check(
    "#3795 null: exactly a window of days is kept whole, folded or loaded",
    _ret_exact.days_seen == set(_ret_days(_RET_WINDOW))
    and _ret_exact.quarter_days_seen == set(_ret_days(_RET_WINDOW))
    and _ret_exact_loaded.days_seen == set(_ret_days(_RET_WINDOW))
    and _ret_exact_loaded.quarter_days_seen == set(_ret_days(_RET_WINDOW - 1)),
    f"folded {len(_ret_exact.days_seen)}/{len(_ret_exact.quarter_days_seen)} "
    f"loaded {len(_ret_exact_loaded.days_seen)}/"
    f"{len(_ret_exact_loaded.quarter_days_seen)} window {_RET_WINDOW}",
)

# The previous release persisted the newest 90 days of each set. That literal
# is the stored state of every install in the field, so it is stated here:
# a narrower window would forget days a restart used to remember.
_RET_PREVIOUS_RELEASE_DAYS = 90
_ret_previous = _ret_pm.PriceShapeLearner()
_ret_previous.restore(
    {
        "model": {},
        "days_seen": _ret_days(_RET_PREVIOUS_RELEASE_DAYS),
        "quarter_days_seen": _ret_days(_RET_PREVIOUS_RELEASE_DAYS),
    }
)
R.check(
    "#3795: a full list the previous release stored loads whole",
    _ret_previous.days_seen == set(_ret_days(_RET_PREVIOUS_RELEASE_DAYS))
    and _ret_previous.quarter_days_seen
    == set(_ret_days(_RET_PREVIOUS_RELEASE_DAYS))
    and _RET_WINDOW == _RET_PREVIOUS_RELEASE_DAYS,
    f"days {len(_ret_previous.days_seen)} qdays "
    f"{len(_ret_previous.quarter_days_seen)} window {_RET_WINDOW}",
)

sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))
