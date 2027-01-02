"""Throwaway: houses of K rooms without a valve. kinds: alike | mixed (sun in a third, one room wanted at 17, ...)."""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
T = os.environ["TREE"]
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), T + "/tests/hastub", T + "/custom_components", T + "/tests"]
HERE = os.getcwd(); os.chdir(T)
import contextlib, io, time, statistics, dataclasses
from dataclasses import replace
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import golden
    from profiles import solve_inputs
    from stress import reference_solve
    from heatpump_optimizer import optimizer as om, zone_physics as zp, emitters as em, work
    from heatpump_optimizer.zone_groups import ZoneGroupSpec
    from heatpump_optimizer.zone_solver import zone_comforts
    import room_trial as rt
PI = 0.115


def build(K, kind, weather, slab=False, size=1.0):
    b = golden.make(two_zone=False, dhw=False, weather_profile=weather,
                    price_profile={"winter_cold": "winter_typical", "shoulder": "shoulder", "winter_mild": "winter_typical"}[weather],
                    config_overrides={})
    o = b["optimizer"]; p = o.model.params
    sun = [1.0] * K; want = [21.0] * K; emit = [1.0] * K
    if kind == "sun":
        sun = [4.0 if k % 3 == 0 else 0.3 for k in range(K)]
    if kind in ("mixed", "cool"):
        for k in range(K):
            if k % 4 == 1 or (K == 3 and k == 1):
                want[k] = 17.5
    if kind == "mixed":
        sun = [4.0 if k % 3 == 0 else 0.3 for k in range(K)]
    if kind == "small":
        emit[0] = 0.4
    gs = []
    for k in range(K):
        s = k == 0 if slab == "thick" else slab and k % 2 == 0
        big = 3.0 if slab == "thick" else 1.0
        gs.append(ZoneGroupSpec(
            f"g{k}", f"R{k}", thermal_mass_kwh_per_k=p.room_thermal_mass / K, ua_share=1.0, emitter_share=emit[k],
            emitter_kind="slab" if s else "direct", slab_mass_kwh_per_k=big * 5.0 / K if s else 0.0, slab_transfer_kw_per_k=1.6 / K if s else 0.0,
            solar_share=sun[k], area_share=1.0, comfort_day_c=want[k], comfort_night_c=want[k] - 1.0, comfort_min_c=want[k] - 2.0, comfort_max_c=want[k] + 2.0,
            adjacency=tuple((f"g{j}", 0.24 / K) for j in (k - 1, k + 1) if 0 <= j < K)))
    gs = tuple(gs)
    o.model.params = p = replace(p, zone_groups=gs, max_electrical_power=p.max_electrical_power * size)
    o.config = replace(o.config, zones=zone_comforts(gs))
    b["want"] = np.array(want); b["p"] = p
    b["ua_name"] = np.array(em.nzone_nameplate_uas(p)); b["ua_first"] = np.array([em.nzone_first_ua(p, g) for g in gs])
    sh = np.array(emit) / sum(emit); b["ua_law"] = np.minimum(b["ua_name"], b["ua_first"].sum() * sh)
    st = b["state"]
    from heatpump_optimizer.zone_groups import with_zone_temperatures
    b["state"] = st
    return b


def inputs(b, **k):
    return solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
                        precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START, **k)


def ruler(n=4):
    return [reference_solve()[1] for _ in range(n)]


class Clock:
    def __init__(s): reference_solve(); s.r = statistics.median(ruler(3)) / 1e3
    def pi(s, cpu): return cpu / s.r * PI


def settle(b, start=None):
    """Every room at its wanted temperature (the guest room 1 K over it: its neighbours are warmer), slabs 3 K over their air."""
    from heatpump_optimizer.zone_groups import with_zone_temperatures
    p = b["p"]; air = b["want"] + np.where(b["want"] < 20, 1.0, 0.0) if start is None else start
    b["state"] = with_zone_temperatures(p, b["state"], air, air + 3.0)
    return b


class House:
    """One day: today's plan, and what the law changes. All descents are the product's own."""
    def __init__(s, b, split="share", uas="name", band=1.0, floor=0.0, cop=True):
        s.b, s.o = b, b["optimizer"]; s.K = len(b["want"]); s.clk = Clock()
        s.conf = dict(split=split, uas=b["ua_" + uas], band=band, floor=floor, cop=cop, water_max=55.0)
        keep = {}
        orig = type(s.o)._solve_space_only
        def spy(self, h, ref): keep.update(h=h, ref=ref); return orig(self, h, ref)
        type(s.o)._solve_space_only = spy
        t = time.process_time(); s.res = s.o.optimize(inputs=inputs(b)); s.t_whole = time.process_time() - t
        type(s.o)._solve_space_only = orig
        s.h, s.ref, s.n = keep["h"], keep["ref"], keep["h"].n_steps
        s.today = np.asarray(s.res.power_schedule, float)
        s.blk = np.arange(s.n) * 4 // s.n
        s.free = np.full((4, s.K), 40.0)
        s.lo, s.hi = b["want"] + 0.5 * band, b["want"] + 2.0
    def on(s, c=None, **k):
        zp.TRIAL.clear()
        if c is not None:
            c = np.asarray(c, float); zp.TRIAL.update(s.conf, ceil=c[s.blk] if c.ndim == 2 else c[:, s.blk], **k)
    def J(s, x, c=None):
        s.on(c); v = float(s.ref.objective_batch(np.asarray(x)[None])[0]); s.on(); return v
    def quick(s, x, c=None, whole=False):
        """The quick solve of R13-QUICK-SOLVE's prototype: from the plan in hand alone, with the several-zone continuation."""
        s.on(c); keep = om._space_only_starts
        if not whole: om._space_only_starts = lambda *a, **k: [np.asarray(x, float)]
        t = time.process_time()
        try: r = s.o._solve_space_only(replace(s.h, extra_starts=(np.asarray(x, float),) if whole else None), s.ref)
        finally: om._space_only_starts = keep; s.on()
        assert not r.plan.status.startswith('failed'), r.plan.status
        return np.asarray(r.plan.space), float(r.plan.objective_value), time.process_time() - t
    def air(s, x, c=None, watch=None):
        s.on(c, **({} if watch is None else {"watch": watch}))
        r = s.o.model.simulate_trajectory_batch(s.h.initial_state, np.asarray(x)[None], s.ref.weather, dt_hours=s.h.dt, step_hours=s.h.step_hours)
        s.on(); return r["zone_air"][0]
    def ceilings(s, x, start, ctl=None, maxiter=60, stat=None):
        from scipy.optimize import minimize
        K = s.K; ctl = np.ones(K, bool) if ctl is None else ctl
        lo, hi = np.tile(np.where(ctl, s.lo, 40.0), 4), np.tile(np.where(ctl, s.hi, 40.0), 4)
        order = np.concatenate([np.arange(b * K, (b + 1) * K)[ctl] for b in (3, 2, 1, 0)]); e = 1e-3; g = [0]
        def f(z):
            g[0] += 1; rows = np.tile(z, (len(order) + 1, 1)); rows[np.arange(1, len(order) + 1), order] += e
            zp.TRIAL.clear(); zp.TRIAL.update(s.conf, ceil=rows.reshape(-1, 4, K)[:, s.blk])
            v = s.ref.objective_batch(np.tile(x, (len(rows), 1))); d = np.zeros(z.size); d[order] = (v[1:] - v[0]) / e
            return float(v[0]), d
        t = time.process_time()
        r = minimize(f, np.clip(np.asarray(start, float).ravel(), lo, hi), jac=True, method="L-BFGS-B", bounds=list(zip(lo, hi)),
                     options=dict(maxiter=maxiter, ftol=1e-6))
        s.on(); c = np.minimum(np.ceil(r.x / 0.5 - 1e-9) * 0.5, hi).reshape(4, K)
        if stat is not None: stat.update(grads=g[0], cpu=time.process_time() - t)
        return c, float(r.fun)
