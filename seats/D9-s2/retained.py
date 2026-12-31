#!/usr/bin/env python3
"""D9.M1 retained_bytes: the entry's retained bytes per coordinator cycle, as a slope.

Metric: least-squares slope (bytes/cycle) of (a) deep sys.getsizeof over every coordinator attribute,
entity and package module container, and (b) tracemalloc current bytes, sampled once a simulated day at
the same time of day, after --warm cycles, driving coordinator:HeatPumpOptimizerCoordinator._async_update_data
through the real async_setup_entry; plus each d9-collections row's own bytes at the warm and last sample,
the length of _accuracy.samples (accuracy:AccuracyTracker), and, under --rss, ru_maxrss growth.
Budget: B4 of dev/governance/dimensions/criteria/D9-criteria.md, 199 B/cycle.

    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/retained.py --arm owner --cycles 3000
    ... --leak 2048        perturbation: 2 KiB held per cycle; both slopes rise by about 2 KiB
    ... --history 96       perturbation: AccuracyTracker's cap; the _accuracy plateau falls
    ... --skip-days 29     one simulated day a month, so 1728 cycles pass 36 months (ledger, receipts)
    ... --rss              ru_maxrss instead of tracemalloc (a process of its own)
Expected: REPORT.md's table, +-20 B/cycle for the slopes, exact for lengths.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; cloud seat, 4 vCPU Linux, Python 3.14.
Key: the bytes the live objects hold, never a declared cap.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # pins the threads before numpy
import argparse, asyncio, gc, resource, subprocess, time, tracemalloc
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--arm", choices=sorted(rig.FIXTURES), default="synthetic")
ap.add_argument("--cycles", type=int, default=3000)
ap.add_argument("--warm", type=int, default=200)
ap.add_argument("--leak", type=int, default=0)
ap.add_argument("--history", type=int, default=0)
ap.add_argument("--interval", type=int, default=0, help="optimization_interval, minutes (0: the fixture's own)")
ap.add_argument("--skip-days", type=int, default=0, help="days jumped after each simulated day, to reach the monthly caps")
ap.add_argument("--stress", action="store_true", help="input drop-outs, failing solves, state events between cycles")
ap.add_argument("--rss", action="store_true")
ap.add_argument("--top", type=int, default=14)
a = ap.parse_args()


def slope(xs, ys):
    return float(np.polyfit(xs, ys, 1)[0]) if len(xs) > 2 else float("nan")


async def main():
    p0, th0 = time.process_time(), time.thread_time()
    r = rig.Rig(a.arm, overrides={"optimization_interval": a.interval} if a.interval else None, stress=a.stress)
    c = await r.setup()
    if a.history:
        from collections import deque
        c._accuracy.samples = deque(c._accuracy.samples, maxlen=a.history)
    per_day = int(rig.DAY / r.step)
    held, now, xs, cen, trc, rss, acc, keys, snap = [], [], [], [], [], [], [], {}, None
    tab = np.zeros((a.cycles // per_day + 1, 600))  # allocated once: the harness's own log must not read as growth
    flt = [tracemalloc.Filter(True, "*/heatpump_optimizer/*")]
    for n in range(1, a.cycles + 1):
        await r.cycle()
        if a.skip_days and n % per_day == 0:
            r.t += a.skip_days * rig.DAY
        if a.leak:
            c._d9_leak = held
            held.append(bytes(a.leak))
        if n == per_day + 1 and not a.rss:
            tracemalloc.start()
        if n % per_day == 0 and n > per_day:
            # --rss: the walk's own visited set would set the high-water mark, so it runs at both ends only
            t = rig.census(r) if not a.rss or n > a.cycles - per_day else {}
            xs.append(n); cen.append(sum(t.values())); acc.append(len(c._accuracy.samples))
            for k, v in t.items():
                tab[len(xs) - 1, keys.setdefault(k, len(keys))] = v
            del t
            now.append(int(open("/proc/self/statm").read().split()[1]) * 4096)
            trc.append(tracemalloc.get_traced_memory()[0] if tracemalloc.is_tracing() else 0)
            rss.append(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024)
            if snap is None and n >= a.warm and not a.rss:
                snap = tracemalloc.take_snapshot().filter_traces(flt)
            print(f"# n={n} census={cen[-1]} traced={trc[-1]} now={now[-1]} rss={rss[-1]} acc={acc[-1]} errors={len(r.errors)}", flush=True)
    w = next(i for i, x in enumerate(xs) if x >= a.warm)
    tables = [{k: int(tab[i, j]) for k, j in keys.items()} for i in range(len(xs))]
    half = max(w, len(xs) // 2)
    P = f"RESULT {a.arm}{f'_skip{a.skip_days}' if a.skip_days else ''}{'_rss' if a.rss else ''}{'_stress' if a.stress else ''}{f'_leak{a.leak}' if a.leak else ''}{f'_history{a.history}' if a.history else ''}_"
    print(P + f"cycles={r.n} count"); print(P + f"errors={len(r.errors)} count"); print(r.errors[:2])
    print(P + f"state_events_delivered={r.events} count")
    if a.rss:
        for nm, ys in (("ru_maxrss", rss), ("rss_now", now)):
            print(P + f"{nm}_slope={slope(xs[w:-1], ys[w:-1]):.1f} B/cycle")
            print(P + f"{nm}_slope_last_half={slope(xs[half:-1], ys[half:-1]):.1f} B/cycle")
        print(P + f"ru_maxrss={rss[-2] / 2**20:.1f} MiB")
        print(P + f"deep_last={cen[-1]} B")
        rig.epilogue(p0, th0)
        return
    print(P + f"deep_slope={slope(xs[w:], cen[w:]):.1f} B/cycle")
    print(P + f"deep_slope_last_half={slope(xs[half:], cen[half:]):.1f} B/cycle")
    print(P + f"traced_slope={slope(xs[w:], trc[w:]):.1f} B/cycle")
    print(P + f"traced_slope_last_half={slope(xs[half:], trc[half:]):.1f} B/cycle")
    print(P + f"accuracy_samples_last={acc[-1]} count")
    full = next((x for x, y in zip(xs, acc) if y == acc[-1]), None)
    print(P + f"accuracy_plateau_first_seen_at={full} cycle")
    names = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d9-collections"],
                           capture_output=True, text=True, check=True).stdout.split("\n")
    for line in filter(None, names):
        k = "coordinator." + line.split()[0].split(".")[1]
        print(P + f"collection[{k[12:]}]={tables[w].get(k, -1)}->{tables[-1].get(k, -1)} B")
    grow = {k: (slope(xs[w:], [t.get(k, 0) for t in tables[w:]]), slope(xs[half:], [t.get(k, 0) for t in tables[half:]]),
                tables[-1][k]) for k in tables[-1]}
    for k, v in sorted(grow.items(), key=lambda kv: -abs(kv[1][0]))[:a.top]:
        print(f"  grow {k}: {v[0]:.1f} B/cycle, last half {v[1]:.1f}, last {v[2]} B")
    if snap is not None:
        for s in tracemalloc.take_snapshot().filter_traces(flt).compare_to(snap, "lineno")[:a.top]:
            print(f"  traced {s.traceback[0].filename.split('heatpump_optimizer/')[-1]}:{s.traceback[0].lineno} {s.size_diff:+d} B {s.count_diff:+d}")
    rig.epilogue(p0, th0)

asyncio.run(main())
