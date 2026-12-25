"""descents.py TREE ONLY...: per row whose name contains ONLY, every multi-start of the solve: its starts, evaluations, seconds, how each run ended, and from which stage it was called."""
import os, subprocess, sys, time
J = os.path.dirname(os.path.abspath(__file__))
tree, only = os.path.abspath(sys.argv[1]), sys.argv[2]
os.environ["ONLY"] = only
sys.argv = ["cond.py", tree, os.path.join(J, "out", "descents-rows.jsonl"), "head"]
src = open(J + "/cond.py").read().replace("os.path.dirname(os.path.abspath(__file__))", repr(J))
cut = src.index('with open(out, "w") as f:')
exec(src[:cut])
real, runs, stage = O._multi_start_minimize, O._lbfgsb_run, O.HeatPumpOptimizer._solve
depth = [0]


def run(objective, batch, x0, bounds, args, maxiter, memo=None):
    a = time.process_time()
    res = runs(objective, batch, x0, bounds, args, maxiter, memo)
    print(f"{'  ' * depth[0]}      run nit {res.nit} nfev {res.nfev} f {float(res.fun):.4f} {time.process_time() - a:.2f} s {str(res.message)[:40]}", flush=True)
    return res


def start(objective, candidates, bounds, *a, **k):
    b, depth[0] = time.process_time(), depth[0] + 1
    who = sys._getframe(1).f_code.co_name
    chain, f = [], sys._getframe(1)
    while f and len(chain) < 14:
        if f.f_code.co_name in ("_repair_throttled_buffer_caps", "_served_arm", "_shipped_arm", "_lowest_arm", "_with_group_continuation", "_relaxed_plans", "_solve", "_release_unsafe_pins", "_hold_candidate"):
            chain.append(f"{f.f_code.co_name}:{f.f_lineno}")
        f = f.f_back
    print(f"{'  ' * depth[0]}multi-start of {len(candidates)} by {who} in {' < '.join(chain)}", flush=True)
    try:
        res = real(objective, candidates, bounds, *a, **k)
    finally:
        depth[0] -= 1
    print(f"{'  ' * (depth[0] + 1)}took {time.process_time() - b:.2f} s, best {float(res.fun):.4f}, evaluations {res.evaluations}, ends {len(res.ends)}", flush=True)
    return res


O._multi_start_minimize, O._lbfgsb_run = start, run
exec(src[cut:])
