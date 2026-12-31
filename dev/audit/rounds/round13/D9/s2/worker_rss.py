#!/usr/bin/env python3
"""D9.M1 retained_bytes, the solving process: resident bytes of the real worker over many solves.

Metric: VmRSS slope (B/solve, after --warm solves) and VmHWM (its ru_maxrss) of the child that
coordinator:_ensure_worker spawns, while the coordinator's own cycles submit every solve to it through
coordinator:_await_optimize, unpatched. Budget: B4 (199 B per cycle) for the slope, B5 (128 MB) for VmHWM.

    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/worker_rss.py --arm synthetic --cycles 600
    ... --leak 65536   perturbation: process_worker's child keeps 64 KiB per solve (a sitecustomize hook)
Expected: REPORT.md's table; provisional (an RSS number). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig
import argparse, asyncio, tempfile, time
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--arm", choices=sorted(rig.FIXTURES), default="synthetic")
ap.add_argument("--cycles", type=int, default=600)
ap.add_argument("--warm", type=int, default=200)
ap.add_argument("--leak", type=int, default=0)
a = ap.parse_args()


def vm(pid):
    d = dict(x.split(":", 1) for x in open(f"/proc/{pid}/status") if x.startswith("Vm"))
    return int(d["VmRSS"].split()[0]) * 1024, int(d["VmHWM"].split()[0]) * 1024


async def main():
    p0, th0 = time.process_time(), time.thread_time()
    if a.leak:
        tmp = tempfile.mkdtemp(prefix="d9s2-")
        open(os.path.join(tmp, "sitecustomize.py"), "w").write(
            "import atexit, sys\n"
            "def _hook(frame, event, arg):\n"
            "    if event == 'call' and frame.f_code.co_name == 'optimize_in_process':\n"
            f"        _held.append(b'x' * {a.leak})\n"
            "_held = []\nsys.setprofile(_hook)\n")
        os.environ["PYTHONPATH"] = tmp + os.pathsep + os.environ.get("PYTHONPATH", "")
    r = rig.Rig(a.arm, worker=True)
    await r.setup()
    pids, xs, ys, hw = set(), [], [], 0
    for n in range(1, a.cycles + 1):
        await r.cycle()
        w = rig.cm._ensure_worker()
        pids.add(w.pid)
        rss, hwm = vm(w.pid)
        hw = max(hw, hwm)
        if n > a.warm:
            xs.append(n); ys.append(rss)
        if n % 100 == 0:
            print(f"# n={n} rss={rss} hwm={hwm} pids={len(pids)}", flush=True)
    P = f"RESULT worker_{a.arm}{'_leak' if a.leak else ''}_"
    print(P + f"solves={a.cycles} count"); print(P + f"errors={len(r.errors)} count", r.errors[:1])
    print(P + f"fallbacks={len(rig.cm._WORKER_FALLBACK_CAUSES)} count"); print(P + f"processes={len(pids)} count")
    print(P + f"rss_slope={np.polyfit(xs, ys, 1)[0]:.0f} B/solve")
    half = len(xs) // 2
    print(P + f"rss_slope_last_half={np.polyfit(xs[half:], ys[half:], 1)[0]:.0f} B/solve")
    print(P + f"vm_hwm={hw / 2**20:.1f} MiB")
    rig.epilogue(p0, th0)
    w.terminate() if hasattr(w, "terminate") else None

asyncio.run(main())
