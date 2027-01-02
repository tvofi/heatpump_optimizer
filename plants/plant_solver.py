"""The reviewer's closed loop: the real solver and the product's run_level, held_record, on_level, landed and power_loop.step, on a pump of the
reviewer's own (plant_loop.py's inverter and water node) and the product's house model. Arm `base`: no level is handed over (today's solve).

Run: PYTHONPATH=tests/hastub python3 plant_solver.py <house> <meter min> <noise kW> <defrost min> <dhw 0|1> [hours] [cycle]
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import copy, dataclasses, math, random, sys
from datetime import datetime, timedelta, timezone
sys.path[:0] = ["custom_components", "tests/hastub", "tests"]
import numpy as np
from profiles import house, prices, solve_inputs, weather
from heatpump_optimizer import draw_range, power_loop as pl, solve_lead, solve_record
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.inputs import SetpointGrid
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.presets import EMITTER_FLOOR, EMITTER_RADIATORS, STRUCTURE_MASONRY, STRUCTURE_TIMBER_SLAB, BuildingPreset, derive
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries

T0 = datetime(2026, 1, 15, tzinfo=timezone.utc)
H = {"floor": (STRUCTURE_TIMBER_SLAB, EMITTER_FLOOR), "radiators": (STRUCTURE_TIMBER_SLAB, EMITTER_RADIATORS), "heavy": (STRUCTURE_MASONRY, EMITTER_FLOOR)}


E = lambda k, d: float(os.environ.get(k, d))
#: A fork: START_H the hour it begins, SEED_KW the level the run in hand already holds there (0: a cold start), and the house's state and tank.


def seeded(level, now):
    """A run that has held ``level`` for half an hour, as the loop records it."""
    return pl.FeedbackRun(now - timedelta(hours=1), 32.0, now - timedelta(minutes=1), draw_kw=level, loop_c=32.0, running=True, near_kw=level,
                          near_at=now - timedelta(minutes=30), level_kw=level, reported=now - timedelta(minutes=1), often_from=now - timedelta(minutes=30))


def main(name, meter, noise, defrost, dhw, hours=24, cycle=30, lead_s=0.0, wx=os.environ.get("WX", "winter_mild"), px=os.environ.get("PX", "winter_moderate")):
    s0, e0 = H[name]
    cfg = {**house(**derive(BuildingPreset(structure=s0, lower_emitter=e0))), "dhw_enabled": bool(dhw), "heat_pump_power_entity": "sensor.p",
           "space_setpoint_entity": "number.s", "space_setpoint_unit": "return", "pump_duty_mode": "control", "dhw_tank_volume": E("VOL", 300), "dhw_daily_consumption": E("USE", 200)}
    params = ThermalParameters.from_config(cfg)
    ec = EntryConfig.from_mapping(cfg)
    config = dataclasses.replace(OptimizationConfig.from_mapping(cfg), cycling_cost=ec.compressor_cycling_cost, price_risk_lambda=ec.price_risk_lambda)
    span = (hours + 24) * 4 + 97
    tile = lambda x: np.tile(x, span // 96 + 1)[:span]
    price = tile(prices(px, T0)[:96])
    out_c, wind, rain, sun = (tile(x[:96]) for x in weather(wx, T0))
    lo, hi = params.min_electrical_power, params.max_electrical_power
    res = {}
    for arm in os.environ.get("ARM", "base head").split():
        rng = random.Random(7)
        house_m = ThermalModel(params)
        t = cfg["target_temperature"]
        state = ThermalState(room_temperature=t, slab_temperature=t + 1, outdoor_temperature=float(out_c[0]), upper_floor_temperature=t,
                             lower_floor_temperature=t, dhw_temperature=52.0, buffer_tank_temperature=35.0)
        st, water, s, runs, sp, was, plan = pl.LoopState(), 28.0, 0.0, False, 35.0, None, None
        start, df, last_kw, last_at, hist, starts = -99, -1, 0.0, None, [], 0
        r = dict(kwh=0.0, bill=0.0, over=0.0, under_h=0.0, cold=99.0, tank=99.0, tank_h=0.0, levels=0, climb=0.0, pushed=0, push_kw=0.0, rise=0.0)
        pre, lvl_prev, asked_level = [], None, []
        m0, windows = int(E("START_H", 0) * 60), []
        if E("SEED_KW", 0):
            t0 = T0 + timedelta(minutes=m0)
            st.run, s, runs, water, sp, was, start = seeded(E("SEED_KW", 0), t0), E("SEED_KW", 0), True, 32.0, 32.0, 32.0, m0 - 60
            last_kw, last_at = s, t0 - timedelta(minutes=1)
            state.room_temperature = state.upper_floor_temperature = state.lower_floor_temperature = E("ROOM0", 19.5)
            state.slab_temperature, state.dhw_temperature = E("ROOM0", 19.5) + 2, E("TANK0", 48)
        for m in range(m0, m0 + hours * 60):
            k, now = m // 15, T0 + timedelta(minutes=m)
            state.outdoor_temperature, state.solar_radiation = float(out_c[k]), float(sun[k])
            if m % cycle == 0 or m == m0:
                cut = slice(k, k + 96)
                inputs = dataclasses.replace(solve_inputs(initial_state=copy.copy(state), prices=price[cut], outdoor_temps=out_c[cut], wind_speeds=wind[cut],
                                                          precipitation=rain[cut], solar_radiation=sun[cut], start_time=T0 + timedelta(minutes=15 * k)), compressor_running=runs)
                band = solve_record.solve_band(draw_range.DrawRange(), params, cfg, now.timestamp())
                own = dataclasses.replace(copy.deepcopy(params), **solve_record.band_fields(band))
                held = st.run_level_kw(now) if arm == "head" else None
                rec = solve_record.SolveRecord(config, own, inputs, solve_record.at_run(band, held, cfg, own, None))
                rec = solve_lead.held_record(rec, plan, now, lead_s if plan else 0.0)
                def solve(rec):
                    c, p = solve_record.on_level(rec.config, rec.params, rec.band.run_level_kw)
                    o = HeatPumpOptimizer(ThermalModel(p), c)
                    if plan is not None:
                        o._prev_shipped_plan = np.asarray(plan.power_schedule, dtype=float).copy()
                    return o, o.optimize(inputs=rec.inputs)
                o, got = solve(rec)
                if rec.band.run_level_kw and got.room_gap_k > 0.05:
                    rec2 = rec.own(); o2, got2 = solve(rec2)
                    if got2.room_gap_k < got.room_gap_k:
                        rec, o, got = rec2, o2, got2
                if os.environ.get("TANK_TOO") and rec.band.run_level_kw and got.dhw_breach_cost > 0:  # the counter-check: the second solve asks the tank as well
                    rec2 = rec.own(); o2, got2 = solve(rec2)
                    if got2.dhw_breach_cost < got.dhw_breach_cost:
                        rec, o, got = rec2, o2, got2
                if os.environ.get("SHOW") and m - m0 < 61:
                    print(f"   minute {m} {arm}: level {rec.band.run_level_kw}, tank {state.dhw_temperature:.1f}, hot water kW by step {np.round(got.dhw_power_schedule[:8], 2).tolist()}, heating {np.round(got.power_schedule[:8], 2).tolist()}, "
                          f"room gap {got.room_gap_k:.2f}, priced tank breach {got.dhw_breach_cost:.0f}", flush=True)
                plan = solve_lead.landed(got, rec.inputs.limits, o)
                lv = rec.band.run_level_kw
                if lv:
                    r["levels"] += 1
                    if lvl_prev and runs and m - start > cycle:
                        r["climb"] = max(r["climb"], lv - lvl_prev)
                    asked_level.append([m, round(lv, 2), round(float(plan.power_schedule[0]), 2), 0.0])
                lvl_prev = lv
            i = int((now - plan.timestamps[0]).total_seconds() // 900)
            ask, tank_kw = float(plan.power_schedule[i]), float(plan.dhw_power_schedule[i]) if dhw and plan.dhw_power_schedule else 0.0
            kw = tkw = 0.0
            for _ in range(6):
                if tank_kw > 0.05:
                    runs, s = True, tank_kw; tkw += s / 6; continue
                if runs and (water > sp + 2.0 or ask <= 0.05):
                    runs, s = False, 0.0
                elif not runs and water < sp - 4.0 and ask > 0.05:
                    runs, start, s, starts = True, m, 2.0, starts + 1
                if runs:
                    s = 2.5 if m - start < 4 else 0.4 if df > m else min(max(s + 0.05 * (sp - water) / 0.6, lo), hi)
                water += ((-2.0 if df > m and runs else 3.2 * s if runs else 0.0) - 0.54 * (water - 21.0)) / 0.25 / 360
                kw += s / 6 if runs else 0.0
            if defrost and runs and m % defrost == defrost - 1 and m - start > 30:
                df = m + 5
            if m % meter == 0:
                last_kw, last_at = round(max(0.0, kw + tkw + rng.gauss(0, noise) * (runs and 1)), 2), now
            if ask > 0.05 and tank_kw <= 0.05 and ask < hi:
                p = pl.LoopPass(now, 38.0, 32.0, math.floor(water + .5), ask, lo, last_kw if last_kw >= lo / 2 else 0.0, pl.LoopLimits(20.01, 21.0, None, (55.0,)),
                                SetpointGrid("°C", 1.0, 15.0, 60.0), True, None, now - last_at, was)
                out = pl.step(st, p)
                if out != was:
                    pl.wants(st, out) and pl.landed(st, out, was)
                    was = sp = out
            else:
                st.run, was = None, None
                sp = 55.0 if ask >= hi else 20.0
            hist.append(kw)
            if asked_level and lvl_prev and asked_level[-1][2] > 0 and m - start > 15:
                asked_level[-1][3] = round(max(asked_level[-1][3], kw), 2)  # the highest draw while that plan is in force
            r["rise"] = max(r["rise"], kw)
            tr = []
            tracks = house_m.simulate_trajectory_with_dhw(state, np.array([kw]), np.array([tkw]), WeatherSeries(outdoor_temps=out_c[k:k + 1], wind_speeds=wind[k:k + 1],
                precipitation=rain[k:k + 1], solar_radiation=sun[k:k + 1]), step_hours=np.array([now.hour + now.minute / 60]), dt_hours=1 / 60,
                dhw_draw_rates=None if dhw else np.zeros(1), end_state=tr)
            for f, j in (("room_temperature", 0), ("slab_temperature", 1), ("buffer_tank_temperature", 5), *((("dhw_temperature", 4),) if dhw else ())):
                if tracks[j] is not None:
                    setattr(state, f, float(tracks[j][-1]))
            r["kwh"] += (kw + tkw) / 60; r["bill"] += (kw + tkw) * price[k] / 60; r["over"] += (kw + tkw - ask - tank_kw) / 60
            r["cold"] = min(r["cold"], state.room_temperature); r["under_h"] += (state.room_temperature < cfg["min_temperature"]) / 60
            if dhw:
                r["tank"] = min(r["tank"], state.dhw_temperature); r["tank_h"] += (state.dhw_temperature < params.dhw_min_temp) / 60
                h = now.hour + now.minute / 60
                if 6 <= h < 8.5 or 17 <= h < 22:
                    windows.append(state.dhw_temperature)
        r.update(tank_open=windows[0] if windows else 0.0, tank_window_low=min(windows, default=0.0))
        r.update(starts=starts, room_end=state.room_temperature, slab_end=state.slab_temperature, peak=max(hist))
        r.pop("pushed"); r.pop("push_kw"); r.pop("rise")
        res[arm] = r
        print(f"{name} meter {meter} noise {noise} defrost {defrost} dhw {dhw} {arm}: " + " ".join(f"{a}={b:.2f}" if isinstance(b, float) else f"{a}={b}" for a, b in r.items()), flush=True)
        if asked_level:
            print(f"   {name} meter {meter} noise {noise} [minute, level, asked first step, highest draw under that plan]:", asked_level, flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], int(a[1]), float(a[2]), int(a[3]), int(a[4]), *(int(x) for x in a[5:7]))
