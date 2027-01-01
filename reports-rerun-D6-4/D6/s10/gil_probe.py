#!/usr/bin/env python3
"""Does a solve inside Home Assistant's own interpreter make the event loop late? (fi.json#08ebfecd0e)

Metric: worst lateness in ms of a 5 ms asyncio tick while HeatPumpOptimizer.optimize runs in an executor thread; the
null control is the same loop beside an idle thread. Instrumented: optimizer:HeatPumpOptimizer.optimize. RUN from the root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/gil_probe.py [--perturb]
Perturbation --perturb: the solve runs in a separate process, as the normal path does: the lateness must fall.
Expected: solve > 10x idle; timing, so provisional. Machine: 4-core linux x86_64 cloud container. Baseline 9b111749abb5.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probelib  # noqa: F401  (thread pins, paths)
import asyncio, concurrent.futures as cf, importlib.util, multiprocessing as mp, time


def solve_once():
    global S
    if "S" not in globals():
        sp = importlib.util.spec_from_file_location("s10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "probes/s10.py"))
        S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
    t = time.perf_counter(); S.solve(S.PR.house()); return time.perf_counter() - t


async def late(pool, fn):
    loop = asyncio.get_running_loop(); f = loop.run_in_executor(pool, fn); worst = []; n = 0
    while not f.done():
        t = loop.time(); await asyncio.sleep(0.005); worst.append((loop.time() - t - 0.005) * 1e3)
    await f; worst.sort(); return worst[-1], worst[int(len(worst) * .99)], sum(w > 50 for w in worst), len(worst), f.result()


if __name__ == "__main__":
    solve_once()   # imports and caches are not the measurement
    pool = cf.ProcessPoolExecutor(1, mp.get_context("spawn")) if "--perturb" in sys.argv else cf.ThreadPoolExecutor(1)
    if "--perturb" in sys.argv: pool.submit(solve_once).result()
    for k in range(3):
        a = asyncio.run(late(pool, solve_once)); print("solve max=%.1f p99=%.1f over50=%d ticks=%d s=%.2f" % a, flush=True)
        b = asyncio.run(late(cf.ThreadPoolExecutor(1), lambda: time.sleep(a[4]))); print("idle  max=%.1f p99=%.1f over50=%d ticks=%d" % b[:4], flush=True)
    print(f"RESULT worst_tick_lateness_ms={a[0]:.1f} ms"); print(f"RESULT null_idle_ms={b[0]:.1f} ms")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
