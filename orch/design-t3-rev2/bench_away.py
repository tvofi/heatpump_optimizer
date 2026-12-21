import copy
import json
import sys
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

WT = Path("/Users/timmalmstrom/hpo-orch/r10s6/orch-scratch/design-t3-rev2/wt")
for p in (WT / "tests" / "hastub", WT / "tests", WT / "custom_components", WT / "tools" / "replay"):
    sys.path.insert(0, str(p))

from stress import reference_solve  # noqa: E402  # pins BLAS single-threaded before numpy loads
import replay  # noqa: E402
import numpy as np  # noqa: E402
from heatpump_optimizer import duty_legs, optimizer as om  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner  # noqa: E402

log = sys.__stdout__

# Capture pre-solve (copy.deepcopy(self), inputs) from first 4 cycles (cycles 0, 1, 2, 3) of owner-2026-10-30-away.json
captured = []
real_opt = om.HeatPumpOptimizer.optimize


def cap_opt(self, *, inputs):
    print(f"cap_opt enter #{len(captured)}", file=log, flush=True)
    before = copy.deepcopy(self)
    t0 = time.process_time()
    res = real_opt(self, inputs=inputs)
    print(f"cap_opt exit #{len(captured)} dt={(time.process_time()-t0)*1000:.1f}ms", file=log, flush=True)
    captured.append((before, inputs))
    return res


om.HeatPumpOptimizer.optimize = cap_opt
src = json.loads((WT / "tests" / "replay" / "owner-2026-10-30-away.json").read_text())
start = datetime.fromisoformat(src["window"]["start"])
src["window"]["end"] = (start + timedelta(minutes=60)).isoformat()
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp) / "away.json"
    p.write_text(json.dumps(src))
    print("calling replay.run_fixture", file=log, flush=True)
    replay.run_fixture(p, None)

om.HeatPumpOptimizer.optimize = real_opt
print(f"Captured {len(captured)} solve(s) from owner-away", file=log, flush=True)


def make_variants():
    orig_pw = om._published_walk
    orig_co = om.HeatPumpOptimizer._co_optimize
    orig_ap = om._avoid_priced_switches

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

    def run_mode(mode):
        stats = {"ss_desc": 0, "builds": 0, "fp_eq": 0, "fp_close": 0, "ms": []}

        def _rounds_tracked(opt, h, planner, space_of, objective, p_max, plan, ban):
            space, dhw, status = plan
            walked, score = om._walk_inputs(opt, space, dhw, p_max), None
            for _ in range(om._SELF_PRICED_ROUNDS):
                built, requirement = om._dhw_build(
                    planner, h, p_max,
                    space_demand=np.where(_hot_water_pinned(opt, p_max, space, dhw), p_max, space),
                    wood_temps=planner._dhw_coil_wood_forecast(h, walked[2], walked[1]),
                    placement_ban=ban,
                )
                if mode == "ALT1_FP" and np.allclose(built.schedule, dhw, atol=1e-4):
                    stats["fp_close"] += 1
                    if np.array_equal(built.schedule, dhw):
                        stats["fp_eq"] += 1
                        dhw = built.schedule
                    break
                space, status, score = space_of(built.schedule, space)
                dhw = built.schedule
                prior, walked = walked, om._walk_inputs(opt, space, dhw, p_max)
                if np.allclose(walked[1], prior[1], atol=1e-4) and np.allclose(walked[2], prior[2], atol=1e-6):
                    break
            opt._dhw_requirement = requirement
            if score is None:
                score = float(objective(space, dhw, None, opt._space_avail))
            return SimpleNamespace(score=score, plan=(space, dhw, status), requirement=requirement,
                                   draws=built.draw_rates, walked=walked, avail=opt._space_avail)

        def _descent(opt, h, planner, space_of, objective, p_max, plan):
            kept = _rounds_tracked(opt, h, planner, space_of, objective, p_max, plan, None)
            moved = om._avoid_priced_switches(
                opt, h, planner, space_of, objective, p_max, kept.plan,
                wood_temps=planner._dhw_coil_wood_forecast(h, kept.walked[2], kept.walked[1]),
            )
            if moved is not kept.plan:
                ban = duty_legs.switch_ban(kept.walked[0], om._priced_stops(opt), om._duty_floor(opt), om._leg_rule(opt))
                moved = _rounds_tracked(opt, h, planner, space_of, objective, p_max, moved, ban)
                if om._hot_water_better(opt, h, moved.draws, (kept.score, *kept.plan[:2], kept.requirement),
                                         (moved.score, *moved.plan[:2], moved.requirement)):
                    return (*moved.walked, moved.plan[2])
            opt._space_avail, opt._dhw_requirement = kept.avail, kept.requirement
            return (*kept.walked, kept.plan[2])

        def pw(opt, h, planner, space_of, objective, p_max, plan, arm, wood):
            if wood is None:
                space, dhw, status = om._avoid_priced_switches(opt, h, planner, space_of, objective, p_max, plan)
                return (*om._walk_inputs(opt, space, dhw, p_max), status)
            if arm != om._OFF and mode != "BASE":
                return _descent(opt, h, planner, space_of, objective, p_max, plan)
            return orig_pw(opt, h, planner, space_of, objective, p_max, plan, arm, wood)

        def co(self, h, *, space_power, dhw_power, status, best_score, solve_space, p_max, planner, draw_rates=None):
            arm = getattr(solve_space, "keywords", {}).get("arm", om._OFF)
            if mode in ("ALT1_RAW", "ALT1_FP") and arm != om._OFF and planner._dhw_coil_wood_forecast(h) is not None:
                return space_power, dhw_power, status
            return orig_co(
                self, h, space_power=space_power, dhw_power=dhw_power, status=status, best_score=best_score,
                solve_space=solve_space, p_max=p_max, planner=planner, draw_rates=draw_rates,
            )

        real_ss = om.HeatPumpOptimizer._solve_space
        real_db = om._dhw_build

        def ss_cnt(self, dhw_plan, warm_start, h, p_max, init_base, obj, objb, arm="_both", first=None):
            if arm != om._OFF:
                stats["ss_desc"] += 1
            return real_ss(self, dhw_plan, warm_start, h, p_max, init_base, obj, objb, arm, first)

        def db_cnt(*a, **k):
            stats["builds"] += 1
            return real_db(*a, **k)

        om._published_walk = pw
        om.HeatPumpOptimizer._co_optimize = co
        om._avoid_priced_switches = _avoid_v2 if mode != "BASE" else orig_ap
        om.HeatPumpOptimizer._solve_space = ss_cnt
        om._dhw_build = db_cnt
        try:
            for idx, (opt, inp) in enumerate(captured):
                o = copy.deepcopy(opt)
                t0 = time.process_time()
                res = o.optimize(inputs=inp)
                dt = (time.process_time() - t0) * 1000.0
                stats["ms"].append(round(dt, 1))
                print(f"  {mode} cycle {idx}: {dt:.1f}ms ss_desc={stats['ss_desc']} builds={stats['builds']}", file=log, flush=True)
        finally:
            om._published_walk = orig_pw
            om.HeatPumpOptimizer._co_optimize = orig_co
            om._avoid_priced_switches = orig_ap
            om.HeatPumpOptimizer._solve_space = real_ss
            om._dhw_build = real_db
        print(f"MODE={mode:8s} total_ms={sum(stats['ms']):7.1f} per_solve={stats['ms']} ss_desc={stats['ss_desc']} builds={stats['builds']} fp_close={stats['fp_close']} fp_eq={stats['fp_eq']}", file=log, flush=True)

    for m in ("BASE", "REV1", "ALT1_RAW", "ALT1_FP"):
        run_mode(m)


make_variants()
