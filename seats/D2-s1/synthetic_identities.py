"""D2.M1 batch-parity (7 inputs) and buffer-cap-rate (5 layouts), plus first-law and monotone fuzz over plant options
the golden scenarios leave at their defaults (part-load derate, outlet ceiling, tank coupling, charge below, zones).

Metric: parity = count of (case, track, step) where a chain of simulate_step / the coupled walk differs from
simulate_trajectory_batch in any bit. cap = max K a tank opened above buffer_max_temp departs from its physical
cooling (state clamp would delete heat), and max K a tank opened below ends above it.
made = least change of the heat both legs make, kW, for +0.25 kW of hot water under a part-load derate.
fuzz = first-law residual kWh and most negative change of all stores' heat, kWh, after +0.25 kW.
Run (export root): PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D2/s1/synthetic_identities.py [--perturb parity|cap|exact] [--part parity|cap|fuzz|made]
Expected: cap 0; parity_two_zone 0; parity_one_zone > 0 (finding D2-s1-01), and 0 under --perturb exact, which returns a
one-zone house's temperature as it is, not (c*T)/c. --perturb parity / cap drives its own number up.
Key: delivered temperatures, never an input. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64, 4 vCPU.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, resource, sys, time
from dataclasses import replace
sys.path[:0] = ["tests", os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import golden_identities as G
from golden_identities import TM, VS, ZG, ZP
from heatpump_optimizer import const
from profiles import house

N, DT = 24, 0.25


def params_of(two=False, dhw=False, valve="none", wood=False, joined=False, layout=None, **over):
    cfg = house(two_zone=two, dhw=dhw, mixing_valve_mode=valve)
    if layout:
        cfg[const.CONF_TOPOLOGY_LAYOUT] = layout
    if wood:
        cfg.update({const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top", const.CONF_WOOD_TANK_VOLUME: 300.0})
    if joined:
        cfg.update({const.CONF_TANK_COUPLING: const.TANK_COUPLING_JOINED, const.CONF_PUMP_INLET: const.PUMP_INLET_JOINING_PIPE})
    attrs = {k[2:]: over.pop(k) for k in list(over) if k.startswith("p_")}
    cfg.update(over)
    p = TM.ThermalParameters.from_config(cfg)
    p.dhw_enabled = dhw
    for k, v in attrs.items():
        assert hasattr(p, k), k
        setattr(p, k, v)
    return p


def world(rng, wood=False, ext=False, sun=False):
    ot = rng.uniform(-18, 12, N)
    return TM.WeatherSeries(outdoor_temps=ot, wind_speeds=rng.uniform(0, 12, N), precipitation=rng.uniform(0, 2, N) * (rng.random(N) < .3),
                            solar_radiation=rng.uniform(0, 600, N) if sun else np.zeros(N),
                            external_heat_kw=rng.uniform(0, 8, N) if ext or wood else None, humidity=rng.uniform(50, 98, N))


def opening(rng, wood):
    return TM.ThermalState(room_temperature=rng.uniform(16, 24), slab_temperature=rng.uniform(18, 32), outdoor_temperature=0.0,
                           upper_floor_temperature=rng.uniform(16, 24), lower_floor_temperature=rng.uniform(16, 24), buffer_tank_temperature=rng.uniform(22, 68),
                           dhw_temperature=rng.uniform(15, 62), wood_tank_temperature=rng.uniform(25, 90) if wood else None)


VALVES = [dict(two=t, valve=v) for t in (False, True) for v in ("manual", "smart_read")]
EXTRA = [dict(), dict(p_cop_partload_derate=0.2), dict(p_pump_max_outlet_c=48.0), dict(buffer_tank_volume=35.0), dict(p_cop_flow_carnot=True)]
INPUTS = {
    "space_only": [dict(two=t, **e) for t in (False, True) for e in EXTRA],
    "dhw": [dict(two=t, dhw=True, valve=v, **e) for t in (False, True) for v in ("none", "manual") for e in EXTRA],
    "valve": [dict(v, **e) for v in VALVES for e in EXTRA] + [dict(two=True, valve="manual", layout="valve_upper_direct_slab", **e) for e in EXTRA],
    "wood": [dict(two=True, valve="manual", wood=True, joined=j, **e) for j in (False, True) for e in EXTRA],
    "coil": [dict(two=True, dhw=True, valve="manual", wood=True, joined=j, dhw_wood_coil_enabled=True, **e) for j in (False, True) for e in EXTRA],
    "external_heat": [dict(two=t, valve=v, **e) for t in (False, True) for v in ("none", "manual") for e in EXTRA],
    "pv": [dict(two=t, valve=v, **e) for t in (False, True) for v in ("none", "manual") for e in EXTRA],
}


def differing(a, b):
    return int(np.count_nonzero(np.asarray(a, float) != np.asarray(b, float)))


def parity(rng):
    rows = {}; walk_bad = 0; worst_gap = 0.0; by_zone = {1: 0, 2: 0}
    for name, cases in INPUTS.items():
        bad = steps = 0
        gap = 0.0
        first = ""
        for case in cases:
            m = TM.ThermalModel(params_of(**case)); p = m.params
            assert (name != "coil") or p.dhw_coil_active
            wood = bool(case.get("wood"))
            for _ in range(3):
                st, wx = opening(rng, wood), world(rng, wood, name == "external_heat", name == "pv")
                tap = rng.uniform(0.2, 2.0, N)
                sp = rng.uniform(0, 4, (3, N)) * (rng.random((3, N)) < .7)
                dw = rng.uniform(0, 3, N) * (rng.random(N) < .4) if case.get("dhw") else np.zeros(N)
                vt = rng.uniform(22, 45, N) if name == "valve" else None
                run = m.simulate_trajectory_batch(st, sp, replace(wx, dhw_power_kw=dw), dt_hours=DT, valve_targets=vt)
                ends = m.simulate_trajectory_batch(st, sp, replace(wx, dhw_power_kw=dw), dt_hours=DT, valve_targets=vt, full_tracks=False)
                for r in range(3):
                    s, tr = st, [st]
                    for i in range(N):
                        s = m.simulate_step(s, sp[r, i], wx.outdoor_temps[i], wx.wind_speeds[i], wx.precipitation[i], wx.solar_radiation[i], DT,
                                            0.0 if wx.external_heat_kw is None else wx.external_heat_kw[i], None if vt is None else vt[i], wx.humidity[i], level_kw=sp[r, i] + dw[i])
                        tr.append(s)
                    fields = {"room": "room_temperature", "slab": "slab_temperature", "upper": "upper_floor_temperature", "lower": "lower_floor_temperature", "buffer": "buffer_tank_temperature"}
                    if p.two_zone_enabled is False:
                        fields = {k: v for k, v in fields.items() if k not in ("upper", "lower")}
                    if wood:
                        fields["wood"] = "wood_tank_temperature"
                    if name == "coil":
                        d = m.simulate_trajectory_with_dhw(st, sp[r], dw, replace(wx, dhw_power_kw=None), dt_hours=DT, dhw_draw_rates=tap)
                        # the coil drains the wood tank between steps, which no batch models: the batch must match a walk whose draw is 0
                        z = m.simulate_trajectory_with_dhw(st, sp[r], dw, replace(wx, dhw_power_kw=None), dt_hours=DT, dhw_draw_rates=np.zeros(N))
                        got = {k: getattr(z, k) for k in fields}
                        assert differing(d.wood, z.wood) > 0
                    elif name == "dhw":
                        z = m.simulate_trajectory_with_dhw(st, sp[r], dw, wx, dt_hours=DT)
                        got = {k: getattr(z, k) for k in fields}
                        # a combi store whose charge also lands below: the published walk steps scalar, the objective batch
                        if p.buffer_is_store:
                            p.dhw_charge_below = 0.4
                            o = np.zeros(N)
                            c = m.simulate_trajectory_with_dhw(st, sp[r], o, wx, dt_hours=DT)
                            q = m.simulate_trajectory_batch(st, sp[r:r + 1], wx, dt_hours=DT)
                            p.dhw_charge_below = 0.0
                            for k in fields:
                                diff = np.abs(np.asarray(getattr(c, k)) - q[k][0]); walk_bad += int((diff > 0).sum()); gap = max(gap, float(diff.max()))
                    else:
                        got = {k: [getattr(x, f) for x in tr] for k, f in fields.items()}
                    for k, f in fields.items():
                        q = differing([getattr(x, f) for x in tr][1:], run[k][r][1:]) + differing(got[k][1:], run[k][r][1:]) + differing([run[k][r][-1]], [ends[k][r][-1]])
                        steps += 2 * N + 1
                        if q and not first:
                            first = f"{case}:{k}"
                        bad += q; by_zone[2 if case.get('two') else 1] += q
                        gap = max(gap, float(np.abs(np.asarray([getattr(x, f) for x in tr][1:]) - run[k][r][1:]).max()))
        rows[name] = bad; worst_gap = max(worst_gap, gap)
        print(f"CELL batch-parity input={name} cases={len(cases)} compared={steps} differing={bad} max_gap={gap:.1e} K {first}", flush=True)
    print(f"RESULT parity_cells={len(rows)} count")
    print(f"RESULT parity_one_zone_differing={by_zone[1]} count\nRESULT parity_two_zone_differing={by_zone[2]} count")
    print(f"RESULT parity_combi_walk_differing={walk_bad} count\nRESULT parity_max_gap={worst_gap:.3e} K")
    print(f"RESULT parity_bits_differing={sum(rows.values())} count")


LAYOUTS = {
    "no_valve": [dict(two=t) for t in (False, True)],
    "single_tank_valve": VALVES,
    "slab_shunt": [dict(two=t, valve=v, layout="slab_shunt") for t in (False, True) for v in ("none", "manual")],
    "two_tank_4way": [dict(two=True, valve="manual", wood=True, joined=j) for j in (False, True)],
    "valve_upper_direct_slab": [dict(two=True, valve="manual", layout="valve_upper_direct_slab")],
}


def cap(rng):
    worst = 0.0
    for name, cases in LAYOUTS.items():
        above = below = passive = 0.0; resolved = set(); n = 0
        for case in cases:
            for volume in (35.0, 200.0, 750.0):
                p = params_of(**{**case, "buffer_tank_volume": volume, "buffer_max_temperature": 60.0}); m = TM.ThermalModel(p)
                resolved.add(p.topology_layout)
                wood = bool(case.get("wood"))
                for t0 in (30.0, 55.0, 59.9, 60.0, 60.5, 70.0, 85.0):
                    for power in (0.0, 3.0, 6.0):
                        for room in (21.0, 80.0):  # an 80 C node draws nothing: the tank's own balance alone
                            st = TM.ThermalState(room_temperature=room, slab_temperature=room, outdoor_temperature=0.0, upper_floor_temperature=room,
                                                 lower_floor_temperature=room, buffer_tank_temperature=t0, dhw_temperature=50.0, wood_tank_temperature=t0 if wood else None)
                            out = m.simulate_step(st, power, 0.0, dt_hours=DT).buffer_tank_temperature; n += 1
                            if t0 <= 60.0:
                                below = max(below, out - 60.0)
                                continue
                            above = max(above, out - t0)  # above the cap it never rises
                            if room == 80.0 and name != "two_tank_4way":  # and falls no faster than the standing loss alone takes it
                                loss = p.buffer_tank_heat_loss_coefficient * (t0 - p.buffer_room_temp) / VS.buffer_capacity(p) * DT
                                if t0 <= 80.0:
                                    passive = max(passive, (t0 - loss) - out)
        worst = max(worst, above, below, passive)
        print(f"CELL buffer-cap-rate layout={name} resolves_to={sorted(resolved)} steps={n} rose_above_cap={below:.2e} rose_when_over={above:.2e} dragged_down={passive:.2e} K", flush=True)
    print(f"RESULT cap_cells={len(LAYOUTS)} count")
    print(f"RESULT cap_worst={worst:.3e} K")


def fuzz(rng):
    lev_worst = 0.0; e_worst = m_worst = 0.0; count = 0; where = ""; ewhere = ""
    for name, cases in INPUTS.items():
        for case in cases:
            for below in ((0.0, 0.4) if case.get("dhw") else (0.0,)):
                p = params_of(**case); p.dhw_charge_below = 0.0; m = TM.ThermalModel(p)
                z = ZG.zone_arrays(p.zones); slabs = np.flatnonzero(z.is_slab)
                caps = {f"node{i}": v for i, v in enumerate(np.concatenate([z.c_air, z.c_slab[slabs]]))}
                caps |= {"buffer": VS.buffer_capacity(p), "dhw": p.dhw_tank_thermal_mass, "wood": p.wood_tank_thermal_mass}
                for _ in range(4):
                    st, wx = opening(rng, bool(case.get("wood"))), world(rng, bool(case.get("wood")), True, True)
                    for i in range(0, N, 3):
                        sp, dw = float(rng.uniform(0, 4)), float(rng.uniform(0, 2)) if case.get("dhw") else 0.0
                        r, _, _ = G.energy(m, st, sp, dw, wx, {}, i)
                        count += 1
                        if abs(r) > e_worst:
                            e_worst, ewhere = abs(r), f"{name}:{case}"
                        p.dhw_charge_below = below
                        for leg in (("space", "dhw") if case.get("dhw") else ("space",)):
                            a = G.stores(p, G.step(m, st, sp, dw, wx, {}, i, DT), slabs)
                            b = G.stores(p, G.step(m, st, sp + .25 * (leg == "space"), dw + .25 * (leg == "dhw"), wx, {}, i, DT), slabs)
                            d = sum(caps[k] * (b[k] - a[k]) for k in a)
                            if case.get("p_cop_partload_derate"):  # both legs share one compressor level: +dw lowers the space leg's COP too
                                lev_worst = min(lev_worst, d); continue
                            if d < m_worst:
                                m_worst, where = d, f"{name}:{case}:{leg} below={below} sp={sp:.2f} dw={dw:.2f} st={ {k: round(float(v), 1) for k, v in G.stores(p, st, slabs).items()} } d={ {k: round(float(b[k] - a[k]), 5) for k in a} }"
                        p.dhw_charge_below = 0.0
    print(f"RESULT fuzz_steps={count} count\nRESULT fuzz_energy_residual_max={e_worst:.3e} kWh  ({ewhere})\nRESULT fuzz_monotone_total_worst={m_worst:.3e} kWh  ({where})\nRESULT fuzz_monotone_total_worst_partload={lev_worst:.3e} kWh")


def made(rng):
    """Heat both legs make, kW, against +0.25 kW of hot water at one compressor level with a part-load derate."""
    least, n = 0.0, 0
    for case in (dict(dhw=True), dict(dhw=True, valve="manual"), dict(two=True, dhw=True, valve="manual")):
        p = params_of(**case, p_cop_partload_derate=0.2); m = TM.ThermalModel(p)
        for _ in range(4000):
            out, tank, buf, sp, dw = rng.uniform(-18, 12), rng.uniform(15, p.dhw_hard_max_temp), rng.uniform(22, 60), rng.uniform(0, 4), rng.uniform(0, 2)
            cop = m.marginal_cop(out, "buffer", buf if case.get("valve") else None)
            heat = lambda w: TM.dhw_charge_kw(m, tank, w, out, None, sp + w) + float(TM.delivered_heat_kw(p, cop, sp, sp + w))
            least, n = min(least, heat(dw + 0.25) - heat(dw)), n + 1
    print(f"RESULT made_heat_least_change={least:.3e} kW\nRESULT made_heat_samples={n} count")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--perturb"); ap.add_argument("--part")
    a = ap.parse_args()
    if a.perturb == "parity":
        real = ZP._step_valved_fast; ZP._step_valved_fast = lambda *k: replace(real(*k), buffer_tank_temperature=float(np.nextafter(real(*k).buffer_tank_temperature, 99.0)))
    if a.perturb == "exact":  # one group's temperature is the house's, not (c*T)/c
        real_h = ZG.house_temperatures

        def one(z, air, slab):
            r, u, l, s = real_h(z, air, slab)
            return (air[..., 0], u, l, slab[..., 0]) if len(z.c_air) == 1 else (r, u, l, s)
        ZG.house_temperatures = ZP.house_temperatures = one
    if a.perturb == "cap":
        real_c = VS.tank_charge_rate
        ZP.tank_charge_rate = lambda p, r, kw, t, c, h, x=None: (np.minimum(r, (p.buffer_max_temp - t) / h), np.zeros_like(t))
    c0, t0 = time.process_time(), time.thread_time()
    for part in ((a.part,) if a.part else ("parity", "cap", "fuzz", "made")):
        {"parity": parity, "cap": cap, "fuzz": fuzz, "made": made}[part](np.random.default_rng(13))
    print(f"RESULT thread_factor={(time.process_time() - c0) / max(time.thread_time() - t0, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")
