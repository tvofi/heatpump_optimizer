"""One closed day, planned anew every 2 hours from the true state. loop.py K kind weather plan=<split>/<uas> true=<split>/<uas> [loss=1.0]
Arms: first (the law in the plan, thermostats as found: open) and rule (ceilings chosen, kept when the plan's objective falls by more than
1e-3 of itself); null=1: the rule arm solves the pump once more without ceilings, so any difference is the solver's. Realised figures: the day's applied power and ceilings walked once in the true house and scored by the product's objective."""
from house import *
import json
from datetime import timedelta
K, kind, w = int(sys.argv[1]), sys.argv[2], sys.argv[3]; kw = dict(a.split("=") for a in sys.argv[4:])
PS, PU = kw["plan"].split("/"); TS, TU = kw["true"].split("/"); loss = float(kw.get("loss", 1.0)); EV = 8
b = settle(build(K, kind, w)); base = House(b, split=PS, uas=PU); o = b["optimizer"]; p0 = o.model.params
series = ("prices", "outdoor", "wind", "rain", "solar"); day = {k: np.asarray(b[k]).copy() for k in series}
tconf = dict(base.conf, split=TS, uas=b["ua_" + TU])
ONE = lambda c: np.tile(c, (1, 1))


class At(House):
    """The plan `i0` steps into the day, from the state `air`; today's plan re-solved quickly from `plan0`."""
    def __init__(s, state, i0, plan0):
        bb = dict(b, state=state, **{k: np.roll(day[k], -i0) for k in series}); s.b, s.o, s.K, s.clk = bb, o, K, base.clk
        s.conf = base.conf; keep = {}; orig = type(o)._solve_space_only
        def spy(self, h, ref):
            keep.update(h=h, ref=ref); st = om._space_only_starts; om._space_only_starts = lambda *a, **k: [plan0]
            try: return orig(self, h, ref)
            finally: om._space_only_starts = st
        type(o)._solve_space_only = spy
        ii = solve_inputs(initial_state=state, prices=bb["prices"], outdoor_temps=bb["outdoor"], wind_speeds=bb["wind"], precipitation=bb["rain"], solar_radiation=bb["solar"],
                          start_time=golden.START + timedelta(hours=i0 * .25))
        try: s.res = o.optimize(inputs=ii)
        finally: type(o)._solve_space_only = orig
        s.h, s.ref, s.n = keep["h"], keep["ref"], keep["h"].n_steps
        s.today = np.asarray(s.res.power_schedule, float); s.blk = np.arange(s.n) * 4 // s.n
        s.free = np.full((4, K), 40.0); s.lo, s.hi = b["want"] + .5, b["want"] + 2.


def true_walk(x, ceil):
    """Applied power [96] and ceilings [96, K] in the true house from the day's start: J, bill, air, slab."""
    o.model.params = replace(p0, house_heat_loss_scale=loss); zp.TRIAL.clear(); zp.TRIAL.update(tconf, ceil=ceil)
    J = float(base.ref.objective_batch(x[None])[0])
    r = o.model.simulate_trajectory_batch(base.h.initial_state, x[None], base.ref.weather, dt_hours=.25, step_hours=base.h.step_hours)
    zp.TRIAL.clear(); o.model.params = p0
    return J, float(base.ref.paid_cost_of(x)), r["zone_air"][0], r["zone_slab"][0]


from heatpump_optimizer.zone_groups import with_zone_temperatures
def arm(rule):
    x = np.zeros(96); c = np.full((96, K), 40.0); plan = base.today; cc = None; pred = []; took = 0
    for i0 in range(0, 96, EV):
        if i0:
            _, _, A, S = true_walk(x, c); st = with_zone_temperatures(p0, b["state"], A[:, i0], S[:, min(i0, S.shape[1] - 1)])
        else: st = b["state"]
        s = At(st, i0, np.roll(plan, -EV) if i0 else plan)
        xp, P, _ = s.quick(s.today, s.free); plan, use = xp, s.free
        if rule:
            A = s.air(xp, s.free)[:, 1:]; z = np.stack([A[:, s.blk == q].max(1) for q in range(4)])
            z = s.free if kw.get('null') else s.ceilings(xp, z)[0]; x2, j2, _ = s.quick(xp, z); bill = lambda v: float(s.ref.paid_cost_of(v))
            if j2 < P - (1e-9 if kw.get('null') else 1e-3 * abs(P)): plan, use = x2, z; took += 1; pred.append((j2 - P, bill(x2) - bill(xp)))
            else: pred.append((0., 0.))
        x[i0:i0 + EV] = plan[:EV]; c[i0:i0 + EV] = use[0]
    J, B, A, _ = true_walk(x, c)
    return J, B, A, pred, took
t = time.time(); F = arm(False); R = arm(True); wc = b["want"][:, None]; pr = np.array(R[3])
print(json.dumps(dict(null=bool(kw.get('null')), K=K, kind=kind, plan=kw["plan"], true=kw["true"], loss=loss, J_first=round(F[0], 2), real_dJ=round(R[0] - F[0], 2), pred_dJ_first=round(pr[0, 0], 2), pred_dJ_mean=round(pr[:, 0].mean(), 2),
    bill_first=round(F[1], 2), real_dbill=round(R[1] - F[1], 2), pred_dbill_first=round(pr[0, 1], 2), took=f"{R[4]}/12",
    under=[round(float(np.clip(wc - 1 - a[2], 0, None).mean()), 3) for a in (F, R)], wall=round(time.time() - t))), flush=True)
