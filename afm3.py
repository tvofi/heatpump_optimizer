"""Mutants of the merged lines, the meter's pace and the sampled rule, on a copy of the head; each against tests/features_actuation.py."""
import os
import re
import subprocess
import sys

R = sys.argv[1] + "/"
P = R + "custom_components/heatpump_optimizer/"
only = sys.argv[2:]
D = "faulted, dropped=inp is not booked)"
M = [("null", "pump_arbiter.py", D, "faulted, dropped=(inp is not booked))"),
     ("the dropped run is not told to the ledger", "pump_arbiter.py", D, "faulted)"),
     ("every lapsed step stays booked in the ledger", "pump_arbiter.py", D, "faulted, dropped=True)"),
     ("the ledger judges the served duty", "pump_arbiter.py", "_observe(held, booked, _step_duty(coord, booked, now)", "_observe(held, booked, duty"),
     ("the lead mode serves the booked plan", "pump_arbiter.py", "        inp = _effective(duty_switch.record_for(coord), boost.held_for(coord), inp, now)\n        served", "        served"),
     ("the frequency target follows the booked split", "coordinator.py", "pump_arbiter.served_kw(self, self._commanded_split()), hz_min", "sum(self._commanded_split()), hz_min"),
     ("an empty range is written", "coordinator.py", "if target is None or hz_min > hz_max:", "if target is None:"),
     ("an unread meter is a stop", "pump_arbiter.py", "now, running, cv, base)", "now, bool(running), cv, base)"),
     ("an unread meter with no run known starts one", "arbiter_record.py", " if read and not held.meter.gone else None", " if not held.meter.gone else None"),
     ("an unread pass counts as seen", "arbiter_record.py", "    if running is None:\n        return minutes\n    rec.seen = now\n", "    rec.seen = now\n    if running is None:\n        return minutes\n"),
     ("a run of any age is still the run", "arbiter_record.py", "<= window.total_seconds():", "<= 1e9:"),
     ("an unread pass moves the last target", "pump_arbiter.py", "    if error is not None:\n        rec.cv_c, rec.rise_k, rec.w_c = cv, max(0.0, cv - rec.cv_c), min(max(cv + FEEDBACK_GAIN_K_PER_KW * error", "    if True:\n        rec.cv_c, rec.w_c = cv, min(max(cv + FEEDBACK_GAIN_K_PER_KW * (error or 0.0)")]
A, B = "arbiter_record.py", "pump_arbiter.py"
old = [m for m in M if m[0] != "a run of any age is still the run"]
M = old + [
    ("a run of any age is still the run", A, "0.0 <= utc_elapsed_seconds(now, rec.seen) <= FEEDBACK_WINDOW.total_seconds()", "0.0 <= utc_elapsed_seconds(now, rec.seen) <= 1e9"),
    ("a return meter of five minutes is fast enough", A, "METER_GAP_UNREAD_S = 120.0, 180.0", "METER_GAP_UNREAD_S = 300.0, 180.0"),
    ("a flow meter of four minutes is fast enough", A, "METER_GAP_UNREAD_S = 120.0, 180.0", "METER_GAP_UNREAD_S = 120.0, 240.0"),
    ("a flow meter gets the return limit", A, "limit = METER_GAP_FLOW_S if flow else METER_GAP_RETURN_S", "limit = METER_GAP_RETURN_S"),
    ("a meter unread between its reports may take three minutes", A, "180.0, 60.0", "180.0, 180.0"),
    ("a meter starts out as fast", A, "    late: bool = True", "    late: bool = False"),
    ("a return target on another rung gets the open loop", B, "return _flow_inlet_c(inp) if _return_unit(inp.config) else _controlled_c(inp)", "return _controlled_c(inp)"),
    ("a flow target with no supply gets the sampled rule", B, "return _flow_inlet_c(inp) if _return_unit(inp.config) else _controlled_c(inp)", "return _flow_inlet_c(inp)"),
    ("a reading of any age serves the loop", A, "            rate.late = True\n    if cv is None", "            pass\n    if cv is None"),
    ("a meter just past the limit keeps the loop", A, "min(last, gap) > limit", "min(last, gap) > 1.15 * limit"),
    ("one long gap makes a meter slow", A, "min(last, gap) > limit", "gap > limit"),
    ("a meter at the limit counts as fast", A, "METER_FAST_SHARE = 0.9", "METER_FAST_SHARE = 1.0"),
    ("one fast gap shows the pace", A, "self.fast < 2", "self.fast < 1"),
    ("two fast gaps end two hours of proof", A, "METER_PROOF = timedelta(hours=2)", "METER_PROOF = timedelta(minutes=2)"),
    ("a slow meter never comes back", A, "            self.slow_at = None\n", "            pass\n"),
    ("a gap that is not fast does not restart the proof", A, " or self.slow_at is not None and not self.fast:", ":"),
    ("the rule changes under a running compressor", A, "        if not held:\n", "        if True:\n"),
    ("an unread compressor counts as standing", A, "report, limit, jump, running is not False)", "report, limit, jump, running is True)"),
    ("one lost report is a rule", A, "for gap in self.lost) > 1", "for gap in self.lost) > 0"),
    ("a slow meter keeps the loop", A, "sampled = (held.meter.late or held.water.late) and not held.meter.gone", "sampled = False"),
    ("a lost return sensor leaves the loop running", A, "    if cv is None and not flow:\n        held.water.late = True\n", ""),
    ("a lost supply sensor puts a flow target on the sampled rule", A, "    if cv is None and not flow:", "    if cv is None:"),
    ("an unavailable meter gets the sampled rule", A, "sampled = (held.meter.late or held.water.late) and not held.meter.gone", "sampled = held.meter.late or held.water.late"),
    ("a value unchanged for an hour is an old reading on a report-on-change source", A, "last = rate.seen if report is None or not report[2] else report[0]", "last = rate.seen if report is None else report[0]"),
    ("a meter often unread keeps the loop", A, "if read and not held.meter.gone else None", "if read else None"),
    ("the diagnostics do not name a meter often unread", B, '("power_meter_often_unread", not held.meter.gone)', '("power_meter_often_unread", True)'),
    ("the sampled rule reads the controlled temperature", B, "sampled_run(held, now, base, _flow_inlet_c(inp), power,", "sampled_run(held, now, base, _controlled_c(inp), power,"),
    ("a run outlives a change of pace", A, "held.meter.gone or isinstance(held.feedback, SampledRun) is not sampled:", "held.meter.gone:"),
    ("the sampled rule moves twice as fast", A, "SAMPLED_RATE_K_PER_MIN = 0.2", "SAMPLED_RATE_K_PER_MIN = 0.4"),
    ("the sampled rule has no deadband", A, "SAMPLED_DEADBAND_SHARE = 0.1", "SAMPLED_DEADBAND_SHARE = 0.0"),
    ("a sampled run has no start hold", A, "    if utc_elapsed_seconds(now, rec.start) < FEEDBACK_START_HOLD.total_seconds():\n        rec.w_c, rec.sent_c = base, None\n        return None\n", ""),
    ("the sampled rule averages nothing", A, "    while utc_elapsed_seconds(now, rec.samples[0][0]) > FEEDBACK_WINDOW.total_seconds():", "    while len(rec.samples) > 1:"),
    ("a sampled run ends at its first stop", A, "(stopped and not _kept(rec, now))", "stopped"),
    ("a sampled run forgets the gap it stopped at", A, "    held.sampled_gap_k = gap if held.sampled_gap_k is None else min(held.sampled_gap_k, gap)\n", ""),
    ("the sampled rule is held under today's target", B, "live[0].cv_c, math.inf)", "live[0].cv_c, base)"),
    ("the sampled rule reads the loop's trim and rise", A, "        return 0.0, held.sampled_gap_k\n", "        return max(0.0, cv - rec.cv_c) + min(held.trim_k, 0.0), held.sampled_gap_k\n"),
    ("a slow water sensor keeps the loop", A, "(held.meter.late or held.water.late)", "held.meter.late"),
    ("a slow meter with fast water keeps the loop", A, "(held.meter.late or held.water.late)", "held.water.late"),
    ("a source not seen to poll reports at every pass", A, "    return state_stamp(state) or now, value, source_polls(hass, str(entity), state)", "    polls = source_polls(hass, str(entity), state)\n    return state_stamp(state) if polls else now, value, polls"),
    ("every long silence counts", A, "if polls or gap <= limit or moved > max(METER_JUMP_STEPS * self.step, jump):", "if True:"),
    ("late news does not count on a report-on-change source", A, " or moved > max(METER_JUMP_STEPS * self.step, jump):", ":"),
    ("an ordinary step is anything under the floor", A, "max(METER_JUMP_STEPS * self.step, jump)", "jump"),
    ("no floor under the ordinary step", A, "max(METER_JUMP_STEPS * self.step, jump)", "METER_JUMP_STEPS * self.step"),
    ("the last step stands for the smallest", A, "self.step = min(self.step, moved)", "self.step = moved"),
    ("three steps are ordinary", A, "METER_JUMP_C = 1.5,", "METER_JUMP_C = 3.0,"),
    ("half a kilowatt is no news", A, "= 1.5, 0.1, 0.2", "= 1.5, 0.5, 0.2"),
    ("a degree is no news", A, "= 1.5, 0.1, 0.2", "= 1.5, 0.1, 1.0"),
    ("a tenth of a degree is news", A, "= 1.5, 0.1, 0.2", "= 1.5, 0.1, 0.1"),
    ("a flow target is paced by its return sensor", A, "CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY if flow else CONF_HEAT_PUMP_RETURN_TEMP_ENTITY", "CONF_HEAT_PUMP_RETURN_TEMP_ENTITY"),
    ("a closed run stays closed under a boost", B, "        duty_switch.forget_closed(rec)\n", ""),
    ("a boost forgets an open run too", "duty_switch.py", "    rec.dhw_run = rec.dhw_run if rec.dhw_run and rec.dhw_run[1] else None\n", "    rec.dhw_run = None\n"),
    ("the sampled rule reads the loop's stop gap", A, "        return 0.0, held.sampled_gap_k\n", "        return 0.0, held.stop_gap_k\n"),
    ("the learned stop gap outlives the planned run", A, "        held.stop_gap_k = None\n", ""),
    ("the last rise before a stop is not counted", A, "rec.cv_c - rec.sent_c + rec.rise_k", "rec.cv_c - rec.sent_c"),
    ("a rise does not raise the bound of a stop gap", A, "held.stop_gap_k - rise", "held.stop_gap_k"),
    ("a fall counts as a rise", B, "rec.w_c = cv, max(0.0, cv - rec.cv_c),", "rec.w_c = cv, cv - rec.cv_c,"),
    ("a target goes below the water at the lowest draw", A, "        return -down\n", "        return 0.0\n"),
    ("only the lowest draw itself is spared", A, "FEEDBACK_LOWEST_SHARE = 1.25", "FEEDBACK_LOWEST_SHARE = 1.0"),
    ("half over the lowest draw is spared", A, "FEEDBACK_LOWEST_SHARE = 1.25", "FEEDBACK_LOWEST_SHARE = 1.5"),
    ("twice the plan is far above it", A, "FEEDBACK_DIP_K = 3.0, 0.7", "FEEDBACK_DIP_K = 2.0, 0.7"),
    ("the trim lowers the bound without limit", A, "FEEDBACK_DIP_K = 3.0, 0.7", "FEEDBACK_DIP_K = 3.0, 1.5"),
    ("a trim lowers the bound at any draw", A, "far = power > FEEDBACK_FAR_SHARE * plan and", "far ="),
    ("a young run is dipped too", A, " and not young and held.stop_gap_k is None", " and held.stop_gap_k is None"),
    ("the loop stops the pump on purpose again and again", A, " and not young and held.stop_gap_k is None", " and not young"),
    ("no more room on a coarse step", A, "max(min(step, 0.5) - 0.1 - down, 0.0)", "0.0"),
    ("a step of a kelvin gives its whole room", A, "min(step, 0.5)", "step"),
    ("a Fahrenheit step is read as kelvin", A, "temperature_c(grid.step, grid.unit) - temperature_c(0.0, grid.unit)", "grid.step"),
    ("an unread pass has no room", A, "        return rec.room_k\n", "        return 0.0\n"),
    ("the room is not used", A, "return rise - rec.room_k,", "return rise,"),
]
for name, f, a, b in M:
    s = open(P + f).read()
    if s.count(a) != 1:
        print(f"{name}: BAD {s.count(a)}", flush=True)
        continue
    if only[:1] == ["dry"] or only and not any(o in name for o in only):
        continue
    open(P + f, "w").write(s.replace(a, b))
    try:
        r = subprocess.run([sys.executable, "tests/features_actuation.py"], cwd=R, env={**os.environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True)
    finally:
        open(P + f, "w").write(s)
    bad = re.findall(r"^ *FAIL.*", r.stdout, re.M)
    print(f"{name}: rc={r.returncode} {len(bad)} FAIL {bad[0][:200] if bad else (r.stderr.strip().splitlines() or [''])[-1][:160]}", flush=True)
print("MDONE")
