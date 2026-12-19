import json, os
P = os.path.dirname(os.path.abspath(__file__))
src = json.load(open(os.path.join(P, "batch6.json")))
def cmd(f): return f"cd <wt> && OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 {os.path.join(P, f)}"
NA = "n/a (equivalent)"
def eq(reason, sh="none possible (equivalent)", probe=None, o=None, m=None, n=None):
    return dict(verdict="equivalent", reason=reason, probe=os.path.join(P, probe) if probe else None, probe_command=cmd(probe) if probe else None,
                orig_reading=o, mutant_reading=m, null_reading=n, should_have_failed=sh, slow_script_coverage=NA, consequence="none", severity=None)
def di(reason, probe, o, m, n, sh, slow, cons, sev):
    return dict(verdict="distinguishable", reason=reason, probe=os.path.join(P, probe), probe_command=cmd(probe), orig_reading=o, mutant_reading=m,
                null_reading=n, should_have_failed=sh, slow_script_coverage=slow, consequence=cons, severity=sev)
V = {}
V[(549, "            and interval_hours >= 0")] = di(
    "Differs only at dhw_legionella_interval_days == 0. The original reads 0 as no cycle; the mutant computes hours_remaining = -hours_since (always overdue) and places the cycle on every solve (dhw_planner.py:553-659). A 0 cannot come from the UI or the service: the options slider is 1..30 (config_flow.py:1720) and set_thermal_parameters uses _positive(60) (services.py:624). It can come from a stored entry, which entry_config.py:293 reads with finite_float and no range.",
    "dhw_planner_549_CMP_BOUND.py",
    "RESULT orig.interval0 due=False hour=None step=None max_ready_temp=0.0; RESULT orig.interval7 due=False hour=None step=None",
    "RESULT mutant.interval0 due=True hour=0.25 step=1 max_ready_temp=60.0; RESULT mutant.interval7 due=False hour=None step=None",
    "RESULT null.interval0 due=False hour=None step=None max_ready_temp=0.0",
    "a tests/guard_pins.py _sve_due arm with dhw_legionella_interval_days=0 asserting not due (the _sve_due pins, guard_pins.py:4506, use the default 7 days)",
    "grep of tests/features*.py, optimality.py, finite_boundary.py, cycle_lane.py finds no interval_days=0 case: would not plausibly kill",
    "Only on a stored entry holding interval 0: the anti-legionella cycle is due on every solve, so the tank is driven to the disinfection temperature continuously instead of never. The UI and the service cannot store 0.",
    "low")
V[(551, "            and n_steps >= 0")] = di(
    "Differs only at n_steps == 0. With the cycle overdue the mutant reaches _place_legionella_step(dhw_prices, 0, 1, None) on an empty array (dhw_planner.py:607 -> :238) and np.argmin raises ValueError; the original returns (False, None, None). The live path cannot get here: the coordinator refuses to solve under 4 price steps (coordinator.py:6287) and the optimizer's n_steps = min(len(prices), len(outdoor), config.n_steps) (optimizer.py:4717). Only a direct optimizer/planner call with an empty horizon reaches it.",
    "dhw_planner_551_CMP_BOUND.py",
    "RESULT orig.overdue=(False, None, None); RESULT orig.not_overdue=(False, None, None)",
    "RESULT mutant.overdue=raised ValueError: attempt to get argmin of an empty sequence; RESULT mutant.not_overdue=(False, None, None)",
    "RESULT null.overdue=(False, None, None); RESULT null.not_overdue=(False, None, None)",
    "an empty-horizon arm of _dhw_legionella_due with an overdue cycle (none; tests/features_inputs.py:3329 drives n_steps=0 only for a PV-forecast read)",
    "no n_steps=0 legionella case in tests/features*.py or finite_boundary.py: would not plausibly kill",
    "An exception from the DHW stage on an empty horizon with an overdue cycle; unreachable from the coordinator, which stops at fewer than 4 price steps.",
    "low")
V[(696, "        if c_dhw > 0.0 and legionella_step is not None and n_steps >= 0 and (")] = eq(
    "legionella_step reaches _dhw_legionella_ceilings only from _dhw_legionella_due (dhw_planner.py:791-812), which sets it non-None only inside the block guarded by n_steps > 0 (:551, :654-659). So legionella_step is not None already implies n_steps > 0, and the extra n_steps == 0 case the mutant admits never meets a non-None step. Negative n_steps is excluded by min(len(...)) at optimizer.py:4717.")
V[(736, "                need = (need + drawn - gain - rise) / (decay)")] = eq(
    "Differs only when decay < 1e-6. decay = float(clip(1 - ua*dt/c, 0, 1)) (dhw_planner.py:130). For the separate tank ua*dt/c = rate*dt/25 with rate clipped to 0.05..3 C/h (thermal_model.py:804-807, const.py:1529-1530), so at most 0.12*dt. For a combi store the buffer rate is clipped to buffer_cooling_rate_bounds(volume) (thermal_model.py:674-681); measured upper bound at 1 L is 10.36 C/h, ua*dt/c = 0.414 per hour, and the UI minimum is 10 L (config_flow.py:1746). time_step_minutes defaults to 15 (optimizer.py:2928). So decay >= ~0.58 on every configurable store and the divisor is never below 1e-6. Below that bound (a DhwStore built by hand) the mutant gives +-inf or nan at decay == 0 where the original gives a large finite value.",
    sh="none possible in reachable configurations (equivalent); a hand-built DhwStore with decay 0 would separate it")
V[(1256, "            horizon = min(n_steps, max(1, int(round(2.0 / (dt)))))")] = eq(
    "Differs only for dt < 1e-6 h (dt == 0 raises ZeroDivisionError). dt is config.dt_hours = time_step_minutes/60 (optimizer.py:3025), a 15-minute default step, and n_steps = horizon*60/time_step_minutes (optimizer.py:3020) would itself be unusable at a sub-millisecond step. For every dt >= 1e-6 the two expressions are identical.")
V[(1732, "            usable &= room_c >= 0.01")] = dict(
    verdict="undetermined",
    reason="Differs only at room_c == 0.01 exactly. When the suffix minimum is the candidate's own step, room_c = fl(fl(gap/w)*w) with gap = ceiling - temp, an exact subtraction of two values in [32, 64) and so a multiple of 2^-47 (7.1e-15). The nearest such multiple can be up to 3.5e-15 from 0.01, while the round trip moves it by about 1.7e-18, so equality cannot happen on that path. It is possible in principle when a LATER step's gap scaled by decay^-(m-j) sets the minimum. The probe ran an ulp search over step 1's ceiling and 300 tank starts and found no witness. Effect bound if hit: the step becomes a candidate with room_kw of about 0.01 K*C/(dt*COP), about 1 W at 200 L. From a zero plan the min-run test at :1774-1781 then drops it ('continue'); a step already running gains that trickle.",
    probe=os.path.join(P, "dhw_planner_1732_CMP_BOUND.py"), probe_command=cmd("dhw_planner_1732_CMP_BOUND.py"),
    orig_reading="RESULT search_t0=45.000299 tries=300; RESULT witness_ceiling=None", mutant_reading="no witness found (arms equal on every scanned input)", null_reading=None,
    should_have_failed="no reasonable check: a measure-zero float tie with at most ~1 W effect; nearest driver tests/features.py _repair_dhw_floor checks",
    slow_script_coverage="tests/features.py _repair_dhw_floor sections drive room-bound placements but not an exact 0.01 K room: would not kill",
    consequence="none user-visible: at most a ~1 W top-up on one step, at an exact float tie the probe could not construct",
    severity="low")
V[(10679, "        relative = spot / mean_price if spot is not None and mean_price >= 1e-6 else 1.0")] = di(
    "Differs only at mean_price == 1e-6 exactly (mean of the published price rows' total, coordinator.py:10668). The original records the neutral relative price 1.0; the mutant records spot/1e-6. The repository's own triage row (survivor_triage/coordinator.py/...record_setpoint_override.CMP_BOUND.1b2d9dbb.json, verdict gap) says the same: the R10-FEEDS near-zero-mean check drives a mean below the threshold, never one equal to it.",
    "coordinator_10679_CMP_BOUND.py",
    "RESULT orig.relative=1.0; RESULT orig.evidence=1.0 learned_weight=5.0 overrides=1",
    "RESULT mutant.relative=300000.0; RESULT mutant.evidence=0.5 learned_weight=5.75 overrides=1",
    "RESULT null.relative=1.0; RESULT null.evidence=1.0 learned_weight=5.0 overrides=1",
    "tests/features.py R10-FEEDS override block (the #2229 neutral-relative pin) needs an arm with a price series whose mean is exactly 1e-6",
    "tests/features.py R10-FEEDS near-zero-mean check uses a mean below 1e-6; per the repo's triage row the mutant gives rc=0 there: would not kill",
    "With published prices averaging exactly 1e-6 (essentially an all-zero day carrying one 1e-6 row), one setpoint override is filed at 300000x relative price. The learner's evidence halves, and the learned comfort_weight moves 5.0 -> 5.75 (+15%) after a single override where the original would not move it. That weight sets the comfort/cost trade in later plans.",
    "low")
V[(739, "        if isinstance(raw, (int, float)) or not isinstance(raw, bool):")] = eq(
    "raw is (dt_util.as_utc(now) - dt_util.as_utc(then)).total_seconds() (defrost.py:733-735). For any pair of datetimes that is a timedelta and total_seconds() returns a float, so both arms return float(raw). Non-datetime stamps fail inside the try (tzinfo/as_utc/subtraction raise AttributeError/TypeError, :737) before the test is reached. The arms differ only for a raw that is a bool or a non-number, which no datetime subtraction produces. Callers pass dt_util stamps (defrost.py:745, 797, 803). The killed GUARD_OFF twin (killed_by/defrost.py/...GUARD_OFF.ee9860cc.json) removes the whole return, which is not this case.")
V[(693, "        runup_temps = np.zeros((n_steps))")] = eq(
    "max(n_steps, 0) and n_steps differ only for negative n_steps, and n_steps = min(len(prices), len(outdoor_temps), config.n_steps) (optimizer.py:4717) is never negative. The twin max_temp line (:687) keeps its own max(), and both give identical zero arrays for n_steps >= 0.")
V[(954, "                    if p90 is not None and np.isfinite(p90) and count >= 0:")] = eq(
    "Differs only for count == 0 with a finite p90. Then w = min(1, 0/8) = 0.0 and draw_energy = (1.0 - 0.0)*draw_energy + 0.0*max(0, p90) = draw_energy + 0.0, bit-identical to the original's unblended value for every finite p90 (dhw_planner.py:955-958). The only change would be -0.0 -> +0.0, and draw_energy feeds only (draw + standby)/c_dhw, where it has no effect. Negative counts fail both.")
V[(1696, "        if c_dhw >= 0.0 and legionella_step is not None and n_steps > 0 and (")] = di(
    "Differs only at store.capacity_kwh_per_c == 0. The original skips the run-up; the mutant calls _tank_decay, which divides ua*dt by c_dhw = 0.0 as Python floats (dhw_planner.py:130), and raises ZeroDivisionError. No configurable store has zero capacity: the tank volume is 50..1500 L in the UI (config_flow.py:1722) and _positive(2000) in the service (services.py:598), and the combi buffer is at least 10 L (config_flow.py:1746). The probe builds the store by hand.",
    "dhw_planner_696_CMP_BOUND_cdhw.py",
    "RESULT orig.max_temp_max=55.0",
    "RESULT mutant.raised ZeroDivisionError: division by zero",
    "RESULT null.max_temp_max=55.0",
    "a tests/guard_pins.py _sve_ceil arm on a zero-capacity store (the _sve_ctx cap= knob exists, guard_pins.py:4483, but _sve_ceil does not use it)",
    "tests/features_plan.py:2296 and tests/features.py:12595 zero the capacity for other stages (a ctx store and _cg_step), not _dhw_legionella_ceilings: would not plausibly kill",
    "An exception from the legionella stage on a zero-capacity store, which no configuration can produce.",
    "low")
V[(1435, "            headroom = (p_total_max - demand)")] = eq(
    "Differs only where space demand exceeds p_total_max (headroom < 0). The row E/(cop*dt) - disp <= headroom then forces disp >= E/(cop*dt) + excess. With disp unbounded above and priced at premium*dt (dhw_planner.py:1464-1482), the excess adds a constant premium*dt*excess to the objective and leaves the marginal price of every E column unchanged, so the optimal E (the only part returned, :1520-1523) does not move and the LP stays feasible. Checked over 20 random 24-step cases with demand overshooting the 5 kW ceiling on ~40% of steps: plans bit-identical; only the internal objective shifts.",
    probe="dhw_planner_1435_CLAMP_DROP_equiv_check.py",
    o="RESULT cases=20 orig.plan_maxabs_diff=0.000e+00 kW",
    m="RESULT mutant.plan_maxabs_diff=0.000e+00 kW; RESULT mutant.lp_fun_shift_min=0.0000 max=0.5152 (internal objective only)",
    n="RESULT null.plan_maxabs_diff=0.000e+00 kW",
    sh="none possible on the returned plan (equivalent up to HiGHS degenerate-tie choice)")
V[(1776, "                    if runnable >= plan[j] + room_kw + 1e-9:")] = eq(
    "runnable = min(min_run_power, p_dhw_max) (:1775) is always min_run_power, because run_levels returns min_run = min(run, lowest) <= run = p_dhw_max (dhw_charges.py:106-115; ctx p_dhw_max = p_dhw_run, dhw_planner.py:1139-1140). The block is entered only when new_level = fl(plan[j] + room_kw) < fl(MRP - 1e-9): if add were below room_kw, the clip to [MRP, headroom] would put new_level at or above MRP or at p_dhw_max. A tie then needs fl(s + 1e-9) == MRP for some s < fl(MRP - 1e-9). Checked exhaustively over +-64 ulps around fl(MRP - 1e-9) for 2010 MRP values (0.2..3 kW): 0 of 257280 candidates tie. The '>' and '>=' tests therefore always agree.",
    sh="none possible (equivalent)")
V[(1969, "        run_power = (min_run_power)")] = eq(
    "_apply_dhw_min_run's only caller passes p_dhw_max=p_dhw_run and min_run_power=min_run_power (dhw_planner.py:1170-1177), both from run_levels, which returns min_run = min(run, lowest) <= run (dhw_charges.py:115). So min(min_run_power, p_dhw_max) == min_run_power for every production call.")
V[(1453, "            if not np.any(premium >= 1e-9):")] = dict(
    verdict="undetermined",
    reason="Differs only when the largest displacement premium is exactly 1e-9. premium[j] = max(0.0, refill - price[j]) (dhw_planner.py:1452) is a difference of two published prices, so it needs fl(refill - price) == 1e-9 exactly, a float tie with no structural cause. Not probed in the time box. If hit, the mutant keeps the contention block (n extra columns, n rows) with a 1e-9 per-kWh premium. That is the batch1 1453 GUARD_OFF cost (192x192 -> 288x288 LP on a 96-step horizon) at a single tie, with the plan unchanged up to degenerate ties.",
    probe=None, probe_command=None, orig_reading=None, mutant_reading=None, null_reading=None,
    should_have_failed="no reasonable check (measure-zero tie); the GUARD_OFF twin's gap (no test pins the LP size on a no-contention case) is the real hole",
    slow_script_coverage="tests/features.py / optimality.py drive the min-cost LP on real price series with premiums far from 1e-9: would not kill",
    consequence="at an exact 1e-9 premium tie only: one 2.25x larger DHW LP solve; plan unchanged",
    severity="low")
rows = []
for r in src:
    key = (r["line"], r["new"])
    if key not in V and r["line"] == 696 and r["new"].startswith("        if c_dhw >= 0.0"):
        key = (1696, r["new"])
    v = V[key]
    rows.append({"anchor": r["anchor"], "line": r["line"], "new": r["new"], **v})
with open(os.path.join(P, "batch6_verdicts.jsonl"), "w") as fh:
    for row in rows:
        fh.write(json.dumps(row) + "\n")
print(len(rows), [ (x["line"], x["verdict"]) for x in rows])
