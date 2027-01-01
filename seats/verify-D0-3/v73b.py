"""D0-s3-73, the challenger's feasibility. Metric: over_kw = max over steps of (space + hot water) - the pump's max electrical power, for
the executed plan and for each of the finder's winning challengers (regret_oracle greedy / perturbed), and regret_joint = the finder's
regret recomputed with the same two challengers held to that shared limit (greedy fills pmax - dhw; a perturbation may fill pmax - dhw). SEK/day.
Re-plan 2 h and 24 h horizon, the finder's loop. Null: flat/winter_cold.
Run: PYTHONPATH=tests/hastub python3 $HOME/verify-D0-3/v73b.py   Hooks tools/audit/regret_oracle.py greedy, perturbed, Loop.admits."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vlib import *
sys.path.insert(0, os.path.abspath("tools/audit"))
import regret_oracle as ro
from concurrent.futures import ProcessPoolExecutor
def joint_greedy(sp, pr, room):
    out, left = np.zeros_like(sp), float(sp.sum())
    for i in np.argsort(pr, kind="stable"):
        out[i] = min(room[i], left); left -= out[i]
        if left <= 1e-9: break
    return out
def joint_perturbed(L, sp, dh, ref, room):
    rng, b, bc = np.random.default_rng(0), sp.copy(), L.cost(sp, dh)
    for _ in range(ro.PERTURB_TRIES):
        i, j = (int(x) for x in rng.integers(0, L.T, 2)); m = min(float(rng.uniform(0, L.pmax)), b[i], room[j] - b[j])
        if i == j or m <= 0: continue
        c = b.copy(); c[i] -= m; c[j] += m; cc = L.cost(c, dh)
        if cc < bc - 1e-9 and L.admits(c, dh, ref): b, bc = c, cc
    return b, bc
def run(cell):
    w0, t0 = time.process_time(), time.thread_time()
    L = ro.Loop(".", ro.cell_levels(cell), 1.0, 1); sp, dh, _ = L.closed(1.0); real, ref = L.cost(sp, dh), L.score(sp, dh)
    out = dict(cell=cell, real=real, over_exec=float((sp + dh).max() - L.pmax)); room = np.maximum(L.pmax - dh, 0)
    g = ro.greedy(sp, L.price[:L.T], L.pmax, np); p, pc = ro.perturbed(L, sp, dh, ref)
    c = [(real, "executed", sp)] + ([(L.cost(g, dh), "greedy", g)] if L.admits(g, dh, ref) else []) + ([(pc, "perturbed", p)] if pc < real - 1e-9 else [])
    b = min(c, key=lambda t: t[0]); out.update(regret=real - b[0], win=b[1], over_win=float((b[2] + dh).max() - L.pmax), over_steps=int(((b[2] + dh) > L.pmax + 1e-6).sum()))
    g = joint_greedy(sp, L.price[:L.T], room); p, pc = joint_perturbed(L, sp, dh, ref, room)
    c = [(real, "executed")] + ([(L.cost(g, dh), "greedy")] if L.admits(g, dh, ref) else []) + ([(pc, "perturbed")] if pc < real - 1e-9 else [])
    b = min(c); out.update(regret_joint=real - b[0], win_joint=b[1], tf=(time.process_time()-w0)/(time.thread_time()-t0)); return out
if __name__ == "__main__":
    cells = [f"{p}/{w}" for p in ("winter_typical","winter_extreme","winter_narrow","winter_moderate","summer_typical","summer_negative","shoulder","flat") for w in ("winter_cold","winter_mild","shoulder","summer_warm","summer_cool")]
    if len(sys.argv) > 1: cells = sys.argv[1].split(",")
    with ProcessPoolExecutor(3) as ex: R = []; [(R.append(o), print("CELL", {k: round(v, 5) if isinstance(v, float) else v for k, v in o.items()}, flush=True)) for o in ex.map(run, cells)]
    N = [o for o in R if not o["cell"].startswith("flat")]
    for k in ("regret", "regret_joint"):
        for nm, S in (("", R), ("_flat", [o for o in R if o["cell"].startswith("flat")])):
            g = sorted(o[k] for o in S)
            if g: print(f"RESULT {k}{nm}_mean={np.mean(g):.5f} SEK/day over {len(g)} cells max={g[-1]:.5f} drop_best_mean={np.mean(g[:-1]) if len(g) > 1 else 0:.5f}")
    print(f"RESULT winners_over_pump_limit={sum(o['win']!='executed' and o['over_win']>1e-6 for o in R)} of {sum(o['win']!='executed' for o in R)}\nRESULT executed_over_pump_limit={sum(o['over_exec']>1e-6 for o in R)}")
    Meter().report(max(o["tf"] for o in R))
