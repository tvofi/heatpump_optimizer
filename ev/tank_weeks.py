"""tank_weeks.py <tree>: reviewer's independent tank, weeks of it, through the shipped learner (async_learn_dynamics).
Each row is one kind of house; prints per row and seed: draw energy booked / true, p90 in the evening and morning
windows less the true p90 (kWh), and the L1 distance of the learned hourly pattern to the true one (0..2).
Arm `null` redraws only the sampling jitter."""
import sys, asyncio, json, random, datetime as dt
from unittest.mock import MagicMock
root = sys.argv[1]; sys.path[:0] = [root, root + "/tests/hastub", root + "/tests"]
from custom_components.heatpump_optimizer import dhw_learning as D
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
import numpy as np
DAYS = 35
ROWS = {}
for cad in (10, 15, 30, 60):
    ROWS[f"cad{cad}"] = dict(cad=cad)
    ROWS[f"cad{cad}_nodip"] = dict(cad=cad, dip=0)
    ROWS[f"cad{cad}_rise"] = dict(cad=cad, rise=1.0)          # sun, wood or a space run lifts the tank soon after the charge, unflagged
    ROWS[f"cad{cad}_evening"] = dict(cad=cad, charges=(5.5, 19.0))   # the charge ends inside the draw window
    ROWS[f"cad{cad}_evening_rise"] = dict(cad=cad, charges=(5.5, 19.0), rise=1.0)
ROWS |= {"cad30_probe1K": dict(cad=30, q=1.0), "cad10_probe0.5K": dict(cad=10, q=0.5), "cad30_small": dict(cad=30, vol=120.0),
         "cad10_large": dict(cad=10, vol=600.0), "cad30_longdip": dict(cad=30, tr=(45, 100)), "cad10_longdip": dict(cad=10, tr=(45, 100)),
         "cad10_evening_longdip": dict(cad=10, tr=(45, 100), charges=(5.5, 19.0)), "events": dict(cad=30, extra=4)}
async def noop(*a, **k): return None
def play(seed, jit, cad, dip=3.0, rise=0.0, charges=(4.0, 14.0), q=0.1, vol=200.0, tr=(15, 60), extra=0):
    r = random.Random(seed); j = random.Random(1000 + jit)
    p = ThermalParameters(); p.dhw_enabled = True; p.dhw_tank_volume = vol; p.dhw_schedule_enabled = True; p.dhw_windows = [(6.0, 9.0), (18.0, 22.0)]
    cap = p.dhw_store.capacity_kwh_per_c; flag = [False]
    L = D.DhwProfileLearner(MagicMock(), "x", lambda: p, publish=lambda **k: None, frozen=lambda *a, **k: None,
                            heating_active=lambda: flag[0], external_heat_active=lambda: False)
    L.async_save_draws = noop; L.async_save_profile = noop; L.standby.async_save = noop
    booked = [0.0]; fold, take = L.draw_stats.fold, L.draw_stats.take_back
    def f2(w, l, e, *, charge=False): booked[0] += e; return fold(w, l, e, charge=charge)
    def t2(e): g = take(e); booked[0] -= g; return g
    L.draw_stats.fold, L.draw_stats.take_back = f2, t2
    N = DAYS * 1440; draw = np.zeros(N); on = np.zeros(N, bool); mix = np.zeros(N); up = np.zeros(N)
    for d in range(DAYS):
        for h0, h1, n in ((6, 9, 3), (18, 22, 4), (10, 17, 1)):
            for _ in range(n):
                m = d * 1440 + int(r.uniform(h0, h1) * 60); draw[m:m + 6] += r.uniform(0.3, 1.4) / 6
        for c in charges:
            s = d * 1440 + int(c * 60) + r.randrange(0, 30); e = s + r.randrange(30, 75); on[s:e] = True
            if dip:
                dep = r.uniform(0.3, 1) * dip; a = r.randrange(5, 28); b = max(a + 5, r.randrange(*tr))
                for k in range(b): 
                    if e + k < N: mix[e + k] = -dep * min(k / a, 1 - max(0, k - a) / (b - a))
            if rise and r.random() < 0.7:
                s2 = e + r.randrange(20, 90); up[s2:s2 + 40] += r.uniform(1, 4) * rise / 40
    T = np.empty(N); t = 50.0; rate = 0.35 / 60
    for m in range(N):
        t += up[m] - draw[m] / cap - rate + ((54.0 - t) / 25 if on[m] else 0.0); T[m] = t
    seen = np.round((T + mix) / q) * q
    t0 = dt.datetime(2026, 1, 5, tzinfo=dt.timezone.utc); m = 0.0
    times = []
    while m < N - 1: times.append(m); m = m + cad + j.uniform(0, 0.4)
    times = sorted(times + [j.uniform(0, N - 1) for _ in range(extra * DAYS)])
    async def go():
        for x in times:
            D.dt_util.now = lambda x=x: t0 + dt.timedelta(minutes=x)
            flag[0] = bool(on[int(x)]); await L.async_learn_dynamics(float(seen[int(x)]))
    asyncio.run(go())
    hrs = draw.reshape(-1, 60).sum(1).reshape(-1, 24); tot = hrs.mean(0); tot = tot / tot.sum(); pat = np.array(L.hourly_profile); pat = pat / pat.sum()
    out = {"booked": booked[0] / draw.sum(), "l1": float(abs(pat - tot).sum())}
    draw_window_label = D.draw_window_label
    for w in p.dhw_demand_windows:
        a, b = float(w[0]), float(w[1]); lab = draw_window_label(a + 0.01, p.dhw_demand_windows)
        hh = np.arange(1440) / 60; inn = (hh >= a) & (hh < b) if a < b else (hh >= a) | (hh < b)
        true = np.quantile(draw.reshape(DAYS, 1440)[:, inn].sum(1), 0.9); got = L.draw_stats.quantile(lab, 0.9)
        out["p90_" + lab] = (got if got is not None else float("nan")) - float(true)
    return out
def job(a): return a, play(a[1], 10 * a[1] + a[2], **ROWS[a[0]])
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    jobs = [(n, s, k) for n in ROWS for s in range(4) for k in (0, 1)]
    with ProcessPoolExecutor(4) as ex:
        for a, o in ex.map(job, jobs, chunksize=4): print(json.dumps([*a, o]), flush=True)
