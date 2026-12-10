"""Reviewer's mutant driver for #4200 delta (not the finder's harness)."""
import subprocess, sys, os
WT = sys.argv[1]
P = os.path.join(WT, "custom_components/heatpump_optimizer/sysid.py")
PRED = "abs(last.when - start) * 2 <= end - start:"
CALL = 'kwargs.pop("interval_start", None), kwargs.get("now"))'
M = {
 "END_NONE": (CALL, 'kwargs.pop("interval_start", None), None)'),
 "NO_END_CHECK": ("start is not None and end is not None and end > start", "start is not None and end > start"),
 "NO_END_GT": ("end is not None and end > start and", "end is not None and"),
 "FACTOR_1": (PRED, "abs(last.when - start) <= end - start:"),
 "LT": (PRED, "abs(last.when - start) * 2 < end - start:"),
 "NO_ABS": (PRED, "(last.when - start) * 2 <= end - start:"),
 "FIXED_WINDOW": (PRED, "abs((last.when - start).total_seconds()) <= CYCLE_HOURS * 1800.0:"),
 "GUARD_OFF": (PRED, "True:"),
}
src = open(P).read()
def run():
    r = subprocess.run([sys.executable, "tests/features_model.py"], cwd=WT, capture_output=True, text=True,
                       env={**os.environ, "PYTHONPATH": "tests/hastub"})
    fails = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith("FAIL") or "Error" in l]
    return r.returncode, fails
rc, f = run(); print(f"BASELINE rc={rc} fails={len(f)}", flush=True)
try:
    for k, (a, b) in M.items():
        assert src.count(a) == 1, (k, src.count(a))
        open(P, "w").write(src.replace(a, b))
        rc, f = run()
        print(f"{k}: {'KILLED' if rc else 'SURVIVED'} rc={rc} first={f[0][:200] if f else ''}", flush=True)
finally:
    open(P, "w").write(src)
