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
R.section("The DHW planner prices the coil at the published plan's wood (R11-NIGHTLY-COLD-RANK P1)")
# The wood temperatures the DHW planner prices the coil at must be the ones the
# published plan's coil reads, and the draws it credits the ones that coil
# applies. The planner once re-derived the coil's drain beside the physics
# (RCA coil-drain: +2.1 K, then -3.5 K on this fixture), and a check reading the
# step-start wood passed a 0.67 K over-credit that breached the DHW floor at a
# low cop_scale; the read compared is the physics' own mid-step one.
#
# Which build priced the published schedule is decided by object identity,
# never by value or by recording order: equal schedules from two arms, or from
# an entry and a replan in one arm, are distinct objects. _wf_pair takes the
# published walk (the walk whose output `is shipped.walk`), the published build
# B (the build whose schedule `is` the dhw input of the _realize_joint call
# whose output `is shipped.dhw`), and the requirement build Q (the build whose
# requirement `is shipped.kept[1]`, the one _lowest_arm restores). The pricing
# build P is Q when Q's schedule is within production's own adoption tolerance
# (_co_optimize's `np.allclose(replanned, dhw_power, atol=1e-4)`) of B's, else
# B. A published schedule priced at zero space power is not filtered out:
# that is the case these checks exist to catch.
import heatpump_optimizer.optimizer as _wf_mod  # noqa: E402
import heatpump_optimizer.thermal_model as _wf_tm  # noqa: E402
from golden import make as _wf_mk, START as _WF_START, SCENARIOS as _WF_SC  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner as _WfPlanner  # noqa: E402

_WF_ADOPT_ATOL = 1e-4  # _co_optimize's adoption tolerance, the replan vs the entry schedule
_WF_WOOD_CAP_K = 0.05
_WF_DRAW_CAP_KW = 2e-4


def _wf_window(calls, start, end):
    """The credited draws of one build: the one _dhw_planner_draws call made
    between its start and end, else None (no call, or several)."""
    inside = calls[start:end]
    return inside[0] if len(inside) == 1 else None


def _wf_one(found, what):
    """The single member of ``found`` (by identity), or the refusal naming it."""
    uniq = list({id(x): x for x in found}.values())
    if len(uniq) != 1:
        return None, f"{len(uniq)} {what} (ran on nothing / ambiguous)"
    return uniq[0], None


def _wf_pair(builds, joints, walks, shipped):
    """(P, walk, B, Q, refusal): the build that priced the published plan."""
    walk, why = _wf_one([w for w in walks if w.out is shipped.walk], "published walks")
    if why:
        return None, None, None, None, why
    dhw_in, why = _wf_one([d for d, out in joints if out[1] is shipped.dhw], "published joint inputs")
    if why:
        return None, walk, None, None, why
    b, why = _wf_one([x for x in builds if x.schedule is dhw_in], "published builds")
    if why:
        return None, walk, None, None, why
    q = [x for x in builds if x.requirement is shipped.kept[1]]
    q = q[0] if len(q) == 1 else None
    p = b
    if (q is not None and np.shape(q.schedule) == np.shape(b.schedule)
            and np.allclose(q.schedule, b.schedule, atol=_WF_ADOPT_ATOL)):
        p = q
    return p, walk, b, q, None


def _wf_verdict(builds, joints, walks, shipped, n):
    """(wood ok, draws ok, detail) of the two checks over one solve's records."""
    p, walk, b, q, why = _wf_pair(builds, joints, walks, shipped)
    if why:
        return False, False, why
    wood = None if p.wood is None else np.asarray(p.wood, dtype=float)
    read = np.asarray(walk.read, dtype=float)
    m = min(wood.size, read.size) if wood is not None else 0
    gap = float(np.max(np.abs(wood[:m] - read[:m]))) if m else float("nan")
    applied = np.asarray(walk.applied, dtype=float)
    cred = None if p.credited is None else np.asarray(p.credited, dtype=float)
    dm = min(cred.size, applied.size) if cred is not None else 0
    dgap = float(np.max(np.abs(cred[:dm] - applied[:dm]))) if dm else float("nan")
    site = f"P={p.site} B={b.site} Q={q.site if q is not None else None}"
    return (
        m > 1 and gap <= _WF_WOOD_CAP_K,
        dm > 1 and applied.size == n and dgap <= _WF_DRAW_CAP_KW,
        f"max |priced - published coil read| {gap:.4f} K over {m} steps; "
        f"max |credited - applied| {dgap:.6f} kW over {dm} steps ({applied.size} coil calls); {site}",
    )


# The live solve: the tests/golden.py wood_coil scenario with a fading external
# heat, every record spied where production makes it.
_wf_real_sim = _wf_tm.ThermalModel.simulate_trajectory_with_dhw
_wf_real_red = _wf_tm.dhw_coil_draw_reduction
_wf_real_pd = _WfPlanner._dhw_planner_draws
_wf_real_build = _WfPlanner._build_dhw_requirements
_wf_real_joint = _wf_mod._realize_joint
_wf_real_lowest = _wf_mod._lowest_arm
_wf_applied: list = []
_wf_pd: list = []
_wf_builds: list = []
_wf_joints: list = []
_wf_walks: list = []
_wf_shipped: list = []


def _wf_sim_spy(self, *a, **k):
    if k.get("coil_wood_read") is None:
        n = len(k["space_power_schedule"] if "space_power_schedule" in k else a[1])
        k["coil_wood_read"] = np.full(n, np.nan)
    _wf_applied.clear()
    out = _wf_real_sim(self, *a, **k)
    _wf_walks.append(SimpleNamespace(out=out, read=k["coil_wood_read"], applied=list(_wf_applied)))
    return out


def _wf_red_spy(*a, **k):
    out = _wf_real_red(*a, **k)
    _wf_applied.append(out[0])
    return out


def _wf_pd_spy(self, raw, wood):
    out = _wf_real_pd(self, raw, wood)
    _wf_pd.append(np.array(out, dtype=float, copy=True))
    return out


def _wf_build_spy(self, *a, **k):
    start = len(_wf_pd)
    out = _wf_real_build(self, *a, **k)
    caller = sys._getframe(2).f_code.co_name  # _dhw_build's caller: the build site
    _wf_builds.append(SimpleNamespace(
        schedule=out[0].schedule, requirement=out[1], wood=k.get("wood_temps"),
        credited=_wf_window(_wf_pd, start, len(_wf_pd)), site=caller))
    return out


def _wf_joint_spy(*a, **k):
    out = _wf_real_joint(*a, **k)
    _wf_joints.append((k["dhw"] if "dhw" in k else a[2], out))
    return out


def _wf_lowest_spy(*a, **k):
    out = _wf_real_lowest(*a, **k)
    _wf_shipped.append(out)
    return out


_wf_b = _wf_mk(**_WF_SC["wood_coil"])
_wf_ext = np.zeros(len(_wf_b["prices"]))
_wf_ext[:96] = 8.0 * (1.0 - np.arange(min(96, _wf_ext.size)) / 96.0)
_wf_tm.ThermalModel.simulate_trajectory_with_dhw = _wf_sim_spy
_wf_tm.dhw_coil_draw_reduction = _wf_red_spy
_WfPlanner._dhw_planner_draws = _wf_pd_spy
_WfPlanner._build_dhw_requirements = _wf_build_spy
_wf_mod._realize_joint = _wf_joint_spy
_wf_mod._lowest_arm = _wf_lowest_spy
try:
    _wf_res = _wf_b["optimizer"].optimize(inputs=solve_inputs(
        initial_state=_wf_b["state"],
        prices=_wf_b["prices"],
        outdoor_temps=_wf_b["outdoor"],
        wind_speeds=_wf_b["wind"],
        precipitation=_wf_b["rain"],
        solar_radiation=_wf_b["solar"],
        start_time=_WF_START,
        external_heat_kw=_wf_ext,
    ))
finally:
    _wf_tm.ThermalModel.simulate_trajectory_with_dhw = _wf_real_sim
    _wf_tm.dhw_coil_draw_reduction = _wf_real_red
    _WfPlanner._dhw_planner_draws = _wf_real_pd
    _WfPlanner._build_dhw_requirements = _wf_real_build
    _wf_mod._realize_joint = _wf_real_joint
    _wf_mod._lowest_arm = _wf_real_lowest
_wf_ok1, _wf_ok2, _wf_why = (
    _wf_verdict(_wf_builds, _wf_joints, _wf_walks, _wf_shipped[-1],
                len(np.asarray(_wf_res.dhw_power_schedule)))
    if len(_wf_shipped) == 1 else (False, False, f"{len(_wf_shipped)} shipped arms")
)
R.check(
    "the wood temps the DHW planner prices the coil at are the published plan's",
    _wf_ok1,
    f"{_wf_why} ({len(_wf_builds)} builds, {len(_wf_walks)} walks)",
)
R.check(
    "and the draws it credits are the draws the published plan's coil applies, step by step",
    _wf_ok2,
    _wf_why,
)


# The pairing over hand-built records, each isolating one way a pairing by
# value or by order takes the wrong build. Every record keeps its own arrays,
# so equal values are distinct objects, as production's builds are.
def _wf_rec(read, applied, sched, wood, credited, site, req=None):
    walk = SimpleNamespace(out=object(), read=np.asarray(read, float), applied=list(applied))
    build = SimpleNamespace(schedule=np.array(sched, float), requirement=np.zeros(4) if req is None else req,
                            wood=np.asarray(wood, float), credited=credited, site=site)
    return walk, build


def _wf_ship(walk, dhw, requirement):
    out = (np.zeros(4), dhw)
    return out, SimpleNamespace(walk=walk.out, dhw=dhw, kept=(None, requirement, None))


_wf_r = np.array([60.0, 59.0, 58.0, 57.0])
_wf_ap = np.array([0.10, 0.20, 0.30, 0.40])
_wf_s = np.array([0.0, 2.0, 2.0, 0.0])

# R1: two arms, equal schedules, woods 1 K and draws 1e-3 kW apart; the first
# arm ships, the second runs last.
_r1_w1, _r1_b1 = _wf_rec(_wf_r, _wf_ap, _wf_s, _wf_r, _wf_ap.copy(), "arm1")
_r1_w2, _r1_b2 = _wf_rec(_wf_r + 1.0, _wf_ap + 1e-3, _wf_s, _wf_r + 1.0, _wf_ap + 1e-3, "arm2")
_r1_j1, _r1_ship = _wf_ship(_r1_w1, _r1_b1.schedule, _r1_b1.requirement)
_r1_j2, _ = _wf_ship(_r1_w2, _r1_b2.schedule, _r1_b2.requirement)
_r1 = _wf_verdict([_r1_b1, _r1_b2], [(_r1_b1.schedule, _r1_j1), (_r1_b2.schedule, _r1_j2)],
                  [_r1_w1, _r1_w2], _r1_ship, 4)

# R2: one arm; the entry is published, the replan within the adoption
# tolerance is the requirement kept, its wood the walk's; the entry's is 3.5 K off.
_r2_w, _r2_e = _wf_rec(_wf_r, _wf_ap, _wf_s, _wf_r + 3.5, _wf_ap + 0.05, "entry")
_, _r2_q = _wf_rec(_wf_r, _wf_ap, _wf_s + 5e-5, _wf_r, _wf_ap.copy(), "replan", req=np.ones(4))
_r2_j, _r2_ship = _wf_ship(_r2_w, _r2_e.schedule, _r2_q.requirement)
_r2 = _wf_verdict([_r2_e, _r2_q], [(_r2_e.schedule, _r2_j)], [_r2_w], _r2_ship, 4)

# R2b: R2 with the credited draws taken through the build window, the replan
# making no _dhw_planner_draws call of its own: it has no credited draws.
_r2b_calls = [_wf_ap.copy()]
_r2b_e = SimpleNamespace(**{**vars(_r2_e), "credited": _wf_window(_r2b_calls, 0, 1)})
_r2b_q = SimpleNamespace(**{**vars(_r2_q), "credited": _wf_window(_r2b_calls, 1, 1)})
_r2b = _wf_verdict([_r2b_e, _r2b_q], [(_r2b_e.schedule, _r2_j)], [_r2_w], _r2_ship, 4)

# R3: the entry is published and the replan's schedule lies outside the
# tolerance (the replan lost on score; its requirement stays assigned).
_r3_w, _r3_e = _wf_rec(_wf_r, _wf_ap, _wf_s, _wf_r + 3.5, _wf_ap.copy(), "entry")
_, _r3_q = _wf_rec(_wf_r, _wf_ap, _wf_s + 1e-2, _wf_r, _wf_ap.copy(), "replan", req=np.ones(4))
_r3_j, _r3_ship = _wf_ship(_r3_w, _r3_e.schedule, _r3_q.requirement)
_r3 = _wf_verdict([_r3_e, _r3_q], [(_r3_e.schedule, _r3_j)], [_r3_w], _r3_ship, 4)

# R4: a priced-switch build is published, priced at a wood 2 K off the walk's.
_r4_w, _r4_s = _wf_rec(_wf_r, _wf_ap, _wf_s, _wf_r + 2.0, _wf_ap.copy(), "_avoid_priced_switches")
_r4_j, _r4_ship = _wf_ship(_r4_w, _r4_s.schedule, _r4_s.requirement)
_r4 = _wf_verdict([_r4_s], [(_r4_s.schedule, _r4_j)], [_r4_w], _r4_ship, 4)

R.check(
    "the pairing takes the shipped arm's build among equal schedules (R1), the kept "
    "replan within the adoption tolerance (R2), and refuses a replan with no credited "
    "draws (R2b), a published entry priced off the walk (R3) and a published switch build (R4)",
    _r1[:2] == (True, True) and _r2[:2] == (True, True) and _r2b[:2] == (True, False)
    and _r3[0] is False and _r4[0] is False,
    f"R1 {_r1} | R2 {_r2} | R2b {_r2b} | R3 {_r3} | R4 {_r4}",
)
print("LIVE", _wf_why, len(_wf_builds), [b.site for b in _wf_builds]); sys.exit(R.close("WF"))
