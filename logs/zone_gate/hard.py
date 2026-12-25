"""Plant mismatch + g2,g3 (tool's g1,g2) always calling together + 0.1 K sensor noise. Env ROWS, SEEDS."""
import os
from dataclasses import replace
from multiprocessing import get_context
import numpy as np
import eff_zone as e
import eff_zone2 as z

e.NOISE = 0.1
T = (1.0, 1.4, 0.7); M = (1.0, 1.1, 0.9); N = (1.0, 1.0, 1.0)
# name: emitter share factors (true/configured), g2-g3 coupling factor (true/configured), configured coupling x, true ratios
H = {}
for tn, t in (("T", T), ("M", M), ("N", N)):
    H.update({
        f"{tn}_match": ((1, 1, 1), 1.0, 1.0, t),
        f"{tn}_em25": ((1, 1.25, 0.75), 1.0, 1.0, t), f"{tn}_em50": ((1, 1.5, 0.5), 1.0, 1.0, t),
        f"{tn}_em25r": ((1, 0.75, 1.25), 1.0, 1.0, t), f"{tn}_em50r": ((1, 0.5, 1.5), 1.0, 1.0, t),
        f"{tn}_cp50lo": ((1, 1, 1), 0.5, 10.0, t), f"{tn}_cp50hi": ((1, 1, 1), 1.5, 10.0, t),
        f"{tn}_both50": ((1, 1.5, 0.5), 0.5, 10.0, t), f"{tn}_both50r": ((1, 0.5, 1.5), 1.5, 10.0, t),
    })
ACTIVE = {}
_step = z._step  # eff_zone's own plant step

def step(params, state, power, out, calls, valve, dt, hour):
    if params.house_heat_loss_scale == e.LEVEL:
        em, cp = ACTIVE["em"], ACTIVE["cp"]
        g = list(params.zone_groups)
        g = [replace(x, emitter_share=x.emitter_share * f) for x, f in zip(g, em)]
        # scale only the edge between the two groups that call together
        g[1] = replace(g[1], adjacency=tuple((p, k * cp if p == g[2].group_id else k) for p, k in g[1].adjacency))
        g[2] = replace(g[2], adjacency=tuple((p, k * cp if p == g[1].group_id else k) for p, k in g[2].adjacency))
        params = replace(params, zone_groups=tuple(g))
    return _step(params, state, power, out, calls, valve, dt, hour)

def one(job):
    name, seed = job
    em, cp, cx, truth = H[name]
    ACTIVE.update(em=em, cp=cp)
    e.step = step
    e.zone_groups = z.SimpleNamespace(ZoneGroupSpec=z._groups.ZoneGroupSpec,
        serialize_zone_groups=lambda g: z._groups.serialize_zone_groups(z.scaled(g, cx)))
    e.ROWS[name] = {"together": True, "true": truth}
    fig, unl, samples, ratios, scale, held = e.one((name, seed))
    return fig, unl, samples, ratios

def main():
    names = os.environ["ROWS"].split(",")
    seeds = [int(s) for s in os.environ.get("SEEDS", "1,2,3").split(",")]
    jobs = [(n, s) for n in names for s in seeds]
    with get_context("fork").Pool(2) as pool:
        res = pool.map(one, jobs, chunksize=1)
    for (n, s), (fig, unl, samples, r) in zip(jobs, res):
        t = H[n][3]
        print(f"HARD {n} seed={s} r2={r[1]:.3f} r3={r[2]:.3f} err2={abs(r[1]-t[1]):.3f} err3={abs(r[2]-t[2]):.3f} "
              f"unl2={abs(1-t[1]):.3f} unl3={abs(1-t[2]):.3f} level_err={fig[1]:.3f} rmse={fig[2]:.3f} "
              f"unl_rmse={unl[2]:.3f} n={samples[1]}/{samples[2]}", flush=True)
