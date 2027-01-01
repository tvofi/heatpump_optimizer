#!/usr/bin/env python3
"""Run tests/features.py once and record every check it executes and every line it reaches.

Metric: count of executed tests/harness.py:Results.check calls whose condition held, by call line.
Command (from the export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s7/suite_trace.py
Writes $TMPDIR/d5s7/checks.jsonl and lines.json, which ledger.py reads (`--out DIR` moves them).
Expected: checks_failed=0 (exact). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container.
Instrumented symbol: tests/harness.py:Results.check. Perturbation: `--perturb` makes
custom_components/heatpump_optimizer/plan_slots.py:plan_slots return no slots in memory; checks_failed goes up.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import json, runpy, sys, tempfile, time
from pathlib import Path

args = sys.argv[1:]
root = Path.cwd()
out = Path(args[args.index("--out") + 1]) if "--out" in args else Path(tempfile.gettempdir()) / "d5s7"
out.mkdir(parents=True, exist_ok=True)
target = str(root / "tests/features.py")
sys.path.insert(0, str(root / "tests"))
import harness  # noqa: E402

log = (out / "checks.jsonl").open("w")
count = {"run": 0, "failed": 0}
inner = harness.Results.check


def check(self, name, condition, detail=""):
    f = sys._getframe(1)
    while f and f.f_code.co_filename != target:
        f = f.f_back
    count["run"] += 1
    count["failed"] += not condition
    log.write(json.dumps({"line": f.f_lineno if f else 0, "name": str(name), "ok": bool(condition),
                          "detail": "" if condition else str(detail)[:400]}) + "\n")
    log.flush()
    return inner(self, name, condition, detail)


harness.Results.check = check
if "--perturb" in args:
    from heatpump_optimizer import plan_slots as _ps
    _ps.plan_slots = lambda *a, **k: []

mon, lines = sys.monitoring, set()
mon.use_tool_id(mon.COVERAGE_ID, "d5s7")


def on_line(code, line):
    if code.co_filename == target:
        lines.add(line)
    return mon.DISABLE


mon.register_callback(mon.COVERAGE_ID, mon.events.LINE, on_line)
mon.set_events(mon.COVERAGE_ID, mon.events.LINE)
t0, c0, h0 = time.time(), time.process_time(), time.thread_time()
sys.argv = [target]
code = 0
try:
    runpy.run_path(target, run_name="__main__")
except SystemExit as e:
    code = e.code or 0
except Exception as e:  # the suite stopped early: report what ran
    code = f"stopped_by_{type(e).__name__}"
finally:
    (out / "lines.json").write_text(json.dumps(sorted(lines)))
swap = next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")), "n/a")
print(f"RESULT checks_run={count['run']} checks")
print(f"RESULT checks_failed={count['failed']} checks")
print(f"RESULT lines_reached={len(lines)} lines")
print(f"RESULT exit_code={code}")
print(f"RESULT wall_s={time.time() - t0:.0f} s (provisional)")
print(f"RESULT thread_factor={(time.process_time() - c0) / max(time.thread_time() - h0, 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print(f"RESULT swapins={swap}")
sys.stdout.flush()
