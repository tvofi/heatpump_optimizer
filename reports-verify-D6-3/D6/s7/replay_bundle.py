#!/usr/bin/env python3
"""Does D15.md's timeline-replay step run on the synthetic bundle its null control names? (seat D6-s7, part 2)

Metric: number of D15.md's per-bundle commands that end in a traceback on dbg_bundle_gen.py's bundle.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/replay_bundle.py [--fix]
Expected: crashed=3 of 5, exact; with --fix crashed=0.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   Machine: linux x86_64 container, 4 CPUs
Hooks: tools/replay/debug_replay.py:enable_store_loads (its async_create_task returns None after
       asyncio.run) and custom_components/heatpump_optimizer/entry_tasks.py:EntryTasks.spawn (adds a callback to it).
Perturbation: --fix makes that double return tests/harness.py:EndedTask, in memory: crashed 3 -> 0.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

SHIM = """
import sys, runpy
sys.path[:0] = ['tools/replay', 'tests', 'tests/hastub', 'custom_components']
import debug_replay as d, harness
if {fix}:
    real = d.enable_store_loads
    def enable():
        original = real(); double = harness.FakeHass.async_create_task
        harness.FakeHass.async_create_task = lambda self, coro, **k: double(self, coro) or harness.EndedTask()
        return original
    d.enable_store_loads = enable
sys.argv = ['debug_replay.py'] + {args!r}
raise SystemExit(d.main())
"""
fix = "--fix" in sys.argv
py = sys.executable
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([py, "tools/replay/dbg_bundle_gen.py", "--out", tmp], check=True, capture_output=True)
    b = os.path.join(tmp, "bundle.json")
    end = datetime.fromisoformat(json.load(open(b))["replay"]["window"]["end"])
    win = ["--start", (end - timedelta(hours=12)).isoformat(), "--end", end.isoformat()]
    replay = lambda *a: [py, "-c", SHIM.format(fix=fix, args=["--bundle", b, *a])]
    cmds = {"M3 debug_ingest.py --bundle": [py, "tools/replay/debug_ingest.py", "--bundle", b],
            "M5 debug_replay.py --bundle": replay(*(win if fix else [])),
            "M8 debug_replay.py --bundle --start --end, 12 h window": replay(*win),
            "M5 debug_replay.py --bundle --trace, 12 h window": replay("--trace", *win),
            "M9 regret_oracle.py installs --bundle": [py, "tools/audit/regret_oracle.py", "installs", "--bundle", f"install-1={b}"]}
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda c: subprocess.run(c, capture_output=True, text=True), cmds.values()))
crashed = 0
for name, q in zip(cmds, res):
    last = (q.stdout + q.stderr).strip().splitlines()[-1]
    bad = "Traceback (most recent call last)" in q.stderr
    crashed += bad
    print(f"{'CRASH' if bad else 'runs'}\trc={q.returncode}\t{name}\t{last[:150]}")
print(f"RESULT crashed={crashed} commands\nRESULT commands={len(cmds)} commands")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")), "0"))
