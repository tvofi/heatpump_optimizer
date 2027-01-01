#!/usr/bin/env python3
"""Metric: checks the script's own Results completed, per HeatPumpOptimizer.optimize call in its process.

Hooks optimizer:HeatPumpOptimizer.optimize (count and inclusive wall) and harness.Results.check.
Solves a script makes in a subprocess are not counted; `child_cpu` shows how much ran there.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/m5_cost.py tests/features_cycle.py OUT
Expected: solve and check counts exact; wall, CPU and share provisional.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.  Machine: 4-core cloud container.
Perturbation: `--null` leaves the optimizer unhooked: solves=0, checks unchanged.
"""
import json
import os
import pathlib
import resource
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import forkdrive  # noqa: E402  (pins the BLAS threads before numpy)

if __name__ == "__main__":
    os.chdir(forkdrive.ROOT)
    script, out = sys.argv[1], pathlib.Path(sys.argv[2]).resolve()
    rig = forkdrive.Rig(script)
    seen = {"n": 0, "wall": 0.0, "last": -1, "blocks": 0}
    if "--null" not in sys.argv:
        # Scripts import the package under more than one name, so the code object is watched, not a module.
        mon, home = sys.monitoring, os.sep + os.path.join("heatpump_optimizer", "optimizer.py")
        mon.use_tool_id(3, "m5")
        stack = []

        def ours(code):
            return code.co_qualname == "HeatPumpOptimizer.optimize" and code.co_filename.endswith(home)

        def enter(code, _offset):
            if not ours(code):
                return mon.DISABLE
            seen["n"] += 1
            if rig.done() != seen["last"]:
                seen["last"] = rig.done()
                seen["blocks"] += 1
            stack.append(time.monotonic())

        def leave(code, _offset, _value):
            if not ours(code):
                return mon.DISABLE
            if stack:
                seen["wall"] += time.monotonic() - stack.pop()

        mon.register_callback(3, mon.events.PY_START, enter)
        mon.register_callback(3, mon.events.PY_RETURN, leave)
        mon.set_events(3, mon.events.PY_START | mon.events.PY_RETURN)
    began, cpu, thread = time.monotonic(), time.process_time(), time.thread_time()
    rc = rig.run()
    wall = time.monotonic() - began
    kids = resource.getrusage(resource.RUSAGE_CHILDREN)
    own = time.process_time() - cpu
    doc = dict(script=script, rc=rc if isinstance(rc, int) else "EXC", checks=rig.done(), solves=seen["n"],
               solve_blocks=seen["blocks"], solve_wall=round(seen["wall"], 1), wall=round(wall, 1),
               cpu=round(own, 1), child_cpu=round(kids.ru_utime + kids.ru_stime, 1),
               thread_factor=round(own / max(time.thread_time() - thread, 1e-9), 3), load1=os.getloadavg()[0])
    if "--null" not in sys.argv:
        with (out / "m5.jsonl").open("a") as fh:
            fh.write(json.dumps(doc) + "\n")
    sys.__stdout__.write("RESULT m5 " + json.dumps(doc) + "\n")
    sys.stdout.flush()
    os._exit(0)
