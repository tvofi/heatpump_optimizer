#!/usr/bin/env python3
"""D9 M2: can tests/stress.py's memory checks see a per-solve retained leak?

Metric (one line): retained bytes per solve = least-squares slope of
tracemalloc's traced *current* (after gc.collect()) over successive
stress.build_case() solves in ONE long-lived interpreter, after B4's 200
warm-up solves; compared with what the gate's own memory probe
(`stress.py --memory-probe`, launched by stress._run_memory_probe) reads for
the same scenario with the same leak injected inside the probe process.

Instrumented symbol: heatpump_optimizer.optimizer:HeatPumpOptimizer.optimize
(wrapped in memory; no file is edited).  Count key: optimize() entries and
optimizer._multi_start_minimize entries seen by the wrapper in each process.

Perturbation: the wrapper appends bytes(LEAK) to a module-level list on
optimizer.py per optimize() call (LEAK = 2048 B, ~10x B4's 199 B/cycle,
~108 MB over 52,560 cycles).  Expected: in-process slope rises by
~2,050-2,090 B/solve over the null arm (bytes(2048) is 2,081 B plus a list
slot); the gate probe's traced_peak_mb moves by <=0.01 MiB (its rounding)
and no memory verdict changes; every probe process runs optimize() once.
The null arm's own slope is saturating (first 60 solves after warm-up read
several hundred B/solve, later windows less): quoted per window, provisional
against B4 until a deeper warm-up settles it.  Positive
control: LEAK = 1 MiB, which the probe's traced arm must see.  Null control:
the same wrapper with LEAK = 0.

Also run (context for the same question): tests/cycle_lane.py's
retained_b_per_cycle channel with the same leak, as shipped (its traced pass
replays recorded solves) and with the replay off (null_noreplay control).

Command (from the repository root):
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub \
      python3 /home/user/d9/mem/retain.py
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.  Machine: cloud seat,
4 vCPU Linux.  Bytes are final; RSS readings are provisional (load1 quoted).
Writes only under a tempfile.mkdtemp() root.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import array  # noqa: E402
import gc  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
import tracemalloc  # noqa: E402

ROOT = os.getcwd()
SCENARIO = "summer/1z/space"      # cheapest recorded row (ratio 1.33), dhw=False
WARMUP_UNTRACED = 200             # B4: slope after 200 warm-up cycles
WARMUP_TRACED = 10
MEASURED = 240                    # windows: first 60 (B4 literal) and last 60
B4_WINDOW = 60
LEAK_B = 2048
POS_B = 1024 * 1024
PROBE_DRAWS = 3
CYCLE_LABEL = "winter/1z/space"
B4 = 199
CYCLES_PER_YEAR = 52560

HOOK = r'''
import atexit, json, os
_leak = int(os.environ.get("HPO_D9_LEAK_BYTES", "0"))
_out = os.environ.get("HPO_D9_COUNT_FILE")
from heatpump_optimizer import optimizer as _om
_om._D9_LEAK = []
_counts = {"optimize": 0, "msm": 0}
_orig = _om.HeatPumpOptimizer.optimize
_orig_msm = _om._multi_start_minimize
def _wrapped(self, *a, **k):
    _counts["optimize"] += 1
    if _leak:
        _om._D9_LEAK.append(bytes(_leak))
    return _orig(self, *a, **k)
def _msm(*a, **k):
    _counts["msm"] += 1
    return _orig_msm(*a, **k)
_om.HeatPumpOptimizer.optimize = _wrapped
_om._multi_start_minimize = _msm
if _out:
    def _dump():
        with open(_out, "a") as fh:
            fh.write(json.dumps(_counts) + "\n")
    atexit.register(_dump)
'''


def _import_stress():
    argv = sys.argv
    sys.argv = [argv[0]]
    for part in ("custom_components", os.path.join("tests", "hastub"), "tests"):
        p = os.path.join(ROOT, part)
        if p not in sys.path:
            sys.path.insert(0, p)
    import stress  # noqa: F401
    sys.argv = argv
    return stress


def _install_hook(leak: int, count_file: str | None = None):
    os.environ["HPO_D9_LEAK_BYTES"] = str(leak)
    if count_file:
        os.environ["HPO_D9_COUNT_FILE"] = count_file
    ns: dict = {}
    exec(HOOK, ns)
    return ns["_counts"]


def _slope(ys):
    n = len(ys)
    xs = range(n)
    mx = (n - 1) / 2.0
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den


# --------------------------------------------------------------------------
# child: in-process retained slope
# --------------------------------------------------------------------------
def child_slope(arm: str) -> None:
    stress = _import_stress()
    counts = None
    if arm != "bare":
        counts = _install_hook(LEAK_B if arm == "leak" else 0)
    combo = next(c for c in stress.sweep_combinations() if c["label"] == SCENARIO)
    spec = {k: v for k, v in combo.items() if k != "label"}
    for _ in range(WARMUP_UNTRACED):
        r = stress.build_case(**spec)
        del r
    gc.collect()
    tracemalloc.start()
    # Preallocated C array: storing a reading allocates no Python object,
    # so the harness's own record does not count as retained growth.
    cur = array.array("q", [0] * MEASURED)
    for i in range(WARMUP_TRACED + MEASURED):
        r = stress.build_case(**spec)
        del r
        gc.collect()
        if i >= WARMUP_TRACED:
            cur[i - WARMUP_TRACED] = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    cur = list(cur)
    print(json.dumps({
        "slope": _slope(cur[:B4_WINDOW]), "slope_late": _slope(cur[-B4_WINDOW:]),
        "slope_all": _slope(cur), "first": cur[0], "last": cur[-1],
        "growth": cur[-1] - cur[0], "n": len(cur),
        "optimize_calls": counts["optimize"] if counts else None,
        "msm_calls": counts["msm"] if counts else None,
    }))


# --------------------------------------------------------------------------
# child: tests/cycle_lane.py retained_b_per_cycle with the leak
# --------------------------------------------------------------------------
def child_cycle(arm: str) -> None:
    _import_stress()
    argv = sys.argv
    sys.argv = [argv[0]]
    import cycle_lane
    sys.argv = argv
    counts = _install_hook(0 if arm.startswith("null") else LEAK_B)
    if arm.endswith("_noreplay"):
        # What the lane's memory pass would read if it ran the real solve
        # instead of replaying the counting pass's recorded results.
        from homeassistant.util import dt as dt_util
        with cycle_lane.instrument("clean"):
            dt_util.freeze(cycle_lane.FROZEN_NOW)
            try:
                before = counts["optimize"]
                out = cycle_lane._measure(CYCLE_LABEL, True)
                traced_calls = counts["optimize"] - before
            finally:
                dt_util.freeze(None)
        out["optimize_calls_traced_pass"] = traced_calls
    else:
        with cycle_lane.instrument("clean"):
            cycle_lane._C["record"], cycle_lane._C["replay"] = [], None
            out = cycle_lane.measure(CYCLE_LABEL, False)
            counting_calls = counts["optimize"]
            cycle_lane._C["replay"] = cycle_lane._C["record"]
            try:
                out["retained_b_per_cycle"] = cycle_lane.measure(
                    CYCLE_LABEL, True)["retained_b_per_cycle"]
            finally:
                cycle_lane._C["replay"] = None
            out["optimize_calls_counting_pass"] = counting_calls
            out["optimize_calls_traced_pass"] = counts["optimize"] - counting_calls
    budgets = json.load(open(cycle_lane.BUDGETS))
    rec = budgets[CYCLE_LABEL]["retained_b_per_cycle"]
    lim, ok = cycle_lane.limit_and_ok("retained_b_per_cycle",
                                      out["retained_b_per_cycle"], rec)
    out.update({"record": rec, "limit": lim, "ok": ok})
    print(json.dumps(out))


def _run_child(args):
    p = subprocess.run([sys.executable, os.path.abspath(__file__)] + args,
                       capture_output=True, text=True, env=os.environ, cwd=ROOT)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        raise RuntimeError(f"child {args} failed: {(p.stderr or p.stdout)[-1500:]}")


# --------------------------------------------------------------------------
# parent
# --------------------------------------------------------------------------
def main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    stress = _import_stress()
    print(f"# scenario {SCENARIO}; leak {LEAK_B} B/optimize(); positive control {POS_B} B")

    # 1+2: in-process slope, three arms, each in its own fresh interpreter.
    slopes = {}
    for arm in ("bare", "null", "leak"):
        slopes[arm] = _run_child(["--slope", arm])
        s = slopes[arm]
        print(f"RESULT slope_{arm}_bytes_per_solve={s['slope']:.1f} bytes "
              f"(solves 1-{B4_WINDOW} after {WARMUP_UNTRACED}+{WARMUP_TRACED} warm-up)")
        print(f"RESULT slope_{arm}_late_bytes_per_solve={s['slope_late']:.1f} bytes "
              f"(solves {MEASURED - B4_WINDOW + 1}-{MEASURED}); all {MEASURED}: "
              f"{s['slope_all']:.1f} B/solve, traced current {s['first']}->{s['last']}")
        if s["optimize_calls"] is not None:
            print(f"RESULT slope_{arm}_optimize_calls={s['optimize_calls']} count "
                  f"(msm entries {s['msm_calls']})")
    for key in ("slope", "slope_late"):
        for arm in ("bare", "null", "leak"):
            yr = slopes[arm][key] * CYCLES_PER_YEAR / (1024 * 1024)
            verdict = "over" if slopes[arm][key] > B4 else "under"
            print(f"RESULT B4_{key}_{arm}_year_MiB={yr:.2f} MiB (x {CYCLES_PER_YEAR}; "
                  f"B4 {B4} B/cycle = 10 MiB/yr) {verdict}")
        print(f"RESULT {key}_delta_leak_minus_null="
              f"{slopes['leak'][key] - slopes['null'][key]:.1f} bytes")

    # 3: the gate's own probe, the leak injected inside the probe process.
    table = stress.load_budget_table()
    row = table[SCENARIO]
    rec_attrib, rec_traced, rec_rss = (float(row["rss_attrib_mb"]),
                                       float(row["traced_peak_mb"]),
                                       float(row["rss_peak_mb"]))
    thr_rss = stress.rss_attrib_fail_threshold(rec_attrib)
    thr_tr = stress.traced_fail_threshold(rec_traced)
    print(f"RESULT probe_record_{SCENARIO}=rss_attrib {rec_attrib} / traced {rec_traced} / "
          f"rss_peak {rec_rss} MiB; fail thresholds rss_attrib>{thr_rss:.3f} traced>{thr_tr:.3f} MiB")
    combo = next(c for c in stress.sweep_combinations() if c["label"] == SCENARIO)
    spec = {k: v for k, v in combo.items() if k != "label"}
    tmp = tempfile.mkdtemp(prefix="d9mem-")
    hookdir = os.path.join(tmp, "hook")
    os.makedirs(hookdir)
    with open(os.path.join(hookdir, "sitecustomize.py"), "w") as fh:
        fh.write(HOOK)
    base_env = stress._memory_probe_env()
    traced_clean = {}
    try:
        for arm, leak in (("gate", None), ("null", 0), ("leak2k", LEAK_B), ("pos1m", POS_B)):
            env = dict(base_env)
            cf = os.path.join(tmp, f"counts-{arm}.jsonl")
            if leak is not None:
                env["PYTHONPATH"] = hookdir + os.pathsep + env["PYTHONPATH"]
                env["HPO_D9_LEAK_BYTES"] = str(leak)
                env["HPO_D9_COUNT_FILE"] = cf
            baseline = float(stress._run_memory_probe(["--memory-baseline"], env)["rss_mb"])
            if os.path.exists(cf):
                os.remove(cf)  # the baseline process solves nothing; count probes only
            tr, at, fails = [], [], []
            for _ in range(PROBE_DRAWS):
                p = stress._run_memory_probe(["--memory-probe", json.dumps(spec)], env)
                rss = float(p["rss_mb"])
                traced = float(p["traced_mb"])
                attrib = max(0.0, rss - baseline)
                over = []
                if attrib > thr_rss:
                    over.append("rss_attrib")
                if traced > thr_tr:
                    over.append("traced")
                stale = [a for a, _o, _r in stress.memory_stale_axes(
                    attrib, traced, rec_attrib, rec_traced, rss, rec_rss)]
                tr.append(traced)
                at.append(attrib)
                fails.append("+".join(over + [f"stale:{s}" for s in stale]) or "pass")
                if p.get("imported"):
                    fails[-1] += f" imported={p['imported']}"
            counts = []
            if os.path.exists(cf):
                counts = [json.loads(ln) for ln in open(cf) if ln.strip()]
            traced_clean[arm] = tr
            print(f"RESULT probe_{arm}_traced_peak_mb={tr} MiB")
            print(f"RESULT probe_{arm}_rss_attrib_mb={[round(a, 1) for a in at]} MiB "
                  f"(baseline {baseline:.1f} MiB)")
            print(f"RESULT probe_{arm}_verdicts={fails}")
            if leak is not None:
                print(f"RESULT probe_{arm}_optimize_calls_per_process="
                      f"{[c['optimize'] for c in counts]} count "
                      f"(msm entries {[c['msm'] for c in counts]})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    d2k = (sum(traced_clean["leak2k"]) - sum(traced_clean["null"])) / PROBE_DRAWS
    dpos = (sum(traced_clean["pos1m"]) - sum(traced_clean["null"])) / PROBE_DRAWS
    print(f"RESULT probe_traced_delta_leak2k_minus_null={d2k:.3f} MiB")
    print(f"RESULT probe_traced_delta_pos1m_minus_null={dpos:.3f} MiB")
    clean = max(traced_clean["null"])
    min_leak_b = (thr_tr - clean) * 1024 * 1024
    print(f"RESULT probe_min_detectable_leak_per_solve={min_leak_b:.0f} bytes "
          f"(traced threshold {thr_tr:.3f} - clean max {clean:.2f} MiB; "
          f"{min_leak_b / B4:.0f}x B4; {min_leak_b * CYCLES_PER_YEAR / 2**30:.1f} GiB/yr)")

    # Context: the coordinator-cycle lane's retained channel, same leak.
    for arm in ("null", "leak", "null_noreplay", "leak_noreplay"):
        c = _run_child(["--cycle", arm])
        print(f"RESULT cycle_lane_{arm}_retained_b_per_cycle={c['retained_b_per_cycle']} bytes "
              f"(record {c['record']}, limit {c['limit']}, {'ok' if c['ok'] else 'FAIL'}; "
              f"optimize calls counting/traced "
              f"{c.get('optimize_calls_counting_pass', '-')}/{c['optimize_calls_traced_pass']})")

    pc, tc = time.process_time() - t_proc0, time.thread_time() - t_thr0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        with open("/proc/vmstat") as fh:
            sw = next((ln.split()[1] for ln in fh if ln.startswith("pswpin ")), "n/a")
    except OSError:
        sw = "n/a"
    print(f"RESULT swapins={sw}")
    return 0


if __name__ == "__main__":
    if "--slope" in sys.argv:
        child_slope(sys.argv[sys.argv.index("--slope") + 1])
    elif "--cycle" in sys.argv:
        child_cycle(sys.argv[sys.argv.index("--cycle") + 1])
    else:
        sys.exit(main())
