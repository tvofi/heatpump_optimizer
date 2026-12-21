import dataclasses
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

WT = Path("/Users/timmalmstrom/hpo-orch/r10s6/orch-scratch/design-t3-rev2/wt")
for p in (WT / "tests" / "hastub", WT / "tests", WT / "custom_components"):
    sys.path.insert(0, str(p))

from heatpump_optimizer import duty_legs, optimizer as om  # noqa: E402
from plants import (  # noqa: E402
    _wf_mod, _wf_tm, _wf_mk, _WF_START, _WF_SC, _WfPlanner,
    _wf_pair, _wf_verdict, _wf_real_sim, _wf_real_red, _wf_real_pd, _wf_real_build,
    _wf_real_joint, _wf_real_lowest, _wf_applied, _wf_pd, _wf_builds, _wf_joints,
    _wf_walks, _wf_shipped, _wf_sim_spy, _wf_red_spy, _wf_pd_spy, _wf_build_spy,
    _wf_joint_spy, _wf_lowest_spy, solve_inputs,
)

log = sys.__stdout__

# Install ALT1_FP in memory
_orig_pw = om._published_walk
_orig_co = om.HeatPumpOptimizer._co_optimize
_orig_ap = om._avoid_priced_switches


def _hot_water_pinned(opt, p_max, space, dhw):
    headroom = duty_legs.space_headroom(p_max, dhw, opt._space_avail, om._duty_floor(opt))
    return (dhw > 1e-6) & (space >= headroom - 1e-3)


def _avoid_v2(opt, h, planner, solve_space, objective, p_max, incumbent, wood_temps=None):
    space, dhw, _ = incumbent
    stops = om._priced_stops(opt)
    if stops is None or not opt.config.start_price > 0 or opt.model.params.dhw_store.combi:
        return incumbent
    floor = om._duty_floor(opt)
    shipped, tank, _ = om._walk_inputs(opt, space, dhw, p_max)
    kept_avail, kept_requirement = opt._space_avail, opt._dhw_requirement
    if kept_requirement is None or not duty_legs.switch_weight(shipped, tank, stops, p_max, floor, om._leg_rule(opt)) > 0:
        return incumbent
    try:
        ban = duty_legs.switch_ban(shipped, stops, floor, om._leg_rule(opt))
        plan, requirement = om._dhw_build(
            planner, h, p_max, placement_ban=ban,
            wood_temps=planner._dhw_coil_wood_forecast(h) if wood_temps is None else wood_temps,
        )
        forced_on = (
            np.zeros(ban.shape, dtype=bool) if h.dhw_pins is None
            else np.nan_to_num(om._padded(h.dhw_pins, ban.size)) >= 0.5
        )
        temps_of = {}

        def first_short(schedule, floor_temps, excused):
            temps, _, step = planner._dhw_shortfall(
                temps_of.get(id(schedule)), schedule, h.initial_state.dhw_temperature,
                h.outdoor_temps, plan.draw_rates, h.dt, h.humidity, floor_temps, excused,
            )
            temps_of[id(schedule)] = temps
            return temps, step

        unheld = set()
        while (step := first_short(dhw, kept_requirement, unheld)[1]) is not None:
            unheld.add(step)
        if not np.any(plan.schedule[ban & ~forced_on] > 0) and first_short(plan.schedule, requirement, unheld)[1] is None:
            kept = float(objective(space, dhw, None, kept_avail)), space, dhw, kept_requirement
            candidate_space, candidate_status, score = solve_space(plan.schedule, space)
            if om._hot_water_better(opt, h, plan.draw_rates, kept, (score, candidate_space, plan.schedule, requirement)):
                opt._dhw_requirement = requirement
                return candidate_space, plan.schedule, candidate_status
    except Exception as err:
        om._LOGGER.debug("Duty-switch candidate pass skipped: %s", err)
    opt._space_avail = kept_avail
    return incumbent


def _self_priced_rounds(opt, h, planner, space_of, objective, p_max, plan, ban):
    space, dhw, status = plan
    walked, score = om._walk_inputs(opt, space, dhw, p_max), None
    for _ in range(om._SELF_PRICED_ROUNDS):
        built, requirement = om._dhw_build(
            planner, h, p_max,
            space_demand=np.where(_hot_water_pinned(opt, p_max, space, dhw), p_max, space),
            wood_temps=planner._dhw_coil_wood_forecast(h, walked[2], walked[1]),
            placement_ban=ban,
        )
        if np.allclose(built.schedule, dhw, atol=1e-4):
            if np.array_equal(built.schedule, dhw):
                dhw = built.schedule
            break
        space, status, score = space_of(built.schedule, space)
        dhw = built.schedule
        prior, walked = walked, om._walk_inputs(opt, space, dhw, p_max)
        if np.allclose(walked[1], prior[1], atol=1e-4) and np.allclose(walked[2], prior[2], atol=1e-6):
            break
    else:
        om._LOGGER.debug("Descended hot water unconverged: W moved %.6f",
                        np.max(np.abs(np.r_[walked[1:]] - np.r_[prior[1:]])))
    opt._dhw_requirement = requirement
    if score is None:
        score = float(objective(space, dhw, None, opt._space_avail))
    return SimpleNamespace(score=score, plan=(space, dhw, status), requirement=requirement,
                           draws=built.draw_rates, walked=walked, avail=opt._space_avail)


def _pw_v2(opt, h, planner, space_of, objective, p_max, plan, arm, wood):
    if wood is None:
        space, dhw, status = om._avoid_priced_switches(opt, h, planner, space_of, objective, p_max, plan)
        return (*om._walk_inputs(opt, space, dhw, p_max), status)
    if arm != om._OFF:
        kept = om._self_priced_rounds(opt, h, planner, space_of, objective, p_max, plan, None)
        moved = om._avoid_priced_switches(
            opt, h, planner, space_of, objective, p_max, kept.plan,
            wood_temps=planner._dhw_coil_wood_forecast(h, kept.walked[2], kept.walked[1]),
        )
        if moved is not kept.plan:
            ban = duty_legs.switch_ban(kept.walked[0], om._priced_stops(opt), om._duty_floor(opt), om._leg_rule(opt))
            moved = om._self_priced_rounds(opt, h, planner, space_of, objective, p_max, moved, ban)
            if om._hot_water_better(opt, h, moved.draws, (kept.score, *kept.plan[:2], kept.requirement),
                                     (moved.score, *moved.plan[:2], moved.requirement)):
                return (*moved.walked, moved.plan[2])
        opt._space_avail, opt._dhw_requirement = kept.avail, kept.requirement
        return (*kept.walked, kept.plan[2])
    return _orig_pw(opt, h, planner, space_of, objective, p_max, plan, arm, wood)


def _co_v2(self, h, *, space_power, dhw_power, status, best_score, solve_space, p_max, planner, draw_rates=None):
    arm = getattr(solve_space, "keywords", {}).get("arm", om._OFF)
    if arm != om._OFF and planner._dhw_coil_wood_forecast(h) is not None:
        return space_power, dhw_power, status
    return _orig_co(
        self, h, space_power=space_power, dhw_power=dhw_power, status=status, best_score=best_score,
        solve_space=solve_space, p_max=p_max, planner=planner, draw_rates=draw_rates,
    )


def install_v2():
    om._avoid_priced_switches = _avoid_v2
    om._self_priced_rounds = _self_priced_rounds
    om._published_walk = _pw_v2
    om.HeatPumpOptimizer._co_optimize = _co_v2


def install_base():
    om._avoid_priced_switches = _orig_ap
    om._published_walk = _orig_pw
    om.HeatPumpOptimizer._co_optimize = _orig_co


# Helper to run wood_coil solve with fade-8 heat
def run_wc(opt=None, config=None, pins=None, extra=()):
    sc = dict(_WF_SC["wood_coil"])
    sc["config_overrides"] = {**sc["config_overrides"], **(config or {})}
    b = _wf_mk(**sc, opt_overrides=opt)
    ext = np.zeros(len(b["prices"]))
    ext[:96] = 8.0 * (1.0 - np.arange(min(96, ext.size)) / 96.0)
    for rows in (_wf_applied, _wf_pd, _wf_builds, _wf_joints, _wf_walks, _wf_shipped):
        rows.clear()
    rec = {}
    patches = [
        (_wf_tm.ThermalModel, "simulate_trajectory_with_dhw", _wf_sim_spy),
        (_wf_tm, "dhw_coil_draw_reduction", _wf_red_spy),
        (_WfPlanner, "_dhw_planner_draws", _wf_pd_spy),
        (_WfPlanner, "_build_dhw_requirements", _wf_build_spy),
        (_wf_mod, "_realize_joint", _wf_joint_spy),
        (_wf_mod, "_lowest_arm", _wf_lowest_spy),
        *extra,
    ]
    saved = [(o, n, getattr(o, n)) for o, n, _ in patches]
    try:
        for o, n, v in patches:
            setattr(o, n, v)
        res = b["optimizer"].optimize(inputs=solve_inputs(
            initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"],
            wind_speeds=b["wind"], precipitation=b["rain"], solar_radiation=b["solar"],
            start_time=_WF_START, external_heat_kw=ext, space_pins=pins,
        ))
    finally:
        for o, n, v in saved:
            setattr(o, n, v)
    shipped = _wf_shipped[-1]
    p, walk, _, _, _ = _wf_pair(_wf_builds, _wf_joints, _wf_walks, shipped)
    ok = _wf_verdict(_wf_builds, _wf_joints, _wf_walks, shipped, len(np.asarray(res.dhw_power_schedule)))
    return SimpleNamespace(res=res, shipped=shipped, p=p, walk=walk, ok=ok, builds=list(_wf_builds), rec=rec)


_RUN_ALL = "--tail" not in sys.argv
if _RUN_ALL:
    # Check 1: off-arm byte identity (BASE vs ALT1_FP)
    off_base, off_v2 = [], []
    install_base()
    run_wc(extra=[(_wf_mod, "_published_walk", lambda *a: off_base.append(_orig_pw(*a)) or off_base[-1])])
    install_v2()
    run_wc(extra=[(_wf_mod, "_published_walk", lambda *a: off_v2.append(_pw_v2(*a)) or off_v2[-1])])
    ob, ov = [x for x in off_base if x is None or len(x) == 4][0], [x for x in off_v2 if x is None or len(x) == 4][0]
    assert (ob is None and ov is None) or (np.array_equal(ob[0], ov[0]) and np.array_equal(ob[1], ov[1]) and np.array_equal(ob[2], ov[2])), (ob, ov)
    print("PASS: off-arm byte-identity on wood_coil:", ob is None, ov is None, file=log, flush=True)

    # Check 2: descended rows (natural, no buffer, forced-on pins, clamped+priced stops)
    pins_5 = np.full(96, np.nan)
    pins_5[8:40] = 0.5
    stops = {"cycling_cost": 0.3, "duty_switch_stop_probability": (1.0, 0.0), "duty_switch_off_seconds": (501.0, 0.0)}
    for name, kw in (
        ("natural", {}),
        ("no_buffer", {"config": {"buffer_tank_volume": 0.0}}),
        ("forced_pins", {"pins": pins_5}),
        ("clamped_stops", {"opt": {"clamp_planned_levels": True, **stops}}),
    ):
        rounds = []
        real_r = om._self_priced_rounds

        def r_spy(*a, **k):
            out = real_r(*a, **k)
            rounds.append(out)
            return out

        row = run_wc(**kw, extra=[(om, "_self_priced_rounds", r_spy), (om, "_off_breaches_hot_water", lambda o, d: True)])
        assert row.ok[:2] == (True, True), (name, row.ok)
        assert row.p is not None and row.p.site == "_self_priced_rounds", (name, row.p)
        assert row.shipped.kept[1] is rounds[-1].requirement, (name,)
        print(f"PASS descended row ({name}): {row.ok[2]}", file=log, flush=True)
else:
    install_v2()

# Check 3: _BOTH unconverged (_cr_dflip)
flips, dlast = [0], [None]
_real_om_db = om._dhw_build


def dflip(planner, h, p_max, **k):
    plan, req = _real_om_db(planner, h, p_max, **k)
    if sys._getframe(1).f_code.co_name == "_self_priced_rounds":
        flips[0] += 1
        plan = dataclasses.replace(plan, schedule=plan.schedule * ((flips[0] + 1) % 2))
        dlast[0] = plan.schedule
    return plan, req


row_nc = run_wc(extra=[(om, "_dhw_build", dflip), (om, "_off_breaches_hot_water", lambda o, d: True)])
assert flips[0] == 3 and row_nc.shipped.dhw is dlast[0], (flips[0],)
print(f"PASS non-convergence row: flips={flips[0]} {row_nc.ok[2]}", file=log, flush=True)

# Check 3b: adopted priced-switch candidate -> loop B with ban carried, won=True and won=False
_real_hwb = om._hot_water_better
_stops = {"cycling_cost": 0.3, "duty_switch_stop_probability": (1.0, 0.0), "duty_switch_off_seconds": (501.0, 0.0)}


def _adopt_spy(opt, h, planner, solve_space, objective, p_max, incumbent, wood_temps=None):
    moved = np.roll(incumbent[1], 4)
    space, status, _ = solve_space(moved, incumbent[0])
    return space, moved, status


for won in (True, False):
    rounds_c, real_rc = [], om._self_priced_rounds

    def rc_spy(*a, **k):
        out = real_rc(*a, **k)
        rounds_c.append((a[7], out))
        return out

    def hwb_spy(*a, **k):
        if sys._getframe(1).f_code.co_name == "_pw_v2":
            return won
        return _real_hwb(*a, **k)

    r_ad = run_wc(
        opt=_stops,
        extra=[
            (om, "_self_priced_rounds", rc_spy),
            (om, "_avoid_priced_switches", _adopt_spy),
            (om, "_hot_water_better", hwb_spy),
            (om, "_off_breaches_hot_water", lambda o, d: True),
        ],
    )
    assert len(rounds_c) == 2 and rounds_c[0][0] is None and rounds_c[1][0] is not None and np.any(rounds_c[1][0]), len(rounds_c)
    if won:
        assert r_ad.ok[:2] == (True, True) and r_ad.shipped.kept[1] is rounds_c[1][1].requirement
        assert not np.any(np.asarray(r_ad.p.schedule)[np.asarray(rounds_c[1][0], dtype=bool)] > 0)
    else:
        assert r_ad.ok[:2] == (True, True) and r_ad.shipped.kept[1] is rounds_c[0][1].requirement
    print(f"PASS adopted switch row (won={won}): {r_ad.ok[2]}", file=log, flush=True)

# Check 4: synthetic post-entry space drift (simulates AVX512-off re-descent shift): BASE fails P1, ALT1_FP passes
real_ss = om.HeatPumpOptimizer._solve_space


def drift_ss(self, dhw_plan, warm_start, h, p_max, init_base, obj, objb, arm="_both", first=None):
    power, st, sc = real_ss(self, dhw_plan, warm_start, h, p_max, init_base, obj, objb, arm, first)
    if arm != om._OFF and warm_start is not None:
        power = power * 0.25  # simulated SIMD-axis re-descent shift
        sc = float(obj(power, dhw_plan))
    return power, st, sc


install_base()
row_drift_base = run_wc(extra=[(om.HeatPumpOptimizer, "_solve_space", drift_ss)])
install_v2()
row_drift_v2 = run_wc(extra=[(om.HeatPumpOptimizer, "_solve_space", drift_ss)])
print(f"Synthetic drift check BASE: ok={row_drift_base.ok[:2]} {row_drift_base.ok[2]}", file=log, flush=True)
print(f"Synthetic drift check ALT1_FP: ok={row_drift_v2.ok[:2]} {row_drift_v2.ok[2]}", file=log, flush=True)
assert row_drift_v2.ok[:2] == (True, True)
print("ALL NEW ROWS PASSED", file=log, flush=True)
