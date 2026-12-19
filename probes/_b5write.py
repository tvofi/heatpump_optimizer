import json, os
P = os.path.dirname(os.path.abspath(__file__))
src = json.load(open(os.path.join(P, "batch5.json")))
def cmd(f): return f"cd <wt> && OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 {os.path.join(P, f)}"
NA = "n/a (equivalent)"
def eq(reason, sh="none possible (equivalent)", probe=None, reading=None):
    return dict(verdict="equivalent", reason=reason, probe=os.path.join(P, probe) if probe else None, probe_command=cmd(probe) if probe else None,
                orig_reading=reading, mutant_reading=reading, null_reading=None, should_have_failed=sh, slow_script_coverage=NA, consequence="none", severity=None)
def di(reason, probe, o, m, n, sh, slow, cons, sev):
    return dict(verdict="distinguishable", reason=reason, probe=os.path.join(P, probe), probe_command=cmd(probe), orig_reading=o, mutant_reading=m,
                null_reading=n, should_have_failed=sh, slow_script_coverage=slow, consequence=cons, severity=sev)
V = {}
V[(4506, "                        over = dT_buf >= dT_cap")] = eq(
    "Differs only at dT_buf == dT_cap. The mutant then adds (dT_buf - dT_cap)*C_buf = 0.0 to refused_acc and sets dT_buf = dT_cap, the value it already holds (thermal_model.py:4506-4510). NaN compares False under both. Same shape as batch4's scalar twin at :3892.")
V[(4420, "                if count >= 0 and p90 is not None:")] = eq(
    "DrawStats.count is len(reservoir) (dhw_draws.py:119-120) and DrawStats.quantile returns None exactly when the reservoir is empty or absent (dhw_draws.py:122-126), so count == 0 implies p90 is None and the second conjunct already refuses. The repository's own triage row (tests/mutation_ledger/survivor_triage/coordinator.py/..._dhw_plan_fields.CMP_BOUND.9f6bb651.json) reaches the same conclusion while keeping it recorded as a gap.")
V[(7012, "            if t <= now or t > horizon:")] = di(
    "Differs only when a forecast timestamp equals utcnow() exactly; the point is then dropped from the published solar_forecast attribute (coordinator.py:7708). Live utcnow() carries microseconds against hour-aligned Open-Meteo times, so outside a frozen clock this is a coincidence; triage row 8c7cab88 records it as a gap after its entities.py pin proved vacuous.",
    "coordinator_7012_CMP_BOUND_start.py",
    "RESULT orig.n_points=49 first_t=2026-12-19T11:00:00+00:00 last_t=2026-12-21T11:00:00+00:00",
    "RESULT mutant.n_points=48 first_t=2026-12-19T12:00:00+00:00 last_t=2026-12-21T11:00:00+00:00",
    "RESULT null.n_points=49 first_t=2026-12-19T11:00:00+00:00 last_t=2026-12-21T11:00:00+00:00",
    "a check driving _solar_forecast_view with a frozen utcnow on a forecast timestamp (none exists; tests/solar_alignment.py is skip-unreached for this site)",
    "not checked in the slow scripts in the time box; no grep hit for _solar_forecast_view or solar_forecast boundary in tests/features*.py was looked for",
    "One irradiance point (the interval ending now) missing from a diagnostic sensor attribute, only when the clock lands exactly on a forecast timestamp. No plan input.", "low")
V[(181, "    if value < centers[0]:")] = eq(
    "Differs only at value == centers[0]: the mutant enters the loop at i=0, where value < centers[1] holds, and returns (0, (c0 - c0)/span) = (0, 0.0), the original's answer (defrost.py:181-186). NaN fails both comparisons in both arms and falls to (len-2, 1.0) identically.")
V[(582, "    return value if value is None or lo < value <= hi else None")] = di(
    "Differs at value == lo: an ECL110 state payload reporting the window's minimum (-20 by default, the value the integration's own clip commands, coordinator.py:7492) is refused as implausible. The handler (coordinator.py:4266-4277) then neither publishes ecl110_displace_command / ecl110_effective_displace nor updates _ecl110_current_displace, which heat_curve.already_sent compares at each step boundary (coordinator.py:7496).",
    "coordinator_582_CMP_BOUND_lo.py",
    "RESULT orig.published={'ecl110_displace_command': -20.0, 'ecl110_effective_displace': -20.0} | current_displace=-20.0 | boundary_resend_skipped=False",
    "RESULT mutant.published={} | current_displace=0.0 | boundary_resend_skipped=True",
    "RESULT null.published={'ecl110_displace_command': -20.0, 'ecl110_effective_displace': -20.0} | current_displace=-20.0 | boundary_resend_skipped=False",
    "a check feeding _async_handle_ecl110_state_message (or _parse_ecl110_state with a window) a displace/effective_displace equal to the window edge; triage row ec86de5c records the entities.py pin as vacuous",
    "tests/features.py:1049-1055 drives _async_handle_ecl110_state_message with displace 1e308 and -2.5 only, never a window edge: would not plausibly kill",
    "At the window's minimum the ECL110 readback is dropped: the effective-displace sensor and climate attribute stay at the previous value, and if the controller was moved to the minimum by someone else the integration's boundary re-assert of its own command is skipped (already_sent compares against the stale value), so the controller stays at the deepest setback.",
    "high")
V[(4609, '                abs(finite_float(action.get("displace_value"), 0.0)) >= 0.01')] = di(
    "Differs only for a plan displace of exactly +-0.01 K with heat_pump_on False: the mutant marks the space pump curve-driven and runs it. displace_schedule values are continuous solver floats (optimizer.py:6809-6845), so exactly 0.01 is a coincidence. Matches the repository's triage reason for 8c3893c0.",
    "coordinator_4609_CMP_BOUND.py",
    "RESULT orig.space_cmd_0.01=[(False, 'provably idle and warm; trimming pump losses')] space_cmd_0.02=[(True, 'the heat curve is being driven')]",
    "RESULT mutant.space_cmd_0.01=[(True, 'the heat curve is being driven')] space_cmd_0.02=[(True, 'the heat curve is being driven')]",
    "RESULT null.space_cmd_0.01=[(False, 'provably idle and warm; trimming pump losses')] space_cmd_0.02=[(True, 'the heat curve is being driven')]",
    "tests/features_actuation.py (in closure, ran green): no case drives _async_drive_pumps with displace_value == 0.01",
    "not checked in the slow scripts in the time box",
    "The space circulation pump runs for one step it would have trimmed, when the plan's displace is exactly 0.01 K: some tens of watts of pump power.", "low")
V[(7012, "            if t < now or t >= horizon:")] = di(
    "Differs only when a forecast timestamp equals now + 48 h exactly; the last point is dropped from the published solar_forecast attribute. Same frozen-clock-only reach as the start-edge twin.",
    "coordinator_7012_CMP_BOUND_end.py",
    "RESULT orig.n_points=49 first_t=2026-12-19T11:00:00+00:00 last_t=2026-12-21T11:00:00+00:00",
    "RESULT mutant.n_points=48 first_t=2026-12-19T11:00:00+00:00 last_t=2026-12-21T10:00:00+00:00",
    "RESULT null.n_points=49 first_t=2026-12-19T11:00:00+00:00 last_t=2026-12-21T11:00:00+00:00",
    "a check driving _solar_forecast_view with a frozen utcnow (none exists)",
    "not checked in the slow scripts in the time box",
    "The 48th-hour irradiance point is missing from a diagnostic attribute when the clock lands on a forecast timestamp. No plan input.", "low")
V[(184, "        if value <= centers[i + 1]:")] = di(
    "At value == an interior centre the mutant returns (i, 1.0) instead of (i+1, 0.0). In exact arithmetic the bilinear factor is the same, but the two arms read different neighbour cells, so one can take the uniform shortcut (defrost.py:363-368) while the other sums four weights, differing by one ulp. At the last centre both give (len-2, 1.0).",
    "defrost_184_CMP_BOUND.py",
    "RESULT orig.n_humidities_bitwise_differ=0 max_abs_diff=0.0 at_70_1=0.8153889950553426",
    "RESULT mutant.n_humidities_bitwise_differ=27 max_abs_diff=1.1102230246251565e-16 at_70_1=0.8153889950553426",
    "RESULT null.n_humidities_bitwise_differ=0 max_abs_diff=0.0 at_70_1=0.8153889950553426",
    "only a bitwise pin of DefrostDerate.factor at an interior TEMP_CENTERS value with a learned non-uniform grid would see it; env_drift.py's golden tolerance absorbs a 1e-16 COP change",
    "a 1e-16 difference sits below any tolerance in the slow scripts; none would plausibly kill it",
    "A one-ulp (1.1e-16) change in the defrost derate at an exact cell-centre forecast temperature; internal only, no plausible effect on a plan.", "low")
V[(3546, "        if cold < 0.0 or ua <= 0.0:")] = di(
    "Different text from batch4's :3546 row (that one moved the ua conjunct; it was equivalent). Here cold == 0.0 exactly reaches log(hot / cold) on Python floats and raises ZeroDivisionError. Reachable through config: a separate tank with the plant-room temperature at the top of its range (35 C, config_flow.py:1748) and the DHW minimum at the bottom of its range (35 C, config_flow.py:1714) gives floor == ambient (thermal_model.py:3516, 2153-2156). dhw_hold_hours is called in every DHW plan (dhw_planner.py:1086) and in the coordinator's data (coordinator.py:7734).",
    "thermal_model_3546_CMP_BOUND.py",
    "RESULT orig.hold_hours_room35=168.0 (store_ambient=35.0, floor=35.0); hold_hours_room20=70.60815503226698",
    "RESULT mutant.hold_hours_room35=raised ZeroDivisionError: division by zero; hold_hours_room20=70.60815503226698",
    "RESULT null.hold_hours_room35=168.0 (store_ambient=35.0, floor=35.0); hold_hours_room20=70.60815503226698",
    "a check of dhw_coast_hours / dhw_hold_hours with to_temp == ambient (store floor equal to the tank room); tests/features_model.py and validate.py ran green without one",
    "tests/features.py:12312-12625 calls dhw_hold_hours/dhw_coast_hours (combi tap and steep-loss cases) against the default tank room (DEFAULT_TANK_ROOM_TEMP), not a floor equal to ambient: would not plausibly kill. The 57 golden scenarios do not set a 35 C plant room.",
    "With plant room and DHW minimum both at 35 C (each inside its config range), every DHW-enabled solve and the coordinator data build raise ZeroDivisionError: no plan until the config is changed.",
    "high")
V[(4024, "        if False:")] = eq(
    "With n_sub == 1 the single-zone loop (thermal_model.py:4037-4050) makes the same one _simulate_step_single call with dt_hours/1 (exact), passing _cop = compute_cop(outdoor, humidity) (the call the body makes itself when unvalved, :3693-3696) and _q_solar = compute_solar_gain(radiation) (same as :3712); behind a valve the body recomputes the COP anyway. Ledgers are refused/1 and source_kw/1. The probe shows identical state, ledgers and compute_cop call counts over unvalved and throttled steps at default parameters (the throttled case may already subdivide, so the one extra outer compute_cop per throttled n_sub == 1 step that reading predicts was not exercised).",
    probe="thermal_model_4024_GUARD_OFF.py",
    reading="RESULT orig/mutant/null.state_equal_to_orig=True cop_calls_unvalved=3 cop_calls_throttled=27 (mode=manual)")
V[(582, "    return value if value is None or lo <= value < hi else None")] = di(
    "Differs at value == hi: an ECL110 state payload reporting the window's maximum (+20 by default, what the clip commands at a boost, boost.py:627) is dropped, as for the lo-edge twin.",
    "coordinator_582_CMP_BOUND_hi.py",
    "RESULT orig.published={'ecl110_displace_command': 20.0, 'ecl110_effective_displace': 20.0} | current_displace=20.0 | boundary_resend_skipped=False",
    "RESULT mutant.published={} | current_displace=0.0 | boundary_resend_skipped=True",
    "RESULT null.published={'ecl110_displace_command': 20.0, 'ecl110_effective_displace': 20.0} | current_displace=20.0 | boundary_resend_skipped=False",
    "a check feeding an edge-valued ECL110 state payload (none exists)",
    "tests/features.py:1049-1055 feeds 1e308 and -2.5 only, never +20: would not plausibly kill",
    "At the window's maximum the readback is dropped: stale published effective displace, and a controller left at full boost by someone else is not corrected at the next boundary (overheating).",
    "high")
V[(5430, "        if not np.isfinite(observed_cop) or observed_cop < 0.1:")] = di(
    "Differs only at an observed COP of exactly the double 0.1. A COP sensor cannot give it (flow_meter.read_cop refuses outside COP_READING_RANGE (0.5, 10), flow_meter.py:49,111-118, and span_cop averages those). Heat over electricity can (e.g. 0.2 kW / 2.0 kW). The mutant then folds a tenth-COP sample: cop_scale steps down by the 5 % cap and the health watch records COP 0.1. Matches the repository's triage reason (gap, input exists but is not reached).",
    "coordinator_5430_CMP_BOUND.py",
    "RESULT orig.refusal='observed_cop' cop_scale_after_10=1.000000 measured_cop_recorded=None health_calls=0",
    "RESULT mutant.refusal=None cop_scale_after_10=0.745062 measured_cop_recorded=0.1 health_calls=10",
    "RESULT null.refusal='observed_cop' cop_scale_after_10=1.000000 measured_cop_recorded=None health_calls=0",
    "a check driving _fold_cop_evidence with heat/electric giving exactly 0.1 (none exists; block_duty.py, guard_pins.py and features_model.py ran green)",
    "not checked in the slow scripts in the time box",
    "Only at an exact 0.1 ratio: one interval lowers the learned COP scale by up to 5 % and feeds a 0.1 COP to the health watch. The probe's 10 repeats are a stress, not a likely sequence.", "low")
V[(4410, "        if p.two_zone_enabled or throttled:")] = eq(
    "The block only computes ua_rad / ua_floor, which are read only under `p.two_zone_enabled and throttled` (thermal_model.py:4463-4465, 4486-4488). With `or` they are also computed, from floored divisors (cop_nominal_floored, emitter_design_delta_t_floored >= 1.0, :717-724) that cannot raise, and never read. Cost: two property reads and four multiplies once per batch call, not per step.",
    sh="none possible (equivalent in value; only a once-per-batch extra property read, below any CPU check)")
V[(5430, "        if False:")] = di(
    "With the guard gone a non-positive or tiny observed COP is folded. A COP sensor cannot give one (range (0.5, 10)), but a thermal-power or flow-heat reading of 0.0 or a few tens of watts while the compressor draws is accepted upstream (flow_meter.py:136-145 returns 0.0 for a stopped run; read_heat_output_kw keeps kw >= 0, flow_meter.py:172). Each such interval drives cop_scale down by the 5 % cap (floored at COP_SCALE_MIN 0.5) and records a COP of 0 in the health watch. The earlier frost-band, distorted, span-open and freeze gates still apply.",
    "coordinator_5430_GUARD_OFF.py",
    "RESULT orig.refusal='observed_cop' cop_scale_after_10=1.000000 measured_cop_recorded=None health_calls=0",
    "RESULT mutant.refusal=None cop_scale_after_10=0.737424 measured_cop_recorded=0.0 health_calls=10",
    "RESULT null.refusal='observed_cop' cop_scale_after_10=1.000000 measured_cop_recorded=None health_calls=0",
    "a check folding a zero or sub-0.1 measured heat interval through _fold_cop_evidence and asserting COP_REFUSED_OBSERVED (none exists; its triage row records the entities.py pin as vacuous)",
    "not checked in the slow scripts in the time box",
    "Zero or near-zero heat readings each cut the learned COP scale by up to 5 %, so every plan prices heat as costlier than it is, and the COP health watch is fed a zero COP. Bounded by the 0.5 floor and recovering as good samples arrive.",
    "high")
V[(142, "DEFROST_DUTY_MAX = 0.6")] = eq(
    "DEFROST_DUTY_MAX is read only by derate_from_duty (defrost.py:204), whose result is max(DERATE_MIN = 0.55, 1 - 1.5*duty) (defrost.py:115, 205). At duty 0.30, 1 - 0.45 is exactly 0.55, so every duty above 0.30 already floors at 0.55 in both arms. A sweep of 200001 duties over [0.3, 0.6] (and the clamp above 0.6) gave 0 differences.",
    reading="sweep over duty in [0.3,0.6], 200001 points: diffs 0")
V[(746, "            if delta is not None and delta >= 0:")] = eq(
    "Differs only at delta == 0 (or -0.0): the mutant adds 0.0 to _seconds_on, which leaves the float unchanged (defrost.py:745-748); _since = now is set in both arms.")
out = []
for r in src:
    v = V[(r["line"], r["new"])]
    out.append({"anchor": r["anchor"], "line": r["line"], "new": r["new"], **v})
with open(os.path.join(P, "batch5_verdicts.jsonl"), "w") as fh:
    for o in out: fh.write(json.dumps(o) + "\n")
print(len(out), sum(o["verdict"] == "distinguishable" for o in out))
