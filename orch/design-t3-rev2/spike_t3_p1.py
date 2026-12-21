import dataclasses
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

WT = Path("/Users/timmalmstrom/hpo-orch/r10s6/orch-scratch/design-t3-rev2/wt")
for p in (WT / "tests" / "hastub", WT / "tests", WT / "custom_components"):
    sys.path.insert(0, str(p))

from heatpump_optimizer import duty_legs, optimizer as om  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner  # noqa: E402

MODE = os.environ.get("SPIKE_MODE", "ALT1_FP")
log = sys.__stdout__


def _hot_water_pinned(opt, p_max, space, dhw):
    headroom = duty_legs.space_headroom(p_max, dhw, opt._space_avail, om._duty_floor(opt))
    return (dhw > 1e-6) & (space >= headroom - 1e-3)


def _avoid_priced_switches_v2(opt, h, planner, solve_space, objective, p_max, incumbent, wood_temps=None):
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
            planner, h, p_max,
            wood_temps=planner._dhw_coil_wood_forecast(h) if wood_temps is None else wood_temps,
            placement_ban=ban,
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
        if MODE == "ALT1_FP" and np.allclose(built.schedule, dhw, atol=1e-4):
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


def _self_priced_descent(opt, h, planner, space_of, objective, p_max, plan):
    kept = _self_priced_rounds(opt, h, planner, space_of, objective, p_max, plan, None)
    moved = om._avoid_priced_switches(
        opt, h, planner, space_of, objective, p_max, kept.plan,
        wood_temps=planner._dhw_coil_wood_forecast(h, kept.walked[2], kept.walked[1]),
    )
    if moved is not kept.plan:
        ban = duty_legs.switch_ban(kept.walked[0], om._priced_stops(opt), om._duty_floor(opt), om._leg_rule(opt))
        moved = _self_priced_rounds(opt, h, planner, space_of, objective, p_max, moved, ban)
        if om._hot_water_better(opt, h, moved.draws, (kept.score, *kept.plan[:2], kept.requirement),
                                 (moved.score, *moved.plan[:2], moved.requirement)):
            return (*moved.walked, moved.plan[2])
    opt._space_avail, opt._dhw_requirement = kept.avail, kept.requirement
    return (*kept.walked, kept.plan[2])


_orig_pw = om._published_walk
_orig_co = om.HeatPumpOptimizer._co_optimize


def _published_walk_v2(opt, h, planner, space_of, objective, p_max, plan, arm, wood):
    if wood is None:
        space, dhw, status = om._avoid_priced_switches(opt, h, planner, space_of, objective, p_max, plan)
        return (*om._walk_inputs(opt, space, dhw, p_max), status)
    if arm != om._OFF:
        return _self_priced_descent(opt, h, planner, space_of, objective, p_max, plan)
    return _orig_pw(opt, h, planner, space_of, objective, p_max, plan, arm, wood)


def _co_optimize_v2(self, h, *, space_power, dhw_power, status, best_score, solve_space, p_max, planner, draw_rates=None):
    arm = getattr(solve_space, "keywords", {}).get("arm", om._OFF)
    if MODE in ("ALT1_RAW", "ALT1_FP") and arm != om._OFF and planner._dhw_coil_wood_forecast(h) is not None:
        return space_power, dhw_power, status
    return _orig_co(
        self, h, space_power=space_power, dhw_power=dhw_power, status=status, best_score=best_score,
        solve_space=solve_space, p_max=p_max, planner=planner, draw_rates=draw_rates,
    )


if MODE != "BASE":
    om._avoid_priced_switches = _avoid_priced_switches_v2
    om._self_priced_rounds = _self_priced_rounds
    om._self_priced_descent = _self_priced_descent
    om._published_walk = _published_walk_v2
    if MODE in ("ALT1_RAW", "ALT1_FP"):
        om.HeatPumpOptimizer._co_optimize = _co_optimize_v2


# Run features_model.py P1 block and features_plan.py T3 block (lines 6680..end)
from harness import Results  # noqa: E402
from plants import (  # noqa: E402
    _wf_mod, _wf_tm, _wf_mk, _WF_START, _WF_SC, _WfPlanner, _WF_WOOD_CAP_K, _WF_DRAW_CAP_KW,
    _wf_pair, _wf_verdict, _wf_real_sim, _wf_real_red, _wf_real_pd, _wf_real_build,
    _wf_real_joint, _wf_real_lowest, _wf_applied, _wf_pd, _wf_builds, _wf_joints,
    _wf_walks, _wf_shipped, _wf_sim_spy, _wf_red_spy, _wf_pd_spy, _wf_build_spy,
    _wf_joint_spy, _wf_lowest_spy, solve_inputs,
)

# 1. features_model P1 live check
_wf_b = _wf_mk(**_WF_SC["wood_coil"])
_wf_ext = np.zeros(len(_wf_b["prices"]))
_wf_ext[:96] = 8.0 * (1.0 - np.arange(min(96, _wf_ext.size)) / 96.0)
for rows in (_wf_applied, _wf_pd, _wf_builds, _wf_joints, _wf_walks, _wf_shipped):
    rows.clear()
_wf_tm.ThermalModel.simulate_trajectory_with_dhw = _wf_sim_spy
_wf_tm.dhw_coil_draw_reduction = _wf_red_spy
_WfPlanner._dhw_planner_draws = _wf_pd_spy
_WfPlanner._build_dhw_requirements = _wf_build_spy
_wf_mod._realize_joint = _wf_joint_spy
_wf_mod._lowest_arm = _wf_lowest_spy
try:
    _wf_res = _wf_b["optimizer"].optimize(inputs=solve_inputs(
        initial_state=_wf_b["state"], prices=_wf_b["prices"], outdoor_temps=_wf_b["outdoor"],
        wind_speeds=_wf_b["wind"], precipitation=_wf_b["rain"], solar_radiation=_wf_b["solar"],
        start_time=_WF_START, external_heat_kw=_wf_ext,
    ))
finally:
    _wf_tm.ThermalModel.simulate_trajectory_with_dhw = _wf_real_sim
    _wf_tm.dhw_coil_draw_reduction = _wf_real_red
    _WfPlanner._dhw_planner_draws = _wf_real_pd
    _WfPlanner._build_dhw_requirements = _wf_real_build
    _wf_mod._realize_joint = _wf_real_joint
    _wf_mod._lowest_arm = _wf_real_lowest
_wf_ok1, _wf_ok2, _wf_why = _wf_verdict(_wf_builds, _wf_joints, _wf_walks, _wf_shipped[-1], len(np.asarray(_wf_res.dhw_power_schedule)))
print(f"[{MODE}] P1 live: ok=({_wf_ok1}, {_wf_ok2}) { _wf_why }", file=log)

# 2. const-8 natural wood_coil check (from BLOCKED.md / prior_design)
_c8_b = _wf_mk(**_WF_SC["wood_coil"])
_c8_ext = np.full(len(_c8_b["prices"]), 8.0)
for rows in (_wf_applied, _wf_pd, _wf_builds, _wf_joints, _wf_walks, _wf_shipped):
    rows.clear()
_wf_tm.ThermalModel.simulate_trajectory_with_dhw = _wf_sim_spy
_wf_tm.dhw_coil_draw_reduction = _wf_red_spy
_WfPlanner._dhw_planner_draws = _wf_pd_spy
_WfPlanner._build_dhw_requirements = _wf_build_spy
_wf_mod._realize_joint = _wf_joint_spy
_wf_mod._lowest_arm = _wf_lowest_spy
try:
    _c8_res = _c8_b["optimizer"].optimize(inputs=solve_inputs(
        initial_state=_c8_b["state"], prices=_c8_b["prices"], outdoor_temps=_c8_b["outdoor"],
        wind_speeds=_c8_b["wind"], precipitation=_c8_b["rain"], solar_radiation=_c8_b["solar"],
        start_time=_WF_START, external_heat_kw=_c8_ext,
    ))
finally:
    _wf_tm.ThermalModel.simulate_trajectory_with_dhw = _wf_real_sim
    _wf_tm.dhw_coil_draw_reduction = _wf_real_red
    _WfPlanner._dhw_planner_draws = _wf_real_pd
    _WfPlanner._build_dhw_requirements = _wf_real_build
    _wf_mod._realize_joint = _wf_real_joint
    _wf_mod._lowest_arm = _wf_real_lowest
_c8_ok1, _c8_ok2, _c8_why = _wf_verdict(_wf_builds, _wf_joints, _wf_walks, _wf_shipped[-1], len(np.asarray(_c8_res.dhw_power_schedule)))
print(f"[{MODE}] const-8 live: ok=({_c8_ok1}, {_c8_ok2}) { _c8_why }", file=log)

# 3. Run features_plan.py T1-T7 section (and verify all checks)
fp_lines = (WT / "tests" / "features_plan.py").read_text().splitlines()
t1_start = next(i for i, l in enumerate(fp_lines) if "R.section(\"The all-off arm prices its hot water at its own walk" in l)
hdr = "\n".join(fp_lines[:61])
body = "\n".join(fp_lines[t1_start:])
# Prevent sys.exit in exec
body = body.replace("sys.exit(R.close(\"FEATURE CHECKS (PLAN SEAM)\"))", "rc_fp = R.close(\"T1-T7 BLOCK\")")
ns = {"__file__": str(WT / "tests" / "features_plan.py")}
exec(hdr + "\n" + body, ns)
print(f"[{MODE}] T1-T7 block exit code: {ns['rc_fp']}", file=log)
