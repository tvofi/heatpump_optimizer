"""afm.py's mutants, the meter's pace and the sampled rule, on a copy of the head; each against tests/features_actuation.py."""
import os
import re
import subprocess
import sys

R = sys.argv[1] + "/"
P = R + "custom_components/heatpump_optimizer/"
only = sys.argv[2:]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "afm.py")).read()
ns = {}
exec(src[src.index("D = "):src.index("for name, f, a, b in M:")], ns)
A, B = "arbiter_record.py", "pump_arbiter.py"
old = [m for m in ns["M"] if m[0] != "a run of any age is still the run"]
M = old + [
    ("a run of any age is still the run", A, "0.0 <= utc_elapsed_seconds(now, rec.seen) <= FEEDBACK_WINDOW.total_seconds()", "0.0 <= utc_elapsed_seconds(now, rec.seen) <= 1e9"),
    ("a return meter of five minutes is fast enough", A, "METER_GAP_UNREAD_S = 120.0, 300.0", "METER_GAP_UNREAD_S = 300.0, 300.0"),
    ("a flow meter of six minutes is fast enough", A, "METER_GAP_UNREAD_S = 120.0, 300.0", "METER_GAP_UNREAD_S = 120.0, 360.0"),
    ("a flow meter gets the return limit", A, "METER_GAP_FLOW_S if flow else METER_GAP_RETURN_S", "METER_GAP_RETURN_S"),
    ("a meter unread between its reports may take three minutes", A, "300.0, 60.0", "300.0, 180.0"),
    ("one long gap makes a meter slow", A, "gaps[-2] > limit", "gaps[-1] > limit"),
    ("a meter at the limit flips", A, "METER_TOO_SLOW, METER_FAST_AGAIN = 1.15, 1.05", "METER_TOO_SLOW, METER_FAST_AGAIN = 1.05, 1.05"),
    ("a slow meter never counts as fast again", A, "METER_FAST_AGAIN if was", "0.0 if was"),
    ("a value unchanged for an hour is an old reading on a report-on-change source", A, " if source_polls(hass, entity, state) else now", ""),
    ("a meter often unread keeps the loop", B, "    if held.meter.gone or (rec", "    if (rec"),
    ("the diagnostics do not name a meter often unread", B, '("power_meter_often_unread", not held.meter.gone)', '("power_meter_often_unread", True)'),
    ("a slow meter keeps the loop", A, "sampled = held.meter.late and not held.meter.gone", "sampled = False"),
    ("an unavailable meter gets the sampled rule", A, "sampled = held.meter.late and not held.meter.gone", "sampled = held.meter.late or held.meter.gone"),
    ("the sampled rule reads the controlled temperature", B, "sampled_run(held, now, base, _flow_inlet_c(inp), power,", "sampled_run(held, now, base, _controlled_c(inp), power,"),
    ("a run outlives a change of pace", A, "    if isinstance(held.feedback, SampledRun) is not sampled:\n        held.feedback = None\n", ""),
    ("the sampled rule moves twice as fast", A, "SAMPLED_RATE_K_PER_MIN = 0.2", "SAMPLED_RATE_K_PER_MIN = 0.4"),
    ("the sampled rule has no deadband", A, "SAMPLED_DEADBAND_SHARE = 0.1", "SAMPLED_DEADBAND_SHARE = 0.0"),
    ("a sampled run has no start hold", A, "    if utc_elapsed_seconds(now, rec.start) < FEEDBACK_START_HOLD.total_seconds():\n        rec.w_c, rec.sent_c = base, None\n        return None\n", ""),
    ("the sampled rule averages nothing", A, "    while utc_elapsed_seconds(now, rec.samples[0][0]) > FEEDBACK_WINDOW.total_seconds():", "    while len(rec.samples) > 1:"),
    ("a sampled run ends at its first stop", A, "(stopped and not _kept(rec, now))", "stopped"),
    ("a sampled run forgets the gap it stopped at", A, "    held.sampled_gap_k = gap if held.sampled_gap_k is None else min(held.sampled_gap_k, gap)\n", ""),
    ("the sampled rule is held under today's target", B, "live[0].cv_c, math.inf)", "live[0].cv_c, base)"),
    ("the sampled rule reads the loop's trim and rise", A, "        return 0.0, held.sampled_gap_k\n", "        return max(0.0, cv - rec.cv_c) + min(held.trim_k, 0.0), held.sampled_gap_k\n"),
    ("the sampled rule reads the loop's stop gap", A, "        return 0.0, held.sampled_gap_k\n", "        return 0.0, held.stop_gap_k\n"),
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
