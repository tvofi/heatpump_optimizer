"""Feature checks of the plan seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).

    PYTHONPATH=tests/hastub python tests/features_plan.py

The frozen feature script takes no new span and no new line
(dev/audit/harnesses/features_freeze.py). A span whose production modules
are mostly the plan seam's runs here instead, in its own process. Its
fixtures are built below rather than imported: a seam script shares no
process and no kill path with the frozen file.

The spans here:

- R11-OWNER-MODE-LEGS (#3859): the minimum heating and hot-water mode legs,
  through ``duty_legs`` (the plan rule), ``duty_switch`` (the execution
  check) and ``optimizer`` (the solve's availability).
- R11-OUTSIDE-HONEST-DHW-RUNS (#3805): hot-water charges committed as runs
  (``dhw_charges``), and the commit stage of a solve that prices a stop.
- R11-OUTSIDE-START-APPROACH (#3907): a run's first steps draw what the
  pump draws (``approach``, ``runs.received``, ``draw_range``).

- R11-D12-CAUSE-LANGUAGE-POLICY (#3798): each failure class's translation key
  and placeholder values, through ``price_model``, ``comfort_band`` and
  ``solve_gate`` (with the store's and the pump arbiter's repairs).

The span 'R11 seam actuation writes' (#3897) drives each write rail the step
tick added, at its own branch, through ``pump_arbiter`` and ``freq_control``.
"""
from __future__ import annotations

import asyncio as _asyncio
import json
import sys
from datetime import datetime, timedelta
from types import SimpleNamespace

import numpy as np
from homeassistant.util import dt as _sa_dt

from harness import FakeEntry as _DsFakeEntry, FakeHass, FakeState, Results, UTC
from profiles import solve_inputs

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
from plants import _DS_T0, _DS_OPTS, _DS_LEG, _ML_OFF, _ds_plan, _ds_pkg  # noqa: E402
from plants import _SA_T0, _sh_inputs, _sh_none  # noqa: E402
R.section("The all-off arm prices its hot water at its own walk (R11-NIGHTLY-COLD-RANK P2, #4183)")
# design/r11-nightly-cold-rank 5c457b70: on a coil the all-off arm (D0-s3-02) ships only its own
# self-priced loop build, priced at W(S, D) (_walk_inputs), or is withdrawn. Each row is the P1
# fixture under the spies above; "forced" ranks the all-off arm in (_better_objective returns its
# right argument, the all-off arm ranked last), the reviewer's forced predicate on #4183.
from plants import (  # noqa: E402
    _wf_mod,
    _wf_tm,
    _wf_mk,
    _WF_START,
    _WF_SC,
    _WfPlanner,
    _WF_ADOPT_ATOL,
    _WF_WOOD_CAP_K,
    _WF_DRAW_CAP_KW,
    _wf_window,
    _wf_one,
    _wf_pair,
    _wf_verdict,
    _wf_real_sim,
    _wf_real_red,
    _wf_real_pd,
    _wf_real_build,
    _wf_real_joint,
    _wf_real_lowest,
    _wf_applied,
    _wf_pd,
    _wf_builds,
    _wf_joints,
    _wf_walks,
    _wf_shipped,
    _wf_sim_spy,
    _wf_red_spy,
    _wf_pd_spy,
    _wf_build_spy,
    _wf_joint_spy,
    _wf_lowest_spy,
)
from heatpump_optimizer.runs import Approach as _CrApproach  # noqa: E402
_cr_ext = np.zeros(len(_wf_mk(**_WF_SC["wood_coil"])["prices"]))
_cr_ext[:96] = 8.0 * (1.0 - np.arange(min(96, _cr_ext.size)) / 96.0)  # P1's fade-8 kW heat, as tests/features_model.py
_cr_real_avoid, _cr_real_loop = _wf_mod._avoid_priced_switches, _wf_mod._published_walk
_cr_rec: dict = {}


def _cr_avoid_spy(*a, **k):
    _cr_rec["avoid_arms"].append(sys._getframe(1).f_locals.get("arm"))
    return _cr_real_avoid(*a, **k)


def _cr_loop_spy(*a):
    out = _cr_real_loop(*a)
    if a[7] == "off" and a[8] is not None:  # the all-off arm on a coil: its self-pricing loop's result
        _cr_rec["loops"].append(out)
    return out


def _cr_fc_spy(self, h, *a, **k):
    _cr_rec.setdefault("hp", (self, h))
    return _cr_real_fc(self, h, *a, **k)


_cr_real_fc = _WfPlanner._dhw_coil_wood_forecast


def _cr_scope_spy(*a, **k):
    caller = sys._getframe(1)
    if caller.f_code.co_name == "_solve_space" and caller.f_locals.get("arm") == "off":
        _cr_rec["off_scopes"].append((a[2] is caller.f_locals["init_base"], caller.f_locals["warm_start"] is not None))
    return _cr_real_scope(*a, **k)


_cr_real_scope = _wf_mod._space_scope


def _cr_better_spy(left, right):
    _cr_rec["ranked"].append((left, right))
    return right if _cr_rec["force"] else _wf_real_better(left, right)


_wf_real_better = _wf_mod._better_objective


import dataclasses  # noqa: E402


def _cr_solve(force=True, opt=None, params=None, state=None, config=None, extra=(), pins=None, approach=None,
              blocked=False, gate=None):
    """One wood_coil solve with the P1 fade-8 kW heat, every record spied; the row's verdict and records."""
    sc = dict(_WF_SC["wood_coil"])
    sc["config_overrides"] = {**sc["config_overrides"], **(config or {})}
    sc["state_overrides"] = {**sc["state_overrides"], **(state or {})}
    b = _wf_mk(**sc, opt_overrides=opt, param_overrides=params)
    for rows in (_wf_applied, _wf_pd, _wf_builds, _wf_joints, _wf_walks, _wf_shipped):
        rows.clear()
    _cr_rec.clear()
    _cr_rec.update(avoid_arms=[], loops=[], ranked=[], joint_space=[], off_scopes=[], force=force, gate=gate)
    patches = [
        (_wf_tm.ThermalModel, "simulate_trajectory_with_dhw", _wf_sim_spy), (_wf_tm, "dhw_coil_draw_reduction", _wf_red_spy),
        (_WfPlanner, "_dhw_planner_draws", _wf_pd_spy), (_WfPlanner, "_build_dhw_requirements", _wf_build_spy),
        (_wf_mod, "_realize_joint", _wf_joint_spy), (_wf_mod, "_lowest_arm", _wf_lowest_spy),
        (_wf_mod, "_avoid_priced_switches", _cr_avoid_spy), (_wf_mod, "_published_walk", _cr_loop_spy),
        (_wf_mod, "_better_objective", _cr_better_spy), (_WfPlanner, "_dhw_coil_wood_forecast", _cr_fc_spy),
        (_wf_mod, "_space_scope", _cr_scope_spy), *extra,
    ]
    saved = [(o, n, getattr(o, n)) for o, n, _ in patches]
    try:
        for o, n, v in patches:
            setattr(o, n, v)
        res = b["optimizer"].optimize(inputs=dataclasses.replace(solve_inputs(
            initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
            precipitation=b["rain"], solar_radiation=b["solar"], start_time=_WF_START, external_heat_kw=_cr_ext,
            space_pins=pins, space_blocked=blocked), approach=approach))
    finally:
        for o, n, v in saved:
            setattr(o, n, v)
    shipped = _wf_shipped[-1]
    p, walk, _, _, why = _wf_pair(_wf_builds, _wf_joints, _wf_walks, shipped)
    ok = _wf_verdict(_wf_builds, _wf_joints, _wf_walks, shipped, len(np.asarray(res.dhw_power_schedule)))
    return SimpleNamespace(res=res, shipped=shipped, p=p, walk=walk, ok=ok, why=why, builds=list(_wf_builds),
                           joints=list(_wf_joints), store=b["optimizer"].model.params.buffer_is_store, **_cr_rec)


def _cr_site(row):
    return None if row.p is None else row.p.site


def _cr_loop_builds(row):
    return sum(x.site == "_published_walk" for x in row.builds)


# T1: forced, the all-off arm ships its loop's last build, both P1 caps hold, and the published DHW floor
# is that build's requirement (outer-plan-fields). Red at 45822d096a: 0.0622 K / 5.8e-4 kW, P = the entry build.
# The hot-water gate is held open here (orchestrator ruling 2026-12-12 14:02Z): on this fixture it fires, the
# row after this one.
_cr1 = _cr_solve(extra=[(_wf_mod, "_off_breaches_hot_water", lambda off, descended: False)])
R.check("T1: a forced all-off arm on a coil ships its self-priced build within both P1 caps",
        _cr1.ok[:2] == (True, True) and _cr_site(_cr1) == "_published_walk"
        and _cr1.shipped.kept[1] is _cr1.p.requirement and len(_cr1.loops) == 1 and _cr1.loops[0] is not None
        and _cr1.store,
        f"{_cr1.ok[2]}; loops {len(_cr1.loops)}; buffer a store {_cr1.store}")
_cr_ib = {"w": [], "a": [], "base": []}
_cr_pgw, _cr_aw, _cr_ss = (_wf_mod._price_guess_weights, _wf_mod.HeatPumpOptimizer._anticipatory_weights,
                           _wf_mod.HeatPumpOptimizer._solve_space)


def _cr_ib_spy(store, real):
    def spy(*args, **kwargs):
        out = real(*args, **kwargs)
        _cr_ib[store].append(np.array(out, dtype=float))
        return out
    return spy


def _cr_ss_spy(self, dhw_plan, warm_start, h, p_max, init_base, *args, **kwargs):
    shape = _cr_ib["w"][-1] * _cr_ib["a"][-1] if _cr_ib["w"] and _cr_ib["a"] else None
    _cr_ib["base"].append((np.array(init_base, dtype=float), p_max, self.model.params.min_electrical_power, shape))
    return _cr_ss(self, dhw_plan, warm_start, h, p_max, init_base, *args, **kwargs)


# The all-off arm stands undescended at its initial guess, so the guess band is behaviour, not a solver hint.
# Every space solve starts inside [0.5 p_min, 0.8 p_max]. At a 2 kW floor the unbanded shape falls under it on
# this fixture, so the band is exercised rather than met by the inputs alone.
_cr_solve(params={"min_electrical_power": 2.0},
          extra=[(_wf_mod, "_price_guess_weights", _cr_ib_spy("w", _cr_pgw)),
                 (_wf_mod.HeatPumpOptimizer, "_anticipatory_weights", _cr_ib_spy("a", _cr_aw)),
                 (_wf_mod.HeatPumpOptimizer, "_solve_space", _cr_ss_spy)])
_cr_ib_base, _cr_ib_pmax, _cr_ib_pmin, _cr_ib_shape = _cr_ib["base"][0] if _cr_ib["base"] else (np.zeros(0), 0, 0, None)
_cr_ib_raw = np.zeros(0) if _cr_ib_shape is None else _cr_ib_pmax * 0.6 * _cr_ib_shape
_cr_ib_lo, _cr_ib_hi = 0.5 * _cr_ib_pmin, 0.8 * _cr_ib_pmax
R.check("every space solve starts inside the guess band [0.5 p_min, 0.8 p_max], which the fixture's shape leaves",
        len(_cr_ib["base"]) > 0 and _cr_ib_raw.shape == _cr_ib_base.shape
        and bool(np.any((_cr_ib_raw < _cr_ib_lo) | (_cr_ib_raw > _cr_ib_hi)))
        and all(bool(np.all((b >= 0.5 * pn - 1e-12) & (b <= 0.8 * pm + 1e-12))) for b, pm, pn, _ in _cr_ib["base"]),
        f"solves {len(_cr_ib['base'])}; band [{_cr_ib_lo:.3f}, {_cr_ib_hi:.3f}]; "
        f"raw [{float(np.min(_cr_ib_raw, initial=np.inf)):.3f}, {float(np.max(_cr_ib_raw, initial=-np.inf)):.3f}]")


# T1 under the hot-water gate: the all-off arm's walk falls more than 0.05 K under its own requirement and the
# descended arm's stays within it, so the gate withdraws the converged all-off arm and the descended arm ships.
def _cr_gate_spy(off, descended):
    out = _cr_real_gate(off, descended)
    _cr_rec["gate"].append((off.dhw_shortfall_k, descended.dhw_shortfall_k, out))
    return out


_cr_real_gate = _wf_mod._off_breaches_hot_water
_cr1g = _cr_solve(extra=[(_wf_mod, "_off_breaches_hot_water", _cr_gate_spy)], gate=[])
R.check("T1 under the hot-water gate: the converged all-off arm, under its own hot-water requirement beside a "
        "descended arm within it, is withdrawn and the descended arm ships",
        [g for *_, g in _cr1g.gate] == [True] and _cr1g.gate[0][1] <= 0.05 < _cr1g.gate[0][0]
        and len(_cr1g.loops) == 1 and _cr1g.loops[0] is not None and _cr_site(_cr1g) != "_published_walk",
        f"gate (off K, descended K, withdrawn) {_cr1g.gate}; site {_cr_site(_cr1g)}")
# T1 on the D12 buffer axis: the same coil house with no buffer volume.
_cr1nb = _cr_solve(config={"buffer_tank_volume": 0.0})
R.check("T1 with no buffer volume: the coil's forced all-off arm ships its self-priced build within both P1 caps",
        _cr1nb.ok[:2] == (True, True) and _cr_site(_cr1nb) == "_published_walk"
        and len(_cr1nb.loops) == 1 and _cr1nb.loops[0] is not None and not _cr1nb.store,
        f"{_cr1nb.ok[2]}; loops {len(_cr1nb.loops)}; buffer a store {_cr1nb.store}")

# T2: priced stops and a start price; the all-off arm makes no priced-switch candidate (no :492 build).
# The hot-water gate is held open as in T1: with the walk's shortfall priced (R11-D0-COMBI-DHW-BREACH-PRICE)
# the descended arm here adopts a plan that holds its requirement, so the gate withdraws the all-off arm.
_cr2 = _cr_solve(opt={"cycling_cost": 0.3, "duty_switch_stop_probability": (1.0, 0.0),
                      "duty_switch_off_seconds": (501.0, 0.0)},
                 extra=[(_wf_mod, "_off_breaches_hot_water", lambda off, descended: False)])
R.check("T2: with priced stops the all-off arm on a coil runs no priced-switch candidate and ships its loop build",
        _cr2.ok[:2] == (True, True) and _cr_site(_cr2) == "_published_walk"
        and "off" not in _cr2.avoid_arms and _cr2.avoid_arms,
        f"{_cr2.ok[2]}; priced-switch arms {_cr2.avoid_arms}")


# T3: the loop's build alternates two schedules, so its walk never repeats: the arm is withdrawn, never
# ranked, and the descended arm ships within P1's caps. The first round's build is the zeroed one. Priced, the
# all-off arm's _co_optimize adopts the plan the loop then builds, which would repeat at round one.
def _cr_flip(planner, h, p_max, **k):
    plan, requirement = _cr_real_build(planner, h, p_max, **k)
    if sys._getframe(1).f_code.co_name == "_published_walk":
        _cr_rec["flips"] = _cr_rec.get("flips", 0) + 1
        plan = dataclasses.replace(plan, schedule=plan.schedule * ((_cr_rec["flips"] + 1) % 2))
    return plan, requirement


_cr_real_build = _wf_mod._dhw_build
_cr3 = _cr_solve(extra=[(_wf_mod, "_dhw_build", _cr_flip)])
R.check("T3: a self-pricing loop that does not converge withdraws the all-off arm; the descended arm ships",
        _cr3.loops == [None] and all(None not in pair for pair in _cr3.ranked)
        and _cr3.ok[:2] == (True, True) and _cr_site(_cr3) != "_published_walk",
        f"{_cr3.ok[2]}; loops {_cr3.loops}; ranked {len(_cr3.ranked)}")

R.summary() if hasattr(R,"summary") else None
print("FIG T3", _cr3.ok[2], "loops", _cr3.loops)
