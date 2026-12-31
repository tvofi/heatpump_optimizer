"""D2.M1 on all 50 golden scenarios: energy-conservation, dt-invariance, power-monotone, store-bounds.

Metric: energy = max per-step |dE - (boundary inflow)*dt| kWh over the plan the solver returned, the
house nodes and their loss integral re-integrated by scipy expm (not production's eigen-operators),
every store (air, slab, buffer, wood, hot water) included, limit 1e-9.
dt = max over steps/stores of |T(1x60 min) - ref|, |T(4x15) - ref|, |T(16x3.75) - ref|, ref = 64 steps, constant
inputs; production sub-steps an hour itself, so the order is read between 4 and 16 steps: a cell fails where the
4x15 error is over 0.05 K and quartering the step does not at least halve it.
monotone = most negative change after +0.25 kW in one step (this step and the 16 after it) of any store, K, and of
all stores' heat together, kWh; behind a two-tank valve a hotter buffer blends in more of the cooler wood tank, so
there the wood tank alone may fall while the total rises.
bounds = K by which any store leaves its physical bounds along the returned plan (cold side: the coldest thing the
store has touched so far).
Run (export root): PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D2/s1/golden_identities.py [--perturb energy|dt|monotone|bounds] [--only a,b]
Expected: energy <= 1e-9, dt fails 0, monotone_total >= -1e-9 kWh, monotone K < 0 on the 3 two-tank cells' wood tank only, bounds 0; each --perturb arm makes its own number leave that.
Key: the delivered states production returns, never an input attribute.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64, 4 vCPU cloud box.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, inspect, resource, sys, time
from dataclasses import replace
from multiprocessing import Pool
sys.path[:0] = ["tests"]
import numpy as np
from scipy.linalg import expm
import golden
from heatpump_optimizer import optimizer as O, thermal_model as TM, valve_store as VS, zone_groups as ZG, zone_physics as ZP

DT = 0.25


def plan_of(name):
    """The solver's own returned plan with the model, state and weather its final walk used."""
    calls, out = [], {}
    walk, solve = TM.ThermalModel.simulate_trajectory_with_dhw, O.HeatPumpOptimizer.optimize
    batch = TM.ThermalModel.simulate_trajectory_batch
    walk_sig, batch_sig = inspect.signature(walk), inspect.signature(batch)

    names = ("valve_targets", "step_hours", "dhw_draw_rates")

    def spy_walk(self, *a, **k):
        b = walk_sig.bind(self, *a, **k).arguments
        calls.append((self, b["initial_state"], np.array(b["space_power_schedule"], float), np.array(b["dhw_power_schedule"], float),
                      b["weather"], {q: b[q] for q in names if b.get(q) is not None}))
        return walk(self, *a, **k)

    def spy_batch(self, *a, **k):
        b = batch_sig.bind(self, *a, **k).arguments
        pm = np.asarray(b["power_matrix"], float)
        if pm.shape[0] == 1:
            calls.append((self, b["initial_state"], pm[0].copy(), np.zeros(pm.shape[1]), b["weather"], {q: b[q] for q in names[:2] if b.get(q) is not None}))
        return batch(self, *a, **k)

    def spy_solve(self, *a, **k):
        out["r"] = solve(self, *a, **k); return out["r"]
    TM.ThermalModel.simulate_trajectory_with_dhw, TM.ThermalModel.simulate_trajectory_batch, O.HeatPumpOptimizer.optimize = spy_walk, spy_batch, spy_solve
    try:
        golden.capture(name, golden.SCENARIOS[name])
    finally:
        TM.ThermalModel.simulate_trajectory_with_dhw, TM.ThermalModel.simulate_trajectory_batch, O.HeatPumpOptimizer.optimize = walk, batch, solve
    r = out["r"]
    sp = np.asarray(r.power_schedule, float)
    dw = np.asarray(r.dhw_power_schedule, float) if r.dhw_power_schedule is not None and len(r.dhw_power_schedule) else np.zeros_like(sp)
    same = [c for c in calls if len(c[2]) == len(sp) and np.allclose(c[2], sp, atol=1e-9)]
    src = next((c for c in reversed(same) if np.allclose(c[3], dw, atol=1e-9)), (same or calls)[-1])
    m, st, _, _, wx, k = src
    return m, st, sp, dw, replace(wx, dhw_power_kw=None, store_below_kw=None), k, bool(same), r


def series(v, n, absent=0.0):
    return [absent] * n if v is None else list(np.asarray(v, float))


def exact(zones, u, x0, q_air, q_emit, places, tout, h):
    """Independent node step: expm of the node system augmented with the loss integral."""
    k, slabs = len(zones.c_air), np.flatnonzero(zones.is_slab)
    n = k + len(slabs)
    c = np.concatenate([zones.c_air, zones.c_slab[slabs]])
    g = np.zeros((n + 2, n + 2))
    for a in range(k):
        for b in range(k):
            if a != b:
                g[a, b] += zones.conductance[a, b]; g[a, a] -= zones.conductance[a, b]
        g[a, a] -= u[a]; g[a, n + 1] += u[a] * tout + q_air[a]
        g[n, a] = u[a]; g[n, n + 1] -= u[a] * tout
    for j, s in enumerate(slabs):
        g[s, s] -= zones.k_slab[s]; g[s, k + j] += zones.k_slab[s]
        g[k + j, k + j] -= zones.k_slab[s]; g[k + j, s] += zones.k_slab[s]
    for q, pl in zip(q_emit, places):
        g[pl, n + 1] += q
    g[:n] /= c[:, None]
    y = expm(g * h) @ np.concatenate([x0, [0.0, 1.0]])
    return y[:n], y[n], c


def nodes(p, st, slabs):
    air, slab = ZG.zone_temperatures(p, st)
    return np.concatenate([np.asarray(air, float), np.asarray(slab, float)[slabs]])


def stores(p, st, slabs):
    out = {f"node{i}": v for i, v in enumerate(nodes(p, st, slabs))}
    out["buffer"], out["dhw"] = st.buffer_tank_temperature, st.dhw_temperature
    if st.wood_tank_temperature is not None:
        out["wood"] = st.wood_tank_temperature
    return out


def step(m, st, sp, dw, wx, kw, i, dt, n=1):
    """n equal production steps of dt/n with step i's inputs, through the published walk itself."""
    pick = lambda v: None if v is None else np.repeat(np.asarray(v)[i:i + 1], n, axis=0)
    w = TM.WeatherSeries(**{f: pick(getattr(wx, f)) for f in ("outdoor_temps", "wind_speeds", "precipitation", "solar_radiation", "humidity", "external_heat_kw", "room_heat_kw")})
    hours = kw.get("step_hours")
    k = {"step_hours": pick(hours) if hours is not None else np.full(n, i * DT % 24.0)}
    for f in ("valve_targets", "dhw_draw_rates"):
        if kw.get(f) is not None:
            k[f] = pick(kw[f])
    end = TM.WalkTrail()
    m.simulate_trajectory_with_dhw(st, np.full(n, sp), np.full(n, dw), w, dt_hours=dt / n, trail=end, **k)
    return end.states[-1]


def energy(m, st, sp, dw, wx, kw, i):
    """Residual, kWh, of production step i, all stores."""
    p, z = m.params, ZG.zone_arrays(m.params.zones)
    slabs = np.flatnonzero(z.is_slab)
    rec, dh, coil = [], [], []
    rv, rq, rp, rs, rc, rb = ZP._valved_flows, ZP._direct_q_list, m._step_pump_heat, TM.store_step, TM.dhw_coil_debit, TM.buffer_charged

    def hv(p_, circ, rooms, node, buf, wood, two, pump, stp, h):
        f = rv(p_, circ, rooms, node, buf, wood, two, pump, stp, h)
        rec.append((np.asarray(f.emitter_kw)[:, 0].copy(), float(np.ravel(pump)[0]), float(np.ravel(f.refused)[0]),
                    float(np.ravel(f.wood_refused)[0]), float(np.ravel(f.source)[0]), float(buf[0]),
                    float(wood[0]) if two else None, h)); return f

    def hq(plant, x, pump, total, h, lim):
        q, ref = rq(plant, x, pump, total, h, lim); rec.append((np.array(q), pump, ref, 0.0, 0.0, st.buffer_tank_temperature, None, h)); return q, ref

    def hs(store, t, heat, draw, amb, h):
        r = rs(store, t, heat, draw, amb, h); dh.append((store, t, heat, draw, amb, r)); return r

    def hc(wood, inlet, mass, ckw, scale, h):
        r = rc(wood, inlet, mass, ckw, scale, h); coil.append((ckw * scale * h - r[1] * scale * h)); return r
    ZP._valved_flows, ZP._direct_q_list, TM.store_step, TM.dhw_coil_debit = hv, hq, hs, hc
    try:
        w = {f: getattr(wx, f) for f in ("outdoor_temps", "wind_speeds", "precipitation", "solar_radiation", "humidity", "external_heat_kw", "room_heat_kw")}
        g = lambda f, d=0.0: d if w[f] is None else w[f][i]
        level, hr = sp + dw, (float(kw["step_hours"][i]) if kw.get("step_hours") is not None else i * DT % 24.0)
        nxt = m.simulate_step(st, sp, float(g("outdoor_temps")), float(g("wind_speeds")), float(g("precipitation")), float(g("solar_radiation")), DT,
                              float(g("external_heat_kw")), None if kw.get("valve_targets") is None else kw["valve_targets"][i],
                              None if w["humidity"] is None else float(g("humidity")), hr if p.internal_gains_profile is not None else None, level_kw=level)
        nxt = replace(nxt)
        flows = list(rec)
        charge = TM.dhw_charge_kw(m, st.dhw_temperature, dw, float(g("outdoor_temps")), None if w["humidity"] is None else float(g("humidity")), level)
        rates = kw.get("dhw_draw_rates")
        nominal = float(rates[i]) if rates is not None else float(m.dhw_draw_rate(hr))
        if not p.dhw_enabled:
            nominal = 0.0 if rates is None else nominal
        d = nominal
        if p.dhw_coil_active:
            d = m.apply_dhw_coil(nxt, d, st.dhw_temperature, DT)
        nxt.dhw_temperature = m.simulate_dhw_step(st.dhw_temperature, charge, hr, DT, d)
    finally:
        ZP._valved_flows, ZP._direct_q_list, TM.store_step, TM.dhw_coil_debit = rv, rq, rs, rc
    u = ZG.zone_loss(m, [float(g("wind_speeds"))], [float(g("precipitation"))])[0]
    gains = m.internal_gains_at(hr if p.internal_gains_profile is not None else None)
    free = m.compute_solar_gain(float(g("solar_radiation"))) * z.solar_share + gains * z.area_share
    plant = ZP._prepared_plant(m, m._emitter_factor)
    x, inflow = nodes(p, st, slabs), 0.0
    x_open, ext = x.copy(), max(0.0, float(g("external_heat_kw")))
    c_buf = VS.buffer_capacity(p)
    for q, pump, ref, wref, src, buf, wood, h in flows:
        x, loss, c = exact(z, u, x, free, q, plant.places, float(g("outdoor_temps")), h)
        inflow += (pump + ext + src + free.sum() - ref - wref - p.buffer_tank_heat_loss_coefficient * (buf - p.buffer_room_temp)) * h - loss
        if wood is not None:
            inflow -= p.wood_tank_heat_loss_coefficient * (wood - p.tank_room_temp) * h
    x_end = nodes(p, nxt, slabs)
    de = float(c @ (x_end - x_open)) + c_buf * (nxt.buffer_tank_temperature - st.buffer_tank_temperature)
    if flows[0][6] is not None:
        de += p.wood_tank_thermal_mass * (nxt.wood_tank_temperature - st.wood_tank_temperature)
        inflow -= sum(coil)
    # `heat` is what the store was given: a pump at its outlet ceiling makes less than `charge`
    s, t, heat, _, amb, (t2, refused, inj, debit) = dh[-1]
    tap = TM.dhw_draw_scale(s.tap_temp_for_store(t), s.inlet_c) * nominal
    if s.capacity_kwh_per_c > 0:
        de += s.capacity_kwh_per_c * (t2 - t)
        # what leaves at the tap is the nominal draw on the tap's own scale; the coil's part came out of the wood tank
        inflow += (heat - s.ua_kw_per_c * (t - amb) - refused + inj) * DT - (tap * DT - sum(coil))
    return de - inflow, float(np.abs(x - x_end).max()), len(flows)


def bounds(p, st0, st, wmin, nmin):
    """K outside: hot side the store's own ceiling (or where it opened), cold side the coldest thing it touches."""
    slabs = np.flatnonzero(ZG.zone_arrays(p.zones).is_slab)
    a, b = stores(p, st0, slabs), stores(p, st, slabs)
    hot = {"buffer": p.buffer_max_temp, "wood": 95.0, "dhw": p.dhw_hard_max_temp}
    cold = {"buffer": min(p.buffer_room_temp, nmin),
            "wood": min(p.tank_room_temp, p.dhw_inlet_reference), "dhw": min(p.dhw_inlet_reference, p.dhw_store.ambient_c)}
    worst = 0.0
    for k, v in b.items():
        hi = max(hot.get(k, p.flow_heat_c), a[k]); lo = min(cold.get(k, wmin), a[k])
        worst = max(worst, v - hi, lo - v)
    return worst


def perturb(kind):
    if kind == "energy":
        real = ZP.step_nodes; ZP.step_nodes = lambda law, dr, rise: real(law, dr, rise) + 1e-6
    elif kind == "dt":
        real = ZP._PreparedPlant.step_mats
        ZP._PreparedPlant.step_mats = lambda s, u, dt: (real(s, u, 0.25)[0], real(s, u, 0.25)[1])
        r2 = ZP._PreparedPlant.horizon_ops
        ZP._PreparedPlant.horizon_ops = lambda s, m, w, n, dt: r2(s, m, w, n, 0.25)
    elif kind == "monotone":
        real = TM.delivered_heat_kw; TM.delivered_heat_kw = lambda p, c, e, *a, **k: real(p, c, e, *a, **k) * (1.0 - 0.2 * e)
    elif kind == "bounds":
        VS_ = ZP.tank_charge_rate; ZP.tank_charge_rate = lambda p, r, *a: (r + 40.0, 0.0)
        s = TM.store_step
        TM.store_step = lambda st, t, h, d, a, dt: (t + 5.0, 0.0, 0.0, 0.0)


def cell(arg):
    name, kind = arg
    c0, t0 = time.process_time(), time.thread_time()
    m, st, sp, dw, wx, kw, matched, res = plan_of(name)
    if kind:
        perturb(kind); m._prepared_plant = None
    p, n = m.params, len(sp)
    slabs = np.flatnonzero(ZG.zone_arrays(p.zones).is_slab)
    trail = TM.WalkTrail()
    # the trail of the coupled walk keeps every state; the uncoupled one keeps the end, so step it
    states = [st]
    for i in range(n):
        states.append(step(m, states[-1], sp[i], dw[i], wx, kw, i, DT))
    pub = np.asarray(res.room_temp_trajectory, float)
    track = float(np.abs(pub - [s.room_temperature for s in states]).max()) if len(pub) == n + 1 else float("nan")
    e_max = node_max = 0.0
    e60 = e15 = 0.0; dt_bad = 0; dt_cells = 0
    nmin = float(nodes(p, st, slabs).min()); mono_e = 0.0; e4 = 0.0
    mono = 0.0; mono_at = ""; bnd = 0.0
    tmin = float(min(np.min(wx.outdoor_temps), 5.0))
    for i in range(n):
        r, nd, _ = energy(m, states[i], sp[i], dw[i], wx, kw, i)
        e_max, node_max = max(e_max, abs(r)), max(node_max, nd)
        nmin = min(nmin, float(nodes(p, states[i + 1], slabs).min()))
        bnd = max(bnd, bounds(p, st, states[i + 1], tmin, nmin))
    for i in range(0, n, 4):
        a = [stores(p, step(m, states[i], sp[i], dw[i], wx, kw, i, 1.0, q), slabs) for q in (1, 4, 16, 64)]
        for k in a[0]:
            x60, x15 = abs(a[0][k] - a[3][k]), abs(a[1][k] - a[3][k]); x4 = abs(a[2][k] - a[3][k])
            dt_cells += 1
            e60, e15, e4 = max(e60, x60), max(e15, x15), max(e4, x4)
            dt_bad += x15 > 0.05 and x4 > 0.5 * x15
    z = ZG.zone_arrays(p.zones)
    caps = {f"node{i}": v for i, v in enumerate(np.concatenate([z.c_air, z.c_slab[slabs]]))}
    caps |= {"buffer": VS.buffer_capacity(p), "dhw": p.dhw_tank_thermal_mass, "wood": p.wood_tank_thermal_mass}
    for i in range(0, n, max(1, n // 24)):
        for leg in ("space", "dhw"):
            if leg == "dhw" and not p.dhw_enabled:
                continue
            up = step(m, states[i], sp[i] + 0.25 * (leg == "space"), dw[i] + 0.25 * (leg == "dhw"), wx, kw, i, DT)
            for j in range(i + 1, min(n, i + 17) + 1):
                base, more = stores(p, states[j], slabs), stores(p, up, slabs)
                mono_e = min(mono_e, sum(caps[k] * (more[k] - base[k]) for k in base))
                for k in base:
                    if more[k] - base[k] < mono:
                        mono, mono_at = more[k] - base[k], f"{leg}@{i}->{j}:{k}"
                if j < n:
                    up = step(m, up, sp[j], dw[j], wx, kw, j, DT)
    return dict(name=name, matched=matched, track=track, energy=e_max, node=node_max, e60=e60, e15=e15, dt_bad=dt_bad, dt_cells=dt_cells, mono_e=mono_e, e4=e4, tf=(time.process_time() - c0) / max(time.thread_time() - t0, 1e-9), mono=mono, mono_at=mono_at, bounds=bnd, steps=n)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--perturb"); ap.add_argument("--only"); ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    names = a.only.split(",") if a.only else list(golden.SCENARIOS)
    with Pool(a.jobs, maxtasksperchild=1) as pool:
        rows = []
        for r in pool.imap_unordered(cell, [(x, a.perturb) for x in names], chunksize=1):
            rows.append(r)
            print("CELL {name} matched={matched} track={track:.1e} energy={energy:.2e} node={node:.1e} dt60={e60:.3f} dt15={e15:.3f} dt3.75={e4:.3f} dt_bad={dt_bad}/{dt_cells} mono={mono:.2e} {mono_at} mono_total={mono_e:.2e} bounds={bounds:.2e} steps={steps}".format(**r), flush=True)
    print(f"RESULT cells={len(rows)} count")
    print(f"RESULT energy_residual_max={max(r['energy'] for r in rows):.3e} kWh")
    print(f"RESULT energy_cells_over_1e-9={sum(r['energy'] > 1e-9 for r in rows)} count")
    print(f"RESULT dt_error_60min_max={max(r['e60'] for r in rows):.4f} K")
    print(f"RESULT dt_error_4x15min_max={max(r['e15'] for r in rows):.4f} K")
    print(f"RESULT dt_cells_not_converging={sum(r['dt_bad'] > 0 for r in rows)} count")
    print(f"RESULT monotone_worst={min(r['mono'] for r in rows):.3e} K")
    print(f"RESULT monotone_cells_failing={sum(r['mono'] < -1e-9 for r in rows)} count")
    print(f"RESULT monotone_total_worst={min(r['mono_e'] for r in rows):.3e} kWh")
    print(f"RESULT monotone_total_cells_failing={sum(r['mono_e'] < -1e-9 for r in rows)} count")
    print(f"RESULT bounds_worst={max(r['bounds'] for r in rows):.3e} K")
    print(f"RESULT thread_factor={max(r['tf'] for r in rows):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_CHILDREN).ru_nswap}")
