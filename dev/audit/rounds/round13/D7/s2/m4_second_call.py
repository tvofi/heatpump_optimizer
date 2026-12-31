"""D7.M4 -- what a second objective, terminal-cost or simulation call does to a solve.

METRIC: golden scenarios whose recorded solve (every published float) differs when each call of a
  named production symbol is followed by an extra call on another schedule. KEY: the captured result.
COMMAND (export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m4_second_call.py run --shard 0/3 --out FILE
  ... m4_second_call.py summary FILE...   |   ... m4_second_call.py list   (universe: scenario x arm)
  ... m4_second_call.py ulp --shard 0/3   (the reorder arm's size: terminal-cost gap and bill gap on the scenarios it moves)
EXPECT: 0 differing in the second-call arms; 'planted', the positive control, > 0; 'reorder' moves plans of storage
  scenarios through a terminal-cost gap of one rounding unit (<= 1e-15 relative).
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 vCPU.
HOOKS: optimizer:HeatPumpOptimizer.{_solve_objectives,_terminal_cost}, thermal_model:ThermalModel.{simulate_trajectory,simulate_trajectory_batch,simulate_step}
PERTURBATION: arm 'planted' makes the objective remember its last call; the count must go up from 0.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, time, logging
sys.path[:0] = ["tests", "custom_components"]
import argparse
from unittest import mock
import numpy as np
import golden
from heatpump_optimizer.optimizer import HeatPumpOptimizer as H
from heatpump_optimizer.thermal_model import ThermalModel as M
logging.disable(logging.CRITICAL)
ARMS = ("repeat", "objective", "terminal", "simulate", "step", "reorder", "planted")
SO, TC, ST, SB, SS = H._solve_objectives, H._terminal_cost, M.simulate_trajectory, M.simulate_trajectory_batch, M.simulate_step


def other(a):
    a = np.asarray(a, dtype=float)
    return np.flip(a, axis=-1) * 0.5 + 0.3


def after(fn, i=0, key=None):
    def call(*a, **k):
        r = fn(*a, **k)
        if key is not None:
            fn(*a, **{**k, key: other(k[key])}) if key in k else fn(*a[:i], other(a[i]), *a[i + 1:], **k)
        else:
            fn(*a[:i], other(a[i]), *a[i + 1:], **{x: v for x, v in k.items() if x != "scored"})
        return r
    return call


def so_twice(self, h):
    traj, ob, ba, en = SO(self, h)
    return traj, after(ob), after(ba), en


def so_planted(self, h):
    traj, ob, ba, en = SO(self, h)
    last = [0.0]
    def dirty(x, *a, **k):
        r = ob(x, *a, **k) + 1e-3 * last[0]
        last[0] = float(np.sum(x)); return r
    def dirty_batch(x, *a, **k):
        r = ba(x, *a, **k) + 1e-3 * last[0]
        last[0] = float(np.sum(x[0])); return r
    return traj, dirty, dirty_batch, en


def tc_twice(self, *a, **k):
    one, many = TC(self, *a, **k)
    def c1(*t, **kk):
        r = one(*t, **kk); one(*[None if x is None else np.asarray(x) - 3.0 for x in t], **kk); return r
    def cm(traj):
        r = many(traj); many({n: None if v is None else np.asarray(v) - 3.0 for n, v in traj.items()}); return r
    return c1, cm


def tc_reordered(self, *a, **k):
    """The stores' terms walked in reverse: the terminal cost's implied order."""
    import heatpump_optimizer.optimizer as O
    real = O.stores
    with mock.patch.object(O, "stores", lambda table: tuple(reversed(tuple(real(table))))):
        return TC(self, *a, **k)


def step_twice(self, state, power, *a, **k):
    keep = SS(self, state, power, *a, **k)
    marks = {n: v for n, v in vars(self).items() if n.startswith("_step")}
    SS(self, state, float(power) * 0.5 + 0.3, *a, **k)
    STEP_MARKS["moved"] += any(vars(self).get(n) is not v and vars(self).get(n) != v for n, v in marks.items())
    # Put the step's own record back: the reader takes it from the call it made.
    vars(self).update(marks)
    return keep


STEP_MARKS = {"moved": 0}
PATCH = {"repeat": [], "objective": [(H, "_solve_objectives", so_twice)], "terminal": [(H, "_terminal_cost", tc_twice)],
         "simulate": [(M, "simulate_trajectory", after(ST, 2, "power_schedule")), (M, "simulate_trajectory_batch", after(SB, 2, "power_matrix"))],
         "step": [(M, "simulate_step", step_twice)], "reorder": [(H, "_terminal_cost", tc_reordered)],
         "planted": [(H, "_solve_objectives", so_planted)]}


def flat(v, at=""):
    if isinstance(v, dict):
        for k in v: yield from flat(v[k], f"{at}.{k}")
    elif isinstance(v, (list, tuple)):
        for i, x in enumerate(v): yield from flat(x, f"{at}[{i}]")
    else:
        yield at, v


CALLS = [0]


def counted(fn):
    def call(*a, **k):
        CALLS[0] += 1
        return fn(*a, **k)
    return call


def run(name, arm):
    CALLS[0] = 0
    ps = [mock.patch.object(p[0], p[1], counted(p[2])) for p in PATCH[arm]]
    for p in ps: p.start()
    try:
        out = golden.capture(name, golden.SCENARIOS[name])
    finally:
        for p in ps: p.stop()
    return {k: v for k, v in flat(json.loads(json.dumps(out, default=str))) if "time_ms" not in k and "solve_time" not in k}


def ulp(names):
    """The two store orders side by side: the terminal cost's gap at 300 random ends, and the settled bill of each plan."""
    for name in names:
        gap = [0.0]
        def both(self, *a, **k):
            one, two = TC(self, *a, **k), tc_reordered(self, *a, **k); rng = np.random.default_rng(0)
            for _ in range(300):
                t = [rng.uniform(lo, hi, 1) for lo, hi in ((17, 22), (18, 26), (17, 22), (17, 22), (25, 55))]
                x, y = one[0](*t), two[0](*t); gap[0] = max(gap[0], abs(x - y) / max(abs(x), 1e-9))
            return one
        with mock.patch.object(H, "_terminal_cost", both): a = golden.capture(name, golden.SCENARIOS[name])
        with mock.patch.object(H, "_terminal_cost", tc_reordered): b = golden.capture(name, golden.SCENARIOS[name])
        net = [x["predicted_cost"] + x["deferred_energy_cost"] for x in (a, b)]
        print(f"RESULT {name}_terminal_gap={gap[0]:.3g} ratio"); print(f"RESULT {name}_settled_bill_gap={(net[1] / net[0] - 1) * 100:+.4f} %", flush=True)


def main():
    a = argparse.ArgumentParser(); a.add_argument("cmd"); a.add_argument("files", nargs="*")
    a.add_argument("--shard", default="0/1"); a.add_argument("--out"); a.add_argument("--only", default="")
    o = a.parse_args(); names = list(golden.SCENARIOS)
    if o.cmd == "list":
        print("\n".join(f"second_call:{n}:{arm}" for n in names for arm in ARMS)); return
    if o.cmd == "summary":
        R = [json.loads(l) for f in o.files for l in open(f)]
        for arm in ARMS:
            r = [x for x in R if x["arm"] == arm]
            print(f"RESULT {arm}_scenarios={len(r)} count"); print(f"RESULT {arm}_patched_calls_min={min(x['patched_calls'] for x in r)} count"); print(f"RESULT {arm}_differ={sum(x['n']>0 for x in r)} count"); print(f"RESULT {arm}_max_rel={max(x['rel'] for x in r):.3g} ratio")
            for x in r:
                if x["n"] and arm != "planted": print("  ", x["scenario"], x["n"], x["rel"], x["first"])
        return
    if o.cmd == "ulp":
        i, n = map(int, o.shard.split("/")); ulp(["valve_storage", "valve_storage_low_target", "valve_storage_flat_prices", "valve_storage_smart_write", "wood_two_tank", "wood_two_tank_smart_write", "wood_coil", "valve_upper_direct_slab"][i::n]); return
    i, n = map(int, o.shard.split("/")); done = set()
    if o.out and os.path.exists(o.out): done = {(x["scenario"], x["arm"]) for x in map(json.loads, open(o.out))}
    f = open(o.out, "a") if o.out else sys.stdout; t0, c0 = time.process_time(), time.thread_time()
    for name in names[i::n]:
        if o.only not in name or all((name, arm) in done for arm in ARMS): continue
        base = run(name, "repeat")
        for arm in ARMS:
            if (name, arm) in done: continue
            t = time.time(); got = run(name, arm)
            d = [k for k in base.keys() | got.keys() if base.get(k) != got.get(k)]
            rel = max([abs(base[k] - got[k]) / max(abs(base[k]), 1.0) for k in d if isinstance(base.get(k), (int, float)) and isinstance(got.get(k), (int, float))] or [float(bool(d))])
            f.write(json.dumps({"scenario": name, "arm": arm, "n": len(d), "rel": rel, "patched_calls": CALLS[0], "first": sorted(d)[:3], "s": round(time.time() - t, 1)}) + "\n"); f.flush()
            if o.out: print(name, arm, len(d), rel, flush=True)
    print(f"RESULT thread_factor={(time.process_time()-t0)/max(time.thread_time()-c0,1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=%s" % next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")), "?"))


if __name__ == "__main__":
    main()
