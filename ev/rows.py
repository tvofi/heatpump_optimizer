"""Reviewer's own harness: one, two zones and three zone groups; the gains fold of main against the head's.
Plant: this file's own explicit ODE (5 min steps). Learner: the product's fold and replay on 15 min noisy readings, 60 days, hours 9-14 never folded
(sunlit). Both arms see one identical path. Score: the product's solver on its shipped 15 min grid, replanned every 6 h over two cold days; bill +
cycling + comfort terms at the product's weights once per 15 min step, less the end heat at mean price / COP. Arms: base, null (base + 0.001 kW), head, truth.
RUN from the head tree: python3 rows.py <base fabric_learning.py> <seeds,comma> <out.jsonl> [<layouts,comma>]"""
import sys, json, time, inspect, re, math, numpy as np
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from profiles import solve_inputs
from heatpump_optimizer import optimizer as om, thermal_model as tm, zone_groups as zg, fabric_learning as fl, coordinator as cm, const as c
src = Path(sys.argv[1]).read_text(); a = src.index("def fold_joint_heat_loss_and_gains("); b = src.index("\ndef restored_gains_profile")
ns = dict(fl.__dict__); exec(compile("from __future__ import annotations\n" + src[a:b], "basefold", "exec"), ns)
FOLD = {"base": ns["fold_joint_heat_loss_and_gains"], "head": fl.fold_joint_heat_loss_and_gains}
assert inspect.getsource(FOLD["head"]) != src[a:b]
EVE = np.array([1.0 if 17 <= h < 22 else 0.2 for h in range(24)])
TRUTH = {"eve": (EVE, 1.0, 1.0), "eve/loss1.25": (EVE, 1.25, 1.0), "eve/loss0.8": (EVE, 0.8, 1.0), "eve/mass0.7": (EVE, 1.0, 0.7),
         "flat0.3": (np.full(24, .3), 1.0, 1.0), "flat0.8": (np.full(24, .8), 1.0, 1.0), "none": (np.zeros(24), 1.0, 1.0)}
P0 = replace(tm.ThermalParameters(), dhw_enabled=False)
GR = tuple(zg.ZoneGroupSpec(f"g{i}", f"g{i}", rooms=(f"climate.r{i}",), sensor_entity=f"sensor.g{i}", thermal_mass_kwh_per_k=m, ua_share=m, emitter_share=m,
      area_share=m, adjacency=((f"g{i+1}", .05),) if i < 2 else ()) for i, m in enumerate((5., 3., 2.)))
LAY = {"one": P0, "two": replace(P0, two_zone_enabled=True), "groups": replace(P0, zone_groups=GR)}
T0 = datetime(2026, 1, 5, tzinfo=timezone.utc)

class Plant:
    """Nodes: one [room, slab]; two [upper, lower, slab]; groups [g0, g1, g2]."""
    def __init__(s, lay, loss, mass, t=21.0):
        p = LAY[lay]; s.lay = lay; f = p.radiator_power_fraction; r = p.upper_floor_area_ratio
        if lay == "one":
            s.C = [p.room_thermal_mass*mass, p.slab_thermal_mass]; s.U = [p.heat_loss_coefficient*loss, 0]; s.g = [1, 0]; s.e = [0, 1]; K = [(0, 1, p.slab_heat_transfer)]; T = [t, t+3]
        elif lay == "two":
            s.C = [p.upper_floor_thermal_mass*mass, p.lower_floor_thermal_mass*mass, p.slab_thermal_mass]; s.U = [p.upper_floor_heat_loss*loss, p.lower_floor_heat_loss*loss, 0]
            s.g = [r, 1-r, 0]; s.e = [f, 0, 1-f]; K = [(0, 1, p.inter_zone_transfer), (1, 2, p.slab_heat_transfer)]; T = [t, t, t+3]
        else:
            s.C = [5*mass, 3*mass, 2*mass]; s.U = list(np.array(p.zone_loss_bases)*loss); s.g = s.e = [.5, .3, .2]; K = [(0, 1, .05), (1, 2, .05)]; T = [t]*3
        s.C, s.U, s.g, s.e, s.T = (np.array(x, float) for x in (s.C, s.U, s.g, s.e, T)); n = len(T); s.L = np.zeros((n, n))
        for i, j, k in K: s.L[i, i] -= k; s.L[j, j] -= k; s.L[i, j] += k; s.L[j, i] += k
    def step(s, heat, out, g):
        for _ in range(3): s.T = s.T + (s.L @ s.T - s.U*(s.T-out) + s.g*g + s.e*heat)/s.C/12
    def state(s, out, T):
        if s.lay == "one": u = l = r = T[0]; sl = T[1]; z = None
        elif s.lay == "two": u, l, sl = T; q = P0.upper_floor_area_ratio; r = q*u+(1-q)*l; z = None
        else: u, l = T[0], T[1]; r = float(np.dot(T, s.g)); sl = r; z = tuple(map(float, T))
        kw = dict(zone_temperatures=z) if z else {}
        return tm.ThermalState(room_temperature=float(r), upper_floor_temperature=float(u), lower_floor_temperature=float(l), slab_temperature=float(sl), outdoor_temperature=float(out), buffer_tank_temperature=30.0, **kw)

def learn(lay, tr, seed):
    G, loss, mass = TRUTH[tr]; p = LAY[lay]; rng = np.random.default_rng(seed); w = 0.; cop = tm.ThermalModel(p)
    pl = Plant(lay, loss, mass); nair = {"one": 1, "two": 2, "groups": 3}[lay]; path = []; UA = pl.U.sum()
    rd = lambda T: np.concatenate([T[:nair]+rng.normal(0, .02, nair), T[nair:]]); before = rd(pl.T)
    for i in range(60*96):
        w = .9948*w + math.sqrt(1-.9948**2)*5*rng.normal(); hr = i % 96/4; out = 1+w+2*math.sin(2*math.pi*(hr-9)/24)
        k = float(cop.compute_cop(out)); mean = float(np.dot(pl.T[:nair], pl.C[:nair])/pl.C[:nair].sum())
        pw = float(np.clip((UA*(21-out)-.3)/k+1.2*(21-mean), 0, 5)); st = pl.state(out, before); pl.step(pw*k, out, G[int(hr)]); after = rd(pl.T)
        path.append((i, hr, out, pw, pw*k, st, pl.state(out, after))); before = after
    res = {}
    for arm in FOLD:
        fl.fold_joint_heat_loss_and_gains = FOLD[arm]; mo = fl.JointGainsMoments(); sc, pr, n = 1.0, None, 0
        for i, hr, out, pw, heat, st, nx in path:
            if 9 <= int(hr) < 15: continue
            q = replace(p, house_heat_loss_scale=sc, internal_gains_profile=pr); d = fl.learned_zone_temperature(st, q, None, by_loss=True)-out
            if d < fl.HOUSE_LOSS_MIN_DELTA: continue
            told = cm._replay_step(tm.ThermalModel(q), st, pw, out, (0., 0.), .25, hr, heat); r = fl.learned_zone_temperature(nx, q)-fl.learned_zone_temperature(told, q)
            if abs(r) > fl.HOUSE_LOSS_MAX_RESIDUAL: continue
            at = T0+timedelta(minutes=15*i); held = [pr]
            def fb():
                if cm.internal_gains_gate_open(n): held[0] = fl.fold_internal_gains(held[0], q, at, r, .25)
            s = fl.fold_house_heat_loss_step(mo, sc, pr, q, at, r, d, .25, joint_enabled=True, fallback=(fb, lambda: held[0])); pr = held[0]
            if s: sc = float(np.clip(s[1], c.HOUSE_HEAT_LOSS_SCALE_MIN, c.HOUSE_HEAT_LOSS_SCALE_MAX)); pr = s[2]; n += 1
        res[arm] = (sc, list(pr) if pr is not None else [p.internal_gains]*24)
    return res

N = 192; h = np.arange(N+96)/4; OUT = -2+4*np.sin(2*np.pi*(h-9)/24); PRICE = 1+.5*np.sin(2*np.pi*(h-8)/24)+.8*np.isin(h.astype(int) % 24, (17, 18, 19, 20))
def score(lay, tr, sc, prof):
    G, loss, mass = TRUTH[tr]; p = replace(LAY[lay], house_heat_loss_scale=sc, internal_gains_profile=list(prof)); m = tm.ThermalModel(p); cfg = om.OptimizationConfig(horizon_hours=24.)
    o = om.HeatPumpOptimizer(m, cfg); pl = Plant(lay, loss, mass, 20.5); T1 = pl.T.copy(); bill = comf = 0.; starts = 0; on = False; under = 0; over = 0.; day = T0+timedelta(days=5)
    lo, hi, tg = cfg.min_temp, cfg.max_temp, cfg.target_temp; band = max((hi-lo)/2, .5); cops = [float(m.compute_cop(float(x))) for x in OUT]
    for k in range(N):
        if k % 24 == 0:
            r = o.optimize(inputs=solve_inputs(initial_state=pl.state(OUT[k], pl.T), prices=PRICE[k:k+96], outdoor_temps=OUT[k:k+96], start_time=day+timedelta(minutes=15*k))); plan = np.asarray(r.power_schedule); assert len(plan) == 96
        P = float(plan[k % 24]); bill += P*PRICE[k]/4; starts += P > .05 and not on; on = P > .05; pl.step(P*cops[k], OUT[k], G[int(h[k]) % 24])
        ts = pl.T[:2] if lay == "two" else [float(np.dot(pl.T, pl.g))] if lay == "groups" else pl.T[:1]; q = 1/len(ts)
        for t in ts:
            u, v = max(0, lo-t), max(0, t-hi); under += u > .05; over = max(over, v); comf += 5*(q*(10*u*u+5*v*v)+2*u)+.025*q*5*((t-tg)/band)**2
    end = float(np.dot(pl.C, pl.T-T1))/np.mean(cops)*PRICE[:N].mean()
    return [round(float(x), 3) for x in (bill+cfg.cycling_cost*starts+comf-end, bill, comf, end, starts, under, over)]

def job(a):
    t = time.time(); kind, l, tr, s = a[:4]
    if kind == "learn": return dict(kind=kind, lay=l, truth=tr, seed=s, res=learn(l, tr, s), sec=round(time.time()-t, 1))
    return dict(kind=kind, lay=l, truth=tr, seed=s, arm=a[4], score=score(l, tr, *a[5]), sec=round(time.time()-t, 1))

if __name__ == "__main__":
    from multiprocessing import Pool
    seeds = list(map(int, sys.argv[2].split(","))); fh = open(sys.argv[3], "a"); lays = sys.argv[4].split(",") if len(sys.argv) > 4 else list(LAY)
    def put(d): fh.write(json.dumps(d)+"\n"); fh.flush()
    with Pool(4) as pool:
        got = {}
        for d in pool.imap_unordered(job, [("learn", l, t, s) for s in seeds for t in TRUTH for l in lays]): got[d["seed"], d["truth"], d["lay"]] = d["res"]; put(d)
        todo = [("score", l, t, 0, "true", (TRUTH[t][1], TRUTH[t][0])) for t in TRUTH for l in lays]
        for s in seeds:
            for t in TRUTH:
                for l in lays:
                    (bs, bp), (hs, hp) = got[s, t, l]["base"], got[s, t, l]["head"]
                    todo += [("score", l, t, s, "base", (bs, bp)), ("score", l, t, s, "null", (bs, [x+.001 for x in bp]))] + ([("score", l, t, s, "head", (hs, hp))] if (bs, bp) != (hs, hp) else [])
        for d in pool.imap_unordered(job, todo): put(d)
    put(dict(kind="end"))
