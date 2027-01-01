"""D2.M3 terminal-credit: the objective's terminal cost against the true next window.

Metric: r = dJ / T, T the objective's terminal cost (currency) at the plan's end state S, dJ = J(S) - J(S_cap):
the objective of re-solving the NEXT window (start moved by the horizon, next day's tiled prices and weather, 48 h
so its own end term is a day away) from S and from S with each credited store lifted to the cap T credits to.
dM is the same difference in money alone (energy + grid), dC in comfort.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m3_terminal.py [--shard i/n] [--perturb]
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, linux x86-64. Key: solved objectives, no config attribute.
--perturb doubles production's _refill_price: every r with T > 0 halves.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from dataclasses import replace
from datetime import timedelta

if "--perturb" in sys.argv:
    _rp = O._refill_price
    PERT = lambda p: 2.0 * _rp(p)
else:
    PERT = None
ATTR = {"room": "room_temperature", "slab": "slab_temperature", "upper": "upper_floor_temperature",
        "lower": "lower_floor_temperature", "buffer": "buffer_tank_temperature", "upper_slab": "upper_slab_temperature"}


def end_terms(rec):
    """T at the plan's end, and the store caps, both from production's own terminal closure."""
    _, h, objs, end, _ = adopted(rec)
    spec = []
    orig, orp = O._terminal_row_cost, O._refill_price
    def hook(*a, **k):
        out = orig(*a, **k)
        spec.append(out[1])
        return out
    O._terminal_row_cost = hook
    if PERT:
        O._refill_price = PERT
    try:
        ob = rec.opt._solve_objectives(h)[1]
        T = score(rec, ob)[("end_heat", "")]
    finally:
        O._terminal_row_cost, O._refill_price = orig, orp
    return h, end, T, spec[0]


def score(rec, ob):
    r, sc = rec.result, []
    p = np.array(r.power_schedule)
    if r.dhw_power_schedule:
        ob(p, np.array(r.dhw_power_schedule), rec.opt._space_avail, None, sc)
    else:
        ob(p, scored=sc)
    return sc[0].terms


def tile(a, n):
    if a is None:
        return None
    a = np.asarray(a, dtype=float)
    return np.tile(a, int(np.ceil(n / len(a))) + 1)[:n]


rows = []
for name in shard(list(G.SCENARIOS)):
    rec = golden_rec(name)
    h, S, T, spec = end_terms(rec)
    lift, gaps = {}, {}
    for coef, store, cap in spec:
        t = getattr(S, ATTR[store])
        if t is not None and t < cap:
            lift[ATTR[store]], gaps[store] = cap, cap - t
    Scap = replace(S, **lift)
    fc, n48 = rec.inputs.forecast, int(48 / h.dt)
    fc2 = replace(fc, price_known=None, price_sigma=None, external_heat_kw=None, **{
        k: tile(getattr(fc, k), n48) for k in ("prices", "outdoor_temps", "wind_speeds", "precipitation", "solar_radiation", "pv_surplus", "humidity")})
    lim = rec.inputs.limits
    lim = replace(lim, **{k: tile(getattr(lim, k), n48) for k in ("power_caps_extra", "min_temp_margins", "min_temp_floors")})
    out = []
    for state in (S, Scap):
        opt2 = O.HeatPumpOptimizer(rec.opt.model, replace(rec.opt.config, horizon_hours=48))
        r2 = solve(opt2, replace(rec.inputs, state=state, forecast=fc2, limits=lim,
                                 start_time=rec.inputs.start_time + timedelta(hours=h.n_steps * h.dt)))
        _, _, ob2, _, v = adopted(r2)
        t2 = score(r2, ob2[1])
        money = t2[("energy", "")] + t2[("grid", "")]
        out.append((v, money, t2[("end_heat", "")], v - money - t2[("end_heat", "")]))
    d = np.array(out[0]) - np.array(out[1])
    bill = out[1][1]
    r = d[0] / T if T > 1e-9 else float("nan")
    rows.append((name, T, d[0], d[1], d[2], d[3], r, bill))
    print(f"CELL {name} T={T:.3f} dJ={d[0]:.3f} dM={d[1]:.3f} dEnd={d[2]:.3f} dC={d[3]:.3f} r={r:.3f} bill48={bill:.1f} "
          f"over={T - d[0]:.3f} gaps=" + ",".join(f"{k}:{v:.2f}" for k, v in gaps.items()), flush=True)
ok = [x for x in rows if x[1] > 0.05]
print(f"RESULT cells={len(rows)} scenarios")
print(f"RESULT sign_violations={sum(1 for x in ok if x[2] <= 0)} scenarios")
print(f"RESULT median_r={np.median([x[6] for x in ok]) if ok else float('nan'):.3f} ratio")
print(f"RESULT outside_half_to_double={sum(1 for x in ok if not 0.5 <= x[6] <= 2.0)} scenarios")
footer()
