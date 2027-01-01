"""V2 for D0-s2-01 (verify-D0-2): money in single hot-water steps that are needless or misplaced in the shipped plan.
METRIC saving = sum(d * price) dt before - after, by repeatedly taking the one best DROP of a hot-water step, or MOVE of it to a
  cheaper step. Judged on my own walk of the tank (model.simulate_trajectory_with_dhw), never on the objective: at every step
  the tank is no further under the planner's requirement than 0.05 K beyond the shipped plan, ends at most 0.1 K colder, is
  never hotter than max(shipped max, set-point), and the zones' cold degree-hours do not rise by more than 0.02.
RUN: cd ~/audit-r13-D0-s2 && PYTHONPATH=tests/hastub python3 ~/verify-D0-2/v01.py N SEED [flat]   (N winter dhw cells drawn at random)
NULL: `flat` prices the same cells flat (only drops can then pay).  PERTURBATION: the cheaper-step test, which flat prices close.
"""
import json, sys  # noqa: E401
import vlib as L
import numpy as np


def run(c):
    b = L.cell(c); n = len(b["prices"]); o = L.H(b["model"], b["opt_cfg"]); p = b["prices"]
    s, d, v = L.plan(o.optimize(inputs=L.inputs(b, b["state"], 0, n))); req = np.asarray(o._dhw_requirement, float)
    w = L.WeatherSeries(outdoor_temps=b["outdoor"], wind_speeds=b["wind"], precipitation=b["rain"], solar_radiation=b["solar"])
    hrs = (np.arange(n) * L.DT) % 24; lows = np.array([b["opt_cfg"].get_temp_bounds(x)[0] for x in ((np.arange(n) + 1) * L.DT) % 24])

    def see(q):
        tr = L.WalkTrail(); t = b["model"].simulate_trajectory_with_dhw(b["state"], s, q, w, step_hours=hrs, dt_hours=L.DT, valve_targets=v, trail=tr)
        k = np.array([x.dhw_temperature for x in tr.states])[-n:]
        z = (t[2], t[3]) if b["two_zone"] else (t[0],)
        return k, sum(float(np.maximum(0, lows - np.asarray(y)[1:]).sum()) for y in z) * L.DT
    k0, c0 = see(d); short0, top = np.maximum(0, req - k0), max(k0.max(), b["model"].params.dhw_tank_setpoint) + 0.05
    cap, q, drops, moves = b["model"].params.max_electrical_power, d.copy(), 0, 0
    for _ in range(12):
        opts = [(p[i] * q[i], i, -1) for i in np.flatnonzero(q > 1e-6)]
        opts += [((p[i] - p[j]) * q[i], i, j) for i in np.flatnonzero(q > 1e-6) for j in range(n) if p[j] < p[i] - 1e-9 and q[i] + q[j] + s[j] <= cap + 1e-9]
        for g, i, j in sorted(opts, reverse=True):
            if g * L.DT < 0.01:
                i = None; break
            x = q.copy(); e = x[i]; x[i] = 0
            if j >= 0:
                x[j] += e
            k, cold = see(x)
            if (np.maximum(0, req - k) <= short0 + 0.05).all() and k[-1] >= k0[-1] - 0.1 and k.max() <= top and cold <= c0 + 0.02:
                q = x; drops += j < 0; moves += j >= 0; break
        else:
            break
        if i is None:
            break
    bill = float(np.sum((s + d) * p) * L.DT)
    return dict(cell=c, saving=float(np.sum((d - q) * p) * L.DT), bill=bill, drops=int(drops), moves=int(moves))


tt = L.TimingTracker(); N, seed = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed)
for _ in range(N):
    pk = lambda a: a[rng.integers(len(a))]  # noqa: E731
    pr = pk(L.sys.modules["d0_s2_common"].WINTER_PROFILES); pr = "flat" if "flat" in sys.argv else pr
    print("ROW", json.dumps(run("/".join((pr, pk(("winter_cold", "winter_mild", "shoulder")), pk(("single-zone", "two-zone")), "dhw", pk(("plain", "valve-storage", "wood", "manual-valve-buffer", "flow-setpoint-behind-valve")), "24h")))), flush=True)
tt.emit()
