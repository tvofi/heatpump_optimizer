import json, os, shutil, subprocess, sys, tempfile
HEAD = os.path.expanduser("~/wt-head")
F = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
P = "/tmp/plandata-rev4157.json"
M = [
 ("REVERT_DHW", "pastOfPlan(hist.dhw, rawDhw)", "hist.dhw"),
 ("REVERT_SPACE", "pastOfPlan(hist.space, spFc)", "hist.space"),
 ("REVERT_SOLAR", "pastOfPlan(hist.solar, solarFc)", "hist.solar"),
 ("FILTER_OFF", "for (const field of fields) if", "for (const field of HISTORY_FIELDS.map(([f]) => f)) if"),
 ("NULL_COUNTS", "planFc.some((p) => p[field] != null)", "planFc.some((p) => p[field] !== undefined)"),
 ("GUARD_DEL", "    if (DERIVE_ONLY_SUFFIXES.has(suffix)) return null;\n", ""),
 ("TANK_MEMBER", '  "_dhw_temperature",\n  "_dhw_setpoint_advisor"', '  "_dhw_setpoint_advisor"'),
 ("DHW_ADVISOR_MEMBER", '  "_dhw_setpoint_advisor",\n', ''),
 ("VALVE_MEMBER", '  "_valve_target_recommendation",\n]);', ']);'),
 ("WINDOW_LOOP_DEL", "    if (t < windowStart && now < t + PLAN_STEP_MS) windowStart = t;\n", ""),
 ("WINDOW_CMP_BOUND", "now < t + PLAN_STEP_MS", "now <= t + PLAN_STEP_MS"),
 ("WINDOW_LT_LE", "if (t < windowStart && now", "if (t <= windowStart && now"),
 ("WINDOW_STEP_HALF", "now < t + PLAN_STEP_MS", "now < t + PLAN_STEP_MS / 2"),
 ("PAST_NO_PARTIAL", "const q = { t: p.t, partial: p.partial, price_known: p.price_known };", "const q = { t: p.t, price_known: p.price_known };"),
 ("PAST_NO_PRICEKNOWN", "const q = { t: p.t, partial: p.partial, price_known: p.price_known };", "const q = { t: p.t, partial: p.partial };"),
 ("PAST_IN_UNCOND", "for (const field of fields) if (field in p) q[field] = p[field];", "for (const field of fields) q[field] = p[field];"),
 ("DHW_DISPLAY_PLAN", "pastOfPlan(hist.dhw, rawDhw)", "pastOfPlan(hist.dhw, dhwFc)"),
 ("SPACE_GATED_BY_DHW", "pastOfPlan(hist.space, spFc)", "pastOfPlan(hist.space, [...spFc, ...rawDhw])"),
 ("INERT", "const DERIVE_ONLY_SUFFIXES = new Set([", "// inert\nconst DERIVE_ONLY_SUFFIXES = new Set(["),
]
only = sys.argv[1:]
for name, a, b in M:
    if only and name not in only: continue
    d = tempfile.mkdtemp(prefix="mut-")
    subprocess.run(f"git -C {HEAD} archive HEAD | tar -x -C {d}", shell=True, check=True)
    src = open(os.path.join(d, F)).read()
    n = src.count(a)
    if n != 1:
        print(f"{name}: SITE count={n}, skipped", flush=True); shutil.rmtree(d); continue
    open(os.path.join(d, F), "w").write(src.replace(a, b))
    r = subprocess.run(["node", "tests/card.mjs", P], cwd=d, capture_output=True, text=True, timeout=600)
    fails = [l.strip() for l in r.stdout.splitlines() + r.stderr.splitlines() if l.startswith("  FAIL")]
    print(f"{name}: rc={r.returncode} fails={len(fails)} {'KILLED' if fails else 'SURVIVED'}", flush=True)
    for f in fails: print("    " + f, flush=True)
    shutil.rmtree(d)
