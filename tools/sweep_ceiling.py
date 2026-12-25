#!/usr/bin/env python3
"""Where the unvalved flow ceiling (#4650) binds and what it is worth.
Reuses bench2: B arm and directlaw arm plans, both scored by the B judge.
Screen: (a) refused kWh replaying B's plan, (b) refused kW at the coldest and
mildest step of a full-power replay. Cells equal in min(flow, outlet) are one."""
import json, sys, itertools
import bench2 as b2

B, ARM = "<work>/B", "<work>/arms/directlaw"
BASES = ("winter_single_no_dhw", "shoulder", "winter_two_zone_no_dhw", "shoulder_two_zone")
CAP = 24


def cells():
    out = {}
    for base, f, d, o in itertools.product(BASES, (30, 35, 40, 45, 55), (15.0, 7.5, 30.0), (None, 35)):
        key = (base, min(f, o or f), d, o)
        out.setdefault(key, []).append(f)
    return out


def spec(key):
    base, ceil, d, o = key
    c = dict(flow_heat_c=float(ceil), emitter_design_delta_t=d)
    if o is not None:
        from heatpump_optimizer.flow_lift import charge_offset_priors
        c["pump_max_outlet_c"] = float(o)
        c["charge_offset_space_k"], c["charge_offset_dhw_k"] = charge_offset_priors(False, False, float(o))
    return (base, c, False)


def name(key, flows=None):
    base, ceil, d, o = key
    fl = "/".join(map(str, flows)) if flows else str(ceil)
    return f"{base}|flow{fl}|dT{d:g}|out{o or '-'}"


def specs_job(_):
    return {name(k): spec(k) for k in cells()}


def screen(job):
    """In a judge worker: refused kWh of B's plan, and of full power."""
    nm, (base, c, rk), arm = job
    import numpy as np
    from heatpump_optimizer import thermal_model as tm, valve_store as vs, zone_physics as zp
    G = b2.G
    G.pop("settle", None)
    b2._capture(base, (c, rk))
    opt = G["opt"]
    (h, weather, *_), _kw = G["settle"]
    model, n, dt = opt.model, h.n_steps, h.dt

    def replay(space, dhw):
        log = []
        real = vs.direct_excess_kw.__dict__.get("_plain", vs.direct_excess_kw)

        def w(*a):
            o = real(*a)
            log.append(float(np.sum(o)) * a[5])
            return o
        w._plain = real
        old = [(m, m.direct_excess_kw) for m in (tm, vs, zp)]
        for m, _f in old:
            m.direct_excess_kw = w
        try:
            def run(sp, hw):
                if model.params.dhw_enabled:
                    model.simulate_trajectory_with_dhw(h.initial_state, sp, hw, weather,
                                                       step_hours=h.step_hours, dt_hours=dt)
                else:
                    model.simulate_trajectory(h.initial_state, sp, weather, dt_hours=dt, step_hours=h.step_hours)
                return sum(log)
            return run(space, dhw), run, log
        finally:
            for m, f in old:
                m.direct_excess_kw = f

    p = arm["plan"]
    space = np.asarray(p["power_schedule"], float)
    dhw = np.asarray(p["dhw_power_schedule"] or np.zeros(n), float)
    a = replay(space, dhw)[0]
    # full power: refused by step, from prefix replays (the law logs no step index)
    out = np.asarray(G["golden"].make(**G["golden"].SCENARIOS[base])["outdoor"][:n], float)
    full = np.full(n, model.params.max_electrical_power)
    zero = np.zeros(n)

    def prefix(k):
        sp = np.where(np.arange(n) < k, full, 0.0)   # a pump at rest refuses nothing
        return replay(sp, zero)[0]
    cold, mild = int(np.argmin(out)), int(np.argmax(out))
    bc = prefix(cold + 1) - prefix(cold)
    bm = prefix(mild + 1) - prefix(mild)
    return nm, dict(a=a, b_cold=bc, b_mild=bm, b_total=prefix(n), pmax=model.params.max_electrical_power)


def main():
    cs = cells()
    with b2._pool(1, B, B, False) as ex:
        specs = ex.submit(specs_job, 0).result()
    with b2._pool(2, B, B, True) as ex:
        arms = dict(ex.map(b2._arm, [(n, s, 1) for n, s in specs.items()]))
    with b2._pool(2, B, B, False) as ex:
        sc = dict(ex.map(screen, [(n, specs[n], arms[n]) for n in specs]))
    binds = [k for k in cs if sc[name(k)]["a"] > 1e-6 or max(sc[name(k)]["b_cold"], sc[name(k)]["b_mild"]) > 1e-6]
    reach = lambda k: k[2] == 15.0 and k[3] is None
    order = sorted(binds, key=lambda k: (not reach(k), -sc[name(k)]["a"]))
    pick = order[:CAP]
    names = [name(k) for k in pick]
    with b2._pool(2, ARM, B, True) as ex:
        other = dict(ex.map(b2._arm, [(n, specs[n], 1) for n in names]))
    with b2._pool(2, B, B, False) as ex:
        jb = dict(ex.map(b2._judge, [(n, specs[n], arms[n]) for n in names]))
        jd = dict(ex.map(b2._judge, [(n, specs[n], other[n]) for n in names]))
        sd = dict(ex.map(screen, [(n, specs[n], other[n]) for n in names]))
    json.dump(dict(screen=sc, arms_b={n: arms[n] for n in specs}, b=jb, d=jd, sd=sd),
              open("<work>/res/sweep_ceiling.json", "w"))
    print(f"unique={len(cs)} grid={sum(map(len, cs.values()))} binds={len(binds)} solved={len(pick)}")
    print("SCREEN (a kWh / full-power coldest, mildest kWh)")
    for k in cs:
        s = sc[name(k)]
        print(f"{name(k, cs[k]):58} a={s['a']:.3f} bc={s['b_cold']:.3f} bm={s['b_mild']:.3f} full={s['b_total']:.1f}")
    print("SOLVED")
    for k, n in zip(pick, names):
        x, y = jb[n], jd[n]
        if "error" in x or "error" in y:
            print(n, "ERROR", x.get("error") or y.get("error"))
            continue
        px, py = x["plan"], y["plan"]
        tot = lambda p: [s + h for s, h in zip(p["power_schedule"], p["dhw_power_schedule"] or [0] * len(p["power_schedule"]))]
        diff = [q - r for q, r in zip(tot(py), tot(px))]
        print(f"{name(k, cs[k]):58} refB={sc[n]['a']:.2f} refD={sd[n]['a']:.2f} costB={x['cost']:.3f} costD={y['cost']:.3f} "
              f"d%={100*(y['cost']-x['cost'])/abs(x['cost']):+.2f} coldB={x['cold_dh']:.2f} coldD={y['cold_dh']:.2f} "
              f"kwhB={x['kwh']:.2f} kwhD={y['kwh']:.2f} absdkWh={sum(map(abs, diff))*0.25:.2f} maxdkW={max(map(abs, diff)):.2f} "
              f"same={x['hash']==y['hash']} errB={x['replay_err']:.1e} errD={y['replay_err']:.2f}")
    print("LEFT_OUT", [name(k, cs[k]) for k in order[CAP:]])


if __name__ == "__main__":
    main()
