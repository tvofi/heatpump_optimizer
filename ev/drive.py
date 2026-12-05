"""Reviewer's own mutants for #4104 at 3015b840: apply one, run the scripts, restore."""
import subprocess, sys, os, pathlib
WT = pathlib.Path(sys.argv[1]); CC = WT / "custom_components/heatpump_optimizer"
M = [
 ("mp_overlap_next_start", "manual_plan.py", "end=prev_end.isoformat(), next_start=next_start.isoformat(),", "end=prev_end.isoformat(), next_start=prev_start.isoformat(),"),
 ("dhw_empty_range_reason", "dhw_schedule.py", 'reason="empty_range",', 'reason="invalid_range",'),
 ("dhw_selector_token_blank", "dhw_schedule.py", "token=pending_selector,", 'token="",'),
 ("mp_beyond_window_first_slot", "manual_plan.py", "reason=\"slot_beyond_window\", start=_slots[-1][0].isoformat(),", "reason=\"slot_beyond_window\", start=_slots[0][0].isoformat(),"),
 ("mp_nonstr_value_blank", "manual_plan.py", 'reason="invalid_datetime", value=str(value),', 'reason="invalid_datetime", value="",'),
 ("svc_no_prices_as_no_plan", "services.py", 'translation_key="simulate_plan_no_prices",', 'translation_key="simulate_plan_no_plan",'),
 ("dhw_invalid_range_token_msg", "dhw_schedule.py", 'reason="invalid_range",\n            token=chunk,', 'reason="invalid_range",\n            token=f"Invalid window \'{chunk}\'",'),
 ("null_comment", "services.py", "    error = answer[\"error\"]\n", "    error = answer[\"error\"]  # null\n"),
]
SCRIPTS = ["tests/features_surface.py", "tests/manual_plan.py", "tests/features_actuation.py"]
env = dict(os.environ, PYTHONPATH="tests/hastub")
for name, f, old, new in M:
    p = CC / f; src = p.read_text()
    n = src.count(old)
    if n != 1:
        print(f"MUTANT {name}: SKIP old text found {n} times", flush=True); continue
    p.write_text(src.replace(old, new))
    try:
        res = []
        for s in SCRIPTS:
            r = subprocess.run([sys.executable, s], cwd=WT, env=env, capture_output=True, text=True, timeout=1500)
            fails = [l for l in (r.stdout + r.stderr).splitlines() if l.lstrip().startswith("FAIL") or "Error" in l][:3]
            res.append((s, r.returncode, fails))
        killed = any(rc != 0 for _, rc, _ in res)
        print(f"MUTANT {name}: {'KILLED' if killed else 'SURVIVED'}", flush=True)
        for s, rc, fl in res:
            print(f"  {s} rc={rc}", flush=True)
            for l in fl: print("    " + l[:300], flush=True)
    finally:
        p.write_text(src)
print("DIFF-CLEAN", subprocess.run(["git", "status", "--porcelain"], cwd=WT, capture_output=True, text=True).stdout == "")
