import json
import shutil
import sys
from pathlib import Path

WT = Path("/Users/timmalmstrom/hpo-orch/r10s6/orch-scratch/design-t3-rev2/wt")
CC_TEST = Path("/Users/timmalmstrom/hpo-orch/r10s6/orch-scratch/design-t3-rev2/cc_test")
if CC_TEST.exists():
    shutil.rmtree(CC_TEST)
shutil.copytree(WT / "custom_components", CC_TEST / "custom_components")

opt_p = CC_TEST / "custom_components" / "heatpump_optimizer" / "optimizer.py"
src = opt_p.read_text()

# 1. _avoid_priced_switches: add wood_temps keyword (preserve 3-tuple return & positional callers)
old_avoid = """    p_max: float,
    incumbent: tuple[np.ndarray, np.ndarray, str],
) -> tuple[np.ndarray, np.ndarray, str]:"""
new_avoid = """    p_max: float,
    incumbent: tuple[np.ndarray, np.ndarray, str],
    wood_temps: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray, str]:"""
assert src.count(old_avoid) == 1
src = src.replace(old_avoid, new_avoid, 1)

old_avoid_build = """        plan, requirement = _dhw_build(
            planner, h, p_max,
            wood_temps=planner._dhw_coil_wood_forecast(h), placement_ban=ban,
        )"""
new_avoid_build = """        plan, requirement = _dhw_build(
            planner, h, p_max, placement_ban=ban,
            wood_temps=planner._dhw_coil_wood_forecast(h) if wood_temps is None else wood_temps,
        )"""
assert src.count(old_avoid_build) == 1
src = src.replace(old_avoid_build, new_avoid_build, 1)

# 2. Payment 1 (-21 lines): inline single-use _space_breach_due
old_sbd = """
def _space_breach_due(
    power_caps_extra: np.ndarray | None,
    space_blocked: bool,
    off_steps: np.ndarray | None,
    n_steps: int,
) -> bool:
    \"\"\"Whether the plan must publish the space floor-breach figure (#1910).

    True for an external cap, a blocked mode channel, or a quiet Off
    window: all three are the same question — how far below its floor did
    a bound the plan accepted push the house.
    \"\"\"
    return (
        power_caps_extra is not None
        or space_blocked
        or _padded_mask(off_steps, n_steps) is not None
    )


"""
assert src.count(old_sbd) == 1
src = src.replace(old_sbd, "\n", 1)

old_sbd_call = """        if _space_breach_due(
            power_caps_extra, space_blocked, off_steps, n_steps
        ):"""
new_sbd_call = """        if power_caps_extra is not None or space_blocked or _padded_mask(off_steps, n_steps) is not None:"""
assert src.count(old_sbd_call) == 1
src = src.replace(old_sbd_call, new_sbd_call, 1)

# 3. Payment 2 (-11 lines): orphaned _MULTI_START_SOLVES comment
old_ms = """# Every candidate the seam is handed is refined; the refined count is derived
# from the candidate list itself, not from a separate constant. A fixed cut
# used to sit here (_MULTI_START_SOLVES = 4) and, per the comment R1-D0-02
# then carried, "every candidate is now refined" -- an invariant a later fix
# in the same class silently broke: #1295's warm start hands a FIFTH candidate
# on every production cycle, and the cut discarded the worst-scoring
# structural seed (R6 D0-02, #1378, measured at 80/80 cells). The extra
# refinement is one short L-BFGS-B run of a lead that converges almost
# immediately, and the stress gate's per-scenario budgets police the runtime,
# exactly as they did for the 2->4 raise.

"""
assert src.count(old_ms) == 1
src = src.replace(old_ms, "", 1)

# 4. Payment 3 (-2 lines): dead locals in _optimize_space_only
old_dead = """        outdoor_temps, wind_speeds = h.outdoor_temps, h.wind_speeds
        precipitation, solar_radiation = h.precipitation, h.solar_radiation
"""
assert src.count(old_dead) == 1
src = src.replace(old_dead, "", 1)

# 5. Payment 4 (-8 lines): compact _optimize_space_only trajectory unpack to match _optimize_with_dhw
old_unpack = """        (
            room_temps,
            slab_temps,
            upper_temps,
            lower_temps,
            buffer_temps,
            _,
            wood_temps,
            source_kw,
        ) = _space_traj(_shipped_and_received(self, optimal_power, None, None)[2])"""
new_unpack = """        room_temps, slab_temps, upper_temps, lower_temps, buffer_temps, _, wood_temps, source_kw = _space_traj(
            _shipped_and_received(self, optimal_power, None, None)[2])"""
assert src.count(old_unpack) == 1
src = src.replace(old_unpack, new_unpack, 1)

# 5b. Additional exact-zero-headroom cleanups (-5 lines: -3 + -2):
#   - _publish_breach_reports single-line np.asarray (-3)
#   - _optimize_space_only single-line bounds list (-2)
old_traj = """            trajectory = np.asarray(
                result.sensor_trajectory(self.model.params.two_zone_enabled),
                dtype=float,
            )"""
new_traj = """            trajectory = np.asarray(result.sensor_trajectory(self.model.params.two_zone_enabled), dtype=float)"""
assert src.count(old_traj) == 1
src = src.replace(old_traj, new_traj, 1)

old_bounds = """        if h.power_caps is not None:
            bounds = [
                (0.0, float(min(p_max, h.power_caps[i]))) for i in range(n_steps)
            ]"""
new_bounds = """        if h.power_caps is not None:
            bounds = [(0.0, float(min(p_max, h.power_caps[i]))) for i in range(n_steps)]"""
assert src.count(old_bounds) == 1
src = src.replace(old_bounds, new_bounds, 1)

# 6. _published_walk + _hot_water_pinned + _self_priced_rounds
old_pw = """def _published_walk(
    opt: HeatPumpOptimizer, h: _Horizon, planner: DhwPlanner, space_of: Callable[..., Any], objective: Callable[..., float],
    p_max: float, plan: tuple[np.ndarray, np.ndarray, str], arm: str, wood: np.ndarray | None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, str] | None:
    \"\"\"An arm's published (space, dhw, heat, status): past the priced-switch candidate, at W. The all-off arm on
    a coil (an entry ``wood`` forecast) builds at the coil read of its last walk inputs and re-scopes until W
    repeats, so the build it ships, its own last, is priced at the pair it publishes. If W does not repeat within
    the rounds it returns ``None``: the arm is withdrawn, never ranked (D0-s3-02).\"\"\"
    space, dhw, status = plan
    if arm != _OFF or wood is None:
        space, dhw, status = _avoid_priced_switches(opt, h, planner, space_of, objective, p_max, plan)
        return (*_walk_inputs(opt, space, dhw, p_max), status)
    walked = _walk_inputs(opt, space, dhw, p_max)
    for _ in range(_SELF_PRICED_ROUNDS):
        built, requirement = _dhw_build(
            planner, h, p_max, space_demand=space, wood_temps=planner._dhw_coil_wood_forecast(h, walked[2], walked[1]))
        space, status, _ = space_of(built.schedule, None)
        prior, walked = walked, _walk_inputs(opt, space, built.schedule, p_max)
        if np.allclose(walked[1], prior[1], atol=1e-4) and np.allclose(walked[2], prior[2], atol=1e-6):
            opt._dhw_requirement = requirement
            return (*walked, status)
    return None"""

new_pw = """def _hot_water_pinned(opt: HeatPumpOptimizer, p_max: float, space: np.ndarray, dhw: np.ndarray) -> np.ndarray:
    \"\"\"Where space heating sits hard against the ceiling hot water left it.\"\"\"
    headroom = duty_legs.space_headroom(p_max, dhw, opt._space_avail, _duty_floor(opt))
    return (dhw > 1e-6) & (space >= headroom - 1e-3)


def _self_priced_rounds(
    opt: HeatPumpOptimizer, h: _Horizon, planner: DhwPlanner, space_of: Callable[..., Any],
    objective: Callable[..., float], p_max: float, plan: tuple[np.ndarray, np.ndarray, str], ban: Any,
) -> SimpleNamespace:
    \"\"\"Descended-arm self-pricing rounds on a coil; ships last round (or unchanged schedule) with requirement set.\"\"\"
    space, dhw, status = plan
    walked, score = _walk_inputs(opt, space, dhw, p_max), None
    for _ in range(_SELF_PRICED_ROUNDS):
        built, requirement = _dhw_build(
            planner, h, p_max, space_demand=np.where(_hot_water_pinned(opt, p_max, space, dhw), p_max, space),
            wood_temps=planner._dhw_coil_wood_forecast(h, walked[2], walked[1]), placement_ban=ban)
        if np.allclose(built.schedule, dhw, atol=1e-4):
            if np.array_equal(built.schedule, dhw):
                dhw = built.schedule
            break
        space, status, score = space_of(built.schedule, space)
        dhw = built.schedule
        prior, walked = walked, _walk_inputs(opt, space, dhw, p_max)
        if np.allclose(walked[1], prior[1], atol=1e-4) and np.allclose(walked[2], prior[2], atol=1e-6):
            break
    else:
        _LOGGER.debug("Descended hot water unconverged: W moved %.6f", np.max(np.abs(np.r_[walked[1:]] - np.r_[prior[1:]])))
    opt._dhw_requirement = requirement
    if score is None:
        score = float(objective(space, dhw, None, opt._space_avail))
    return SimpleNamespace(score=score, plan=(space, dhw, status), requirement=requirement,
                           draws=built.draw_rates, walked=walked, avail=opt._space_avail)


def _published_walk(
    opt: HeatPumpOptimizer, h: _Horizon, planner: DhwPlanner, space_of: Callable[..., Any], objective: Callable[..., float],
    p_max: float, plan: tuple[np.ndarray, np.ndarray, str], arm: str, wood: np.ndarray | None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, str] | None:
    \"\"\"An arm's published (space, dhw, heat, status): past the priced-switch candidate, at W. The all-off arm on
    a coil (an entry ``wood`` forecast) builds at the coil read of its last walk inputs and re-scopes until W
    repeats, so the build it ships, its own last, is priced at the pair it publishes. If W does not repeat within
    the rounds it returns ``None``: the arm is withdrawn, never ranked (D0-s3-02). A descended arm on a coil
    prices itself through :func:`_self_priced_rounds` and is never withdrawn.\"\"\"
    space, dhw, status = plan
    if wood is None:
        space, dhw, status = _avoid_priced_switches(opt, h, planner, space_of, objective, p_max, plan)
        return (*_walk_inputs(opt, space, dhw, p_max), status)
    if arm != _OFF:
        kept = _self_priced_rounds(opt, h, planner, space_of, objective, p_max, plan, None)
        moved = _avoid_priced_switches(opt, h, planner, space_of, objective, p_max, kept.plan,
                                       wood_temps=planner._dhw_coil_wood_forecast(h, kept.walked[2], kept.walked[1]))
        if moved is not kept.plan:
            ban = duty_legs.switch_ban(kept.walked[0], _priced_stops(opt), _duty_floor(opt), _leg_rule(opt))
            moved = _self_priced_rounds(opt, h, planner, space_of, objective, p_max, moved, ban)
            if _hot_water_better(opt, h, moved.draws, (kept.score, *kept.plan[:2], kept.requirement),
                                 (moved.score, *moved.plan[:2], moved.requirement)):
                return (*moved.walked, moved.plan[2])
        opt._space_avail, opt._dhw_requirement = kept.avail, kept.requirement
        return (*kept.walked, kept.plan[2])
    walked = _walk_inputs(opt, space, dhw, p_max)
    for _ in range(_SELF_PRICED_ROUNDS):
        built, requirement = _dhw_build(
            planner, h, p_max, space_demand=space, wood_temps=planner._dhw_coil_wood_forecast(h, walked[2], walked[1]))
        space, status, _ = space_of(built.schedule, None)
        prior, walked = walked, _walk_inputs(opt, space, built.schedule, p_max)
        if np.allclose(walked[1], prior[1], atol=1e-4) and np.allclose(walked[2], prior[2], atol=1e-6):
            opt._dhw_requirement = requirement
            return (*walked, status)
    return None"""
assert src.count(old_pw) == 1
src = src.replace(old_pw, new_pw, 1)

# 7. _co_optimize uses _hot_water_pinned and skips descended coil arms via arm: str = _OFF
old_co_sig = """        planner: DhwPlanner,
        draw_rates: np.ndarray | None = None,
    ) -> tuple[np.ndarray, np.ndarray, str]:"""
new_co_sig = """        planner: DhwPlanner,
        draw_rates: np.ndarray | None = None,
        arm: str = _OFF,
    ) -> tuple[np.ndarray, np.ndarray, str]:"""
assert src.count(old_co_sig) == 1
src = src.replace(old_co_sig, new_co_sig, 1)

old_pinned = """            headroom = duty_legs.space_headroom(
                p_max, dhw_power, self._space_avail, _duty_floor(self))
            # Where space heating sits hard against the ceiling hot water left
            # it, it wanted more power than it could have; its unconstrained
            # demand there is at least the full compressor.
            pinned = (dhw_power > 1e-6) & (space_power >= headroom - 1e-3)"""
new_pinned = """            pinned = _hot_water_pinned(self, p_max, space_power, dhw_power)"""
assert src.count(old_pinned) == 1
src = src.replace(old_pinned, new_pinned, 1)

old_co_combi = """            if draw_rates is not None and self.model.params.dhw_store.combi:
                # A feasibility repair, not a scored candidate (its docstring).
                return space_power, _combi_flux_exchange(
                    self, h, planner, space_power, dhw_power, draw_rates, p_max), status"""
new_co_combi = """            if draw_rates is not None and self.model.params.dhw_store.combi:
                # A feasibility repair, not a scored candidate (its docstring).
                return space_power, _combi_flux_exchange(
                    self, h, planner, space_power, dhw_power, draw_rates, p_max), status
            if arm != _OFF and wood_temps is not None:
                return space_power, dhw_power, status"""
assert src.count(old_co_combi) == 1
src = src.replace(old_co_combi, new_co_combi, 1)

# 8. arm_through passes arm=arm to _co_optimize (0 new branches in _optimize_with_dhw)
old_arm = """            space, dhw, status = self._co_optimize(
                h, space_power=space, dhw_power=optimal_dhw, status=status, best_score=best_score,
                solve_space=space_of, p_max=p_max, planner=planner, draw_rates=dhw_draw_rates,
            )"""
new_arm = """            space, dhw, status = self._co_optimize(
                h, space_power=space, dhw_power=optimal_dhw, status=status, best_score=best_score,
                solve_space=space_of, p_max=p_max, planner=planner, draw_rates=dhw_draw_rates, arm=arm,
            )"""
assert src.count(old_arm) == 1
src = src.replace(old_arm, new_arm, 1)

opt_p.write_text(src)
print("New optimizer.py lines:", len(src.splitlines()), flush=True)

# Now measure structure.py metrics & archscore on CC_TEST vs WT
sys.path.insert(0, str(WT / "tests"))
sys.path.insert(0, str(WT / "tools" / "audit"))
import structure as S  # noqa: E402
from archscore import score as AS, vector as AV  # noqa: E402

base_m = {k: v for k, v in json.loads((WT / "tests" / "structure_budgets.json").read_text()).items() if k != "recorded_at"}
S.REPO_ROOT = CC_TEST
S.PACKAGE_DIR = CC_TEST / "custom_components" / "heatpump_optimizer"
new_m = S.measure()["metrics"]
print("\n=== structure.py comparison ===", flush=True)
for k in sorted(base_m):
    b, n = base_m[k], new_m[k]
    if b != n:
        print(f"  CHANGED {k}: {b} -> {n} ({n - b:+d})", flush=True)
print("  module_excess_loc:", base_m["module_excess_loc"], "->", new_m["module_excess_loc"], flush=True)
for k in sorted(base_m):
    if new_m[k] > base_m[k]:
        print(f"  BREACH {k}: {new_m[k]} > {base_m[k]}", flush=True)

base_v = AV.measure(WT)
new_v = AV.measure(CC_TEST)
print("\n=== archscore ===", flush=True)
print(AS.report(base_v, new_v), flush=True)
