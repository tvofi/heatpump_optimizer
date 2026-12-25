"""Train on hard.py's rows (g2,g3 always together, 0.1 K noise), freeze learned ratios+level, score 6 h rmse per zone on 4 held-out days
where only one group calls. Env ROWS, GATES (via run.py composite), ARM label."""
import asyncio, os
from dataclasses import replace
from datetime import timedelta
from multiprocessing import get_context
import numpy as np
import eff_zone as e
import eff_zone2 as z
import hard

def one(job):
    name, seed = job
    em, cp, cx, true = hard.H[name]
    seen = []
    def step(params, state, *a):
        if params.house_heat_loss_scale == e.LEVEL:
            seen.append((state, a[2]))
        return hard.step(params, state, *a)
    hard.ACTIVE.update(em=em, cp=cp)
    e.step = step
    e.zone_groups = z.SimpleNamespace(ZoneGroupSpec=z._groups.ZoneGroupSpec,
        serialize_zone_groups=lambda g: z._groups.serialize_zone_groups(z.scaled(g, cx)))
    e.ROWS[name] = {"together": True, "true": true}
    fig, unl, samples, ratios, scale, held = asyncio.run(e.drive(name, seed))
    start = e.coordinator(e.ROWS[name])._thermal_params  # configured model
    truth = replace(start, zone_loss_ratios=true, house_heat_loss_scale=e.LEVEL)
    learned = replace(start, zone_loss_ratios=ratios, house_heat_loss_scale=scale)

    def stretch(only):
        """only=None: the training regime (self-check against drive's rmse)."""
        state, calls, recs = seen[3 * e.CYCLES][0], list(seen[3 * e.CYCLES - 1][1]), []
        for i in range(e.CYCLES, e.CYCLES + e.EVAL):
            sub = []
            for k in range(3):
                when = e.T0 + timedelta(minutes=30 * i + 10 * k)
                hour, day = when.hour + when.minute / 60.0, (when - e.T0).days
                if k == 0:
                    for g in range(3):
                        sp = e.setpoint({}, g, hour, day)
                        t = state.zone_temperatures[g]
                        calls[g] = True if t < sp - 0.2 else False if t > sp + 0.2 else calls[g]
                    c = list(calls)
                    if only is None:
                        c[2] = calls[2] = c[1]
                    else:
                        c = [calls[g] and g == only for g in range(3)]
                out = e.outdoor(i)
                power = min(4.0, max(1.2, 0.11 * (20.0 - out))) * (0.4 + 0.2 * sum(c)) if any(c) else 0.0
                sub.append((state, tuple(c), power, out, hour))
                state = hard.step(truth, state, power, out, tuple(c), False, 1.0 / 6.0, hour)
            recs.append(sub)
        out_ = []
        for params in (learned, start):
            err = []
            for i0 in range(0, e.EVAL - 11, 12):
                m = recs[i0][0][0]
                for j in range(i0, i0 + 12):
                    for _s, c, power, o, hour in recs[j]:
                        m = hard._step(params, m, power, o, c, False, 1.0 / 6.0, hour)
                    if j + 1 < len(recs):
                        err.append([a - b for a, b in zip(m.zone_temperatures, recs[j + 1][0][0].zone_temperatures)])
            out_.append(np.sqrt(np.mean(np.square(err), axis=0)))
        return out_, float(np.mean([sum(x[1][1] if only is None else x[1][only] for x in [s]) for r in recs for s in r]))

    check, _ = stretch(None)
    res = {"train": float(np.sqrt(np.mean(np.square(check[0])))), "drive": fig[2]}
    for g in (0, 1, 2):
        (l, u), duty = stretch(g)
        res[g] = (l.tolist(), u.tolist(), duty)
    return res, ratios, scale

def main():
    jobs = [(n, s) for n in os.environ["ROWS"].split(",") for s in (1, 2, 3)]
    with get_context("fork").Pool(2) as pool:
        out = pool.map(one, jobs, chunksize=1)
    import json
    for (n, s), (res, ratios, scale) in zip(jobs, out):
        print(json.dumps({"row": n, "seed": s, "ratios": [round(x, 3) for x in ratios], "scale": round(scale, 3), **{str(k): v for k, v in res.items()}}))
