#!/usr/bin/env python3
"""D2 M1 dt-invariance: one 1 h step against four 15-minute steps (and the
refinement ladder 1, 1/2, ..., 1/64 h against a Richardson reference at
1/1024 h), under held inputs, for every golden scenario in tests/golden.py.

Metric (one line): per store s, D_s = X_s(1 x 1 h) - X_s(4 x 0.25 h) and
e_s(h) = X_s(h-ladder) - X_s(ref), with inputs (power, DHW power, weather,
external heat, valve target, draw rate, hour) held at golden step k's values;
observed order p (reported) = log|e| ratio over the two finest distinct
effective steps h/n_sub.  Stores: room, slab, upper, lower, buffer, wood, dhw
(K), plus the per-step ledgers over the hour (kWh = sum kW*dt): buffer
refused (batch and scalar), wood refused, DHW refused, DHW floor-injected,
DHW draw.  Operating points: 12 golden steps k per scenario (stride n//12) on
the recorded plan's 15-minute walk, each with three power arms (plan, off,
nameplate max), plus at k=0 two clamp arms (every store 1 K under its cap at
max power; DHW 1 K above its floor and the buffer 0.5 K above the zones, off).

Integrator (read from the code, thermal_model.py:_simulate_step_single /
_simulate_step_two_zone / store_step): explicit (forward) Euler, first order,
with a stability sub-division n_sub = ceil(worst_rate*dt/EULER_MONOTONE_MAX_RATIO)
(_substeps_and_loss).  Expected: |e(h)| ~ C*h, so p -> 1 and
D ~ 0.75*e(1h).  Verdict per cell: HELD when, for every store/ledger, operating
point and power arm, (A) K = |e|/h_eff at h = 1/64 is <= 4x K at h = 1/4 or
1/8 (h_eff = h/n_sub), or |e(1/64)| <= 1 mK (1 Wh for ledgers), and the
reference pair's constant |X(1/512)-X(1/1024)|*1024 is <= 4x the larger of
C_f and max K (or the pair differs by <= 1e-7), and (B)
|D| <= max(5e-3, 6*C_f), C_f = max over h <= 1/4 of |e(h)|/h (the fine-level
first-order constant, 8x slack; 5 mK / 5 Wh floor), or e(h) == 0 for every h <= 1/8 (a clamp
binding only on an overshooting coarse step); VIOLATED otherwise (an O(1)
term: a term not scaled by dt, a per-step clamp, a step-count-dependent cap).

Paths driven: ThermalModel.simulate_trajectory_with_dhw (-> simulate_step,
simulate_dhw_step/store_step, apply_dhw_coil: the published walk),
ThermalModel.simulate_trajectory_batch (the solver's objective),
ThermalModel.simulate_dhw_only/extend_dhw_temps (the DHW planner), and a
scalar loop of ThermalModel.simulate_step + simulate_dhw_step + apply_dhw_coil
reading the _step_* ledgers.

Perturbation (--perturb): ThermalModel.simulate_step is wrapped in memory so
that every call adds 0.01 K to the room/upper/lower state regardless of
dt_hours (a deliberately un-scaled per-step term).  Expected: the cells move
from HELD to VIOLATED (the error no longer decays: e(1/64) grows with the
step count; the batch rows do not call simulate_step and stay put).  Null control: the same wrapper with an increment of 0.01*dt K
(scaled by dt): cells stay HELD.

Command (from the repository root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/dt_dt_invariance.py [--perturb|--null] [--only NAME]
Expected value: RESULT cells_violated=0 at baseline (+-0), 50 under --perturb,
0 under --null.
Baseline sha: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.  Machine: shared Linux
sandbox, numpy pinned to one thread.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import copy  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from dataclasses import replace  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import numpy as np  # noqa: E402

import golden  # noqa: E402
from heatpump_optimizer import thermal_model as tm  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries  # noqa: E402

LADDER = [1.0, 0.5, 0.25, 0.125, 0.0625, 1.0 / 32, 1.0 / 64]
REF_H = (1.0 / 512, 1.0 / 1024)
STORES = ["room", "slab", "upper", "lower", "buffer", "wood", "dhw"]
EXACT = 1e-9


def held_walk(model, state, k, h, inp):
    """All three paths over one hour in steps of h with inputs held at step k."""
    m = int(round(1.0 / h))
    rep = lambda a: None if a is None else np.full(m, float(a[k]))  # noqa: E731
    ws = WeatherSeries(
        outdoor_temps=rep(inp["outdoor"]), wind_speeds=rep(inp["wind"]),
        precipitation=rep(inp["rain"]), solar_radiation=rep(inp["solar"]),
        humidity=None, external_heat_kw=rep(inp["ext"]),
    )
    space = np.full(m, inp["space"])
    dhw = np.full(m, inp["dhw"])
    hours = np.full(m, inp["hours"][k])
    draws = np.full(m, inp["draws"][k])
    vt = rep(inp["vt"])
    end = []
    walk = model.simulate_trajectory_with_dhw(
        initial_state=copy.deepcopy(state), space_power_schedule=space,
        dhw_power_schedule=dhw, weather=ws, step_hours=hours, dt_hours=h,
        dhw_draw_rates=draws, valve_targets=vt, end_state=end,
    )
    room, slab, upper, lower, dhw_t, buf, wood, _ = walk
    out = {"walk": {"room": room[-1], "slab": slab[-1], "upper": upper[-1],
                    "lower": lower[-1], "buffer": buf[-1],
                    "wood": None if wood is None else wood[-1], "dhw": dhw_t[-1]}}
    b = model.simulate_trajectory_batch(
        copy.deepcopy(state), space[None, :], ws, dt_hours=h, valve_targets=vt,
        step_hours=hours)
    out["batch"] = {s: (None if b[s] is None else float(b[s][0, -1]))
                    for s in ["room", "slab", "upper", "lower", "buffer", "wood"]}
    out["batch"]["refused_kwh"] = float(np.sum(b["refused"][0]) * h)
    # Scalar path with every per-step ledger: simulate_step + simulate_dhw_step
    # (+ apply_dhw_coil), booking refused/injected heat as kWh over the hour.
    st = copy.deepcopy(state)
    led = dict(buf_refused_kwh=0.0, wood_refused_kwh=0.0, dhw_refused_kwh=0.0,
               dhw_injected_kwh=0.0, dhw_draw_kwh=0.0)
    p = model.params
    for _ in range(m):
        st = model.simulate_step(
            st, inp["space"], float(ws.outdoor_temps[0]), float(ws.wind_speeds[0]),
            float(ws.precipitation[0]), float(ws.solar_radiation[0]), h,
            0.0 if inp["ext"] is None else float(inp["ext"][k]),
            None if vt is None else float(vt[0]))
        led["buf_refused_kwh"] += model._step_buffer_refused * h
        led["wood_refused_kwh"] += model._step_wood_refused * h
        if p.dhw_enabled and not p.dhw_store.combi:
            d_i = float(draws[0])
            if p.dhw_coil_active and st.wood_tank_temperature is not None:
                d_i = model.apply_dhw_coil(st, d_i, st.dhw_temperature, h)
            st.dhw_temperature = model.simulate_dhw_step(
                st.dhw_temperature,
                tm.dhw_charge_kw(model, st.dhw_temperature, inp["dhw"], float(ws.outdoor_temps[0])),
                float(hours[0]), h, d_i)
            led["dhw_refused_kwh"] += model._step_dhw_refused * h
            led["dhw_injected_kwh"] += model._step_dhw_floor_injected * h
            led["dhw_draw_kwh"] += model._step_dhw_draw_kw * h
    out["step"] = {"room": st.room_temperature, "slab": st.slab_temperature,
                   "upper": st.upper_floor_temperature, "lower": st.lower_floor_temperature,
                   "buffer": st.buffer_tank_temperature, "wood": st.wood_tank_temperature,
                   "dhw": st.dhw_temperature if p.dhw_enabled and not p.dhw_store.combi else None,
                   **led}
    if model.params.dhw_enabled and not model.params.dhw_store.combi:
        d = model.simulate_dhw_only(state.dhw_temperature, dhw, ws.outdoor_temps,
                                    draws, dt_hours=h)
        out["dhw_only"] = {"dhw": float(d[-1])}
    return out


def flat(o):
    return {f"{p}.{s}": v for p, d in o.items() for s, v in d.items() if v is not None}


def run_scenario(name, spec):
    built = golden.make(**spec)
    model = built["optimizer"].model
    p = model.params
    fx = json.load(open(f"tests/golden/{name}.json"))
    n = len(built["prices"])
    space_plan = np.asarray(fx["power_schedule"], dtype=float)
    dhw_plan = np.asarray(fx.get("dhw_power_schedule") or np.zeros(n), dtype=float)
    vts = fx.get("valve_target_schedule") or None
    vt = None
    if vts and all(v is not None for v in vts) and len(vts) == n:
        vt = np.asarray(vts, dtype=float)
    ext = golden.external_heat_for(n) if name in golden.EXTERNAL_HEAT_SCENARIOS else None
    rain = np.asarray(built["rain"], dtype=float)
    if name in golden.SNOW_SCENARIOS:
        rain = rain * np.where(np.arange(n) < n // 2, 0.0, 1.0)
    hours = (golden.START.hour + golden.START.minute / 60.0 + np.arange(n) * golden.DT) % 24.0
    draws = model.dhw_draw_rates(hours) if p.dhw_enabled else np.zeros(n)
    inp = dict(outdoor=np.asarray(built["outdoor"], float), wind=np.asarray(built["wind"], float),
               rain=rain, solar=np.asarray(built["solar"], float), ext=ext, vt=vt,
               hours=hours, draws=draws)
    # Plan states at 0.25 h along the recorded schedule: the operating points.
    ws_full = WeatherSeries(outdoor_temps=inp["outdoor"], wind_speeds=inp["wind"],
                            precipitation=rain, solar_radiation=inp["solar"],
                            external_heat_kw=ext)
    stride = max(1, n // 12)
    ks = list(range(0, n, stride))
    p_max = p.max_electrical_power
    worst = {}
    held_cell = True
    detail = []
    for k in ks:
        end = []
        if k == 0:
            st = copy.deepcopy(built["state"])
        else:
            model.simulate_trajectory_with_dhw(
                initial_state=copy.deepcopy(built["state"]),
                space_power_schedule=space_plan[:k], dhw_power_schedule=dhw_plan[:k],
                weather=WeatherSeries(outdoor_temps=inp["outdoor"][:k], wind_speeds=inp["wind"][:k],
                                      precipitation=rain[:k], solar_radiation=inp["solar"][:k],
                                      external_heat_kw=None if ext is None else ext[:k]),
                step_hours=hours[:k], dt_hours=golden.DT, dhw_draw_rates=draws[:k],
                valve_targets=None if vt is None else vt[:k], end_state=end)
            st = end[0]
        arms = {"plan": (float(space_plan[k]), float(dhw_plan[k]), st),
                "off": (0.0, 0.0, st),
                "max": (p_max, p_max if p.dhw_enabled else 0.0, st)}
        if k == 0:
            # Clamp-binding operating points: every store 1 K under its cap at
            # full power (the buffer/wood/DHW rating clamps bind inside the
            # hour), and a DHW store 1 K above its floor with the pump off
            # (the draw-scale kink and the floor clamp).
            hot = copy.deepcopy(st)
            hot.buffer_tank_temperature = p.buffer_max_temp - 1.0
            hot.dhw_temperature = p.dhw_store.rating_max_temp - 1.0
            if hot.wood_tank_temperature is not None:
                hot.wood_tank_temperature = tm.WOOD_TANK_MAX_TEMP - 1.0
            cold = copy.deepcopy(st)
            cold.dhw_temperature = min(p.dhw_store.inlet_c, p.dhw_store.ambient_c) + 1.0
            cold.buffer_tank_temperature = max(cold.slab_temperature, cold.room_temperature) + 0.5
            arms["hot_max"] = (p_max, p_max if p.dhw_enabled else 0.0, hot)
            arms["cold_off"] = (0.0, 0.0, cold)
        for arm, (sp, dp, st_arm) in arms.items():
            inp["space"], inp["dhw"] = sp, dp
            st_k = st_arm
            res = {h: flat(held_walk(model, st_k, k, h, inp)) for h in LADDER}
            r64 = flat(held_walk(model, st_k, k, REF_H[0], inp))
            r128 = flat(held_walk(model, st_k, k, REF_H[1], inp))
            # Effective integration step: the stability sub-division caps it.
            heff = [h / model._substeps_and_loss(float(inp["wind"][k]), float(inp["rain"][k]), h)[0]
                    for h in LADDER]
            heff_space = heff
            for key in res[1.0]:
                # The hot-water store (store_step) is never sub-divided; a
                # combi store is the buffer node, integrated by the space step.
                heff = (list(LADDER) if ("dhw" in key and not (key == "walk.dhw" and p.dhw_store.combi))
                        else heff_space)
                ref = 2 * r128[key] - r64[key]
                e = [res[h][key] - ref for h in LADDER]
                D = res[1.0][key] - res[0.25][key]
                a = [abs(x) for x in e]
                # (A) no O(1) term: the first-order constant K = |e|/h_eff
                # (h_eff = h/n_sub, the step the stability sub-division
                # actually takes) at h = 1/64 is at most 4x its value at
                # h = 1/4 or 1/8, or |e(1/64)| <= 1 mK (1 Wh for ledgers).
                # First order keeps K flat; an un-scaled per-step term makes
                # |e| grow as 1/h and K as 1/h^2 (64x from 1/8 to 1/64).
                # (B) the 1 h-vs-4x15 min discrepancy is within the order:
                # |D| <= max(5e-3, 8*C_f*(1 - 1/4)), C_f = max_{h<=1/4} |e(h)|/h
                # (5 mK / 5 Wh floor: 1/20 of a 0.1 K sensor step)
                # (8x slack for the pre-asymptotic h*lambda ~ 1 range of
                # explicit Euler), or the error is exactly zero for every
                # h <= 1/8 (a clamp that binds only on an overshooting coarse
                # step: the threshold of a first-order overshoot).
                # p (reported, not gated): order between the two finest
                # distinct effective steps.
                i2 = len(LADDER) - 1
                i1 = max(i for i in range(i2) if heff[i] > heff[i2] * 1.5)
                K = [a[i] / heff[i] for i in range(len(LADDER))]
                C_f = max(a[i] / LADDER[i] for i in range(2, len(LADDER)))
                bound = max(5e-3, 8 * C_f * 0.75)
                pord = (math.log2(a[i1] / a[i2]) / math.log2(heff[i1] / heff[i2])
                        if a[i1] > 1e-14 and a[i2] > 1e-14 else float("nan"))
                # (A') the reference's own pair (1/512 vs 1/1024 h, both under
                # any stability cap) carries the same first-order constant:
                # K_ref = |X(1/512) - X(1/1024)| * 1024 <= 4 * max(C_f, K).
                # It catches an un-scaled term where the ladder cannot (a
                # stability-capped h_eff that barely moves along the ladder).
                ref_diff = abs(r128[key] - r64[key])
                K_ref = ref_diff * 1024
                conv = ((a[i2] <= 1e-3 or K[i2] <= 4 * max(K[2], K[3]))
                        and (ref_diff <= 1e-7 or K_ref <= 4 * max(C_f, max(K))))
                within = abs(D) <= bound or max(a[3:]) == 0.0
                ok = conv and within
                held_cell &= ok
                w = worst.setdefault(key, {"D": 0.0, "e1": 0.0, "e16": 0.0, "pmin": float("inf"), "at": None})
                if abs(D) >= abs(w["D"]):
                    w.update(D=D, at=(k, arm))
                w["e1"] = max(w["e1"], a[0])
                w["e16"] = max(w["e16"], a[-1])
                if not math.isnan(pord):
                    w["pmin"] = min(w["pmin"], pord)
                if not ok:
                    detail.append((key, k, arm, e, pord, heff))
    return held_cell, worst, detail, len(ks)


class Perturb:
    def __init__(self, scaled):
        self.scaled = scaled
        self.orig = ThermalModel.simulate_step

    def __enter__(self):
        orig, scaled = self.orig, self.scaled

        def step(self_, state, *a, **kw):
            out = orig(self_, state, *a, **kw)
            dt = kw.get("dt_hours", a[5] if len(a) > 5 else 0.25)
            inc = 0.01 * dt if scaled else 0.01
            return replace(out, room_temperature=out.room_temperature + inc,
                           upper_floor_temperature=out.upper_floor_temperature + inc,
                           lower_floor_temperature=out.lower_floor_temperature + inc)
        self.p = mock.patch.object(ThermalModel, "simulate_step", step)
        self.p.start()
        return self

    def __exit__(self, *exc):
        self.p.stop()


def main():
    args = sys.argv[1:]
    only = args[args.index("--only") + 1] if "--only" in args else None
    mode = "perturb" if "--perturb" in args else "null" if "--null" in args else "baseline"
    names = [n for n in golden.SCENARIOS if only is None or only in n]
    t0, c0, th0 = time.time(), time.process_time(), time.thread_time()
    ctx = Perturb(scaled=(mode == "null")) if mode != "baseline" else None
    if ctx:
        ctx.__enter__()
    violated = 0
    pts = 0
    try:
        for name in names:
            held, worst, detail, npts = run_scenario(name, golden.SCENARIOS[name])
            pts += npts
            violated += 0 if held else 1
            print(f"CELL M1 dt-invariance | golden={name}: {'HELD' if held else 'VIOLATED'} "
                  f"(points={npts}x3 arms + 2 clamp arms)")
            for key, w in sorted(worst.items()):
                print(f"   {key:22s} maxD(1h-4x15m)={w['D']:+.3e} at k={w['at'][0]},{w['at'][1]}  "
                      f"max|e1h|={w['e1']:.3e} max|e1/64h|={w['e16']:.3e} min_order={w['pmin']:.2f}")
            for key, k, arm, e, pord, heff in detail[:8]:
                print(f"   FAIL {key} k={k} arm={arm} e(h)={['%.3e' % x for x in e]} p={pord:.2f} "
                      f"heff={['%.4g' % x for x in heff]}")
    finally:
        if ctx:
            ctx.__exit__()
    print(f"RESULT cells_examined={len(names)} cells")
    print(f"RESULT cells_violated={violated} cells")
    print(f"RESULT operating_points={pts} points")
    import threading  # noqa: F401
    tf = time.process_time() - c0
    print(f"RESULT wall_s={time.time() - t0:.1f} s")
    print(f"RESULT thread_factor={tf / max(time.thread_time() - th0, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = [l for l in open("/proc/vmstat") if l.startswith("pswpin")][0].split()[1]
    except Exception:
        sw = "na"
    print(f"RESULT swapins={sw}")


if __name__ == "__main__":
    main()
