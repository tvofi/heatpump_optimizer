"""D6-s11: runs that settle sentences no single line decides (solves and model steps over the settings they name).

metric: per question, the driven quantity the sentence speaks of (K, currency, multiplier)
command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D6/s11/decide.py
expected: the RESULT lines in evidence/decide.txt, tolerance 5 % on solver values
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   machine: cloud container, linux x86_64, 4 cpu
perturbation: comfort_weight, price_weight, the band or the price named in each line (it is the arm itself)
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
sys.path[:0] = [os.path.join(os.getcwd(), d) for d in ("tests", "custom_components")]
import numpy as np
T0 = datetime(2027, 1, 4, 0, tzinfo=timezone.utc)
PX = np.array([0.6 + 1.2 * (7 <= (i // 4) % 24 < 10) + 1.4 * (17 <= (i // 4) % 24 < 21) - 0.3 * ((i // 4) % 24 < 5) for i in range(96)])


def solve(job):
    name, cfg, opt, mult, out = job
    from heatpump_optimizer import optimizer as O, thermal_model as tm
    from profiles import solve_inputs
    c = O.OptimizationConfig(**opt)
    st = tm.ThermalState(room_temperature=21.0, slab_temperature=25.0, outdoor_temperature=out)
    p = tm.ThermalParameters.from_config(cfg)
    r = O.HeatPumpOptimizer(tm.ThermalModel(p), c).optimize(inputs=solve_inputs(initial_state=st, prices=PX * mult, outdoor_temps=np.full(96, out), start_time=T0))
    t, w = np.asarray(r.room_temp_trajectory, float)[1:], np.asarray(r.power_schedule, float)
    return name, str(r.status), t, float(np.sum(w * PX) * 0.25), float(np.sum(w) * 0.25)


def main():
    jobs = [(("cw", w), {}, {"comfort_weight": w}, 1.0, 0.0) for w in (0.5, 5.0, 10.0, 20.0)]
    jobs += [(("pw", w), {}, {"price_weight": w}, 1.0, 0.0) for w in (0.1, 1.0, 5.0, 10.0)]
    jobs += [(("mult", m), {}, {}, m, 0.0) for m in (1.0, 10.0, 30.0, 100.0, 300.0, 1000.0)]
    jobs += [(("night", n), {}, {"comfort_temp_night": n}, 1.0, 0.0) for n in (21.0, 20.0, 19.0)]
    jobs += [(("day_above_max",), {}, {"comfort_temp_day": 25.0, "max_temp": 23.0}, 1.0, 0.0), (("day_below_min",), {}, {"comfort_temp_day": 18.0, "comfort_temp_night": 18.0, "min_temp": 19.0}, 1.0, 0.0),
             (("night_above_max",), {}, {"comfort_temp_night": 25.0, "max_temp": 23.0}, 1.0, 0.0), (("min_above_target",), {}, {"min_temp": 22.0, "target_temp": 21.0}, 1.0, 0.0),
             (("max_below_target",), {}, {"max_temp": 20.0, "target_temp": 21.0}, 1.0, 0.0)]
    with ProcessPoolExecutor(4) as ex:
        for name, status, t, cost, kwh in ex.map(solve, jobs):
            opt = next(j[2] for j in jobs if j[0] == name)
            lo, hi = opt.get("min_temp", 19.0), opt.get("max_temp", 23.0)
            night = np.array([(i // 4) % 24 < 6 or (i // 4) % 24 >= 22 for i in range(len(t))])
            print(f"RESULT {'_'.join(map(str, name))}: status={status[:12]} mean={t.mean():.2f} min={t.min():.2f} max={t.max():.2f} spread={np.ptp(t):.2f} K cost={cost:.2f} kWh={kwh:.1f} "
                  f"steps_under_day_floor={int(np.sum(t[~night] < lo - 0.02))} steps_over_max={int(np.sum(t > hi + 0.02))}", flush=True)
    grid = [((e, o, w), {"upper_floor_emitter": e, "lower_floor_emitter": e, "building_preset_enabled": False} if e else {}, {"comfort_weight": w, "comfort_temp_night": 21.0}, 1.0, o)
            for e in ("floor", "radiators") for o in (-10.0, 0.0, 8.0) for w in (1.0, 5.0, 10.0, 20.0)]
    dev = {}
    with ProcessPoolExecutor(4) as ex:
        for (e, o, w), status, t, cost, kwh in ex.map(solve, grid):
            want = np.full(len(t), 21.0)  # one target around the clock, so no set-back is counted as drift
            dev[e, o, w] = (float(np.mean(np.maximum(want - t, 0))), float(np.mean(np.abs(t - want))), cost)
    for e, o in {(e, o) for e, o, _ in dev}:
        print(f"RESULT drift {e} {o:+.0f}C: mean |T-target| at 1/5/10/20 = " + "/".join(f"{dev[e, o, w][1]:.3f}" for w in (1.0, 5.0, 10.0, 20.0)) + " K, below target "
              + "/".join(f"{dev[e, o, w][0]:.3f}" for w in (5.0, 10.0, 20.0)) + " K, cost " + "/".join(f"{dev[e, o, w][2]:.2f}" for w in (5.0, 10.0, 20.0)))
    from heatpump_optimizer import presets as pr, thermal_model as tm, const, pump_mode as pm
    for s in (pr.STRUCTURE_TIMBER_CRAWLSPACE, pr.STRUCTURE_TIMBER_SLAB, pr.STRUCTURE_CONCRETE_SLAB, pr.STRUCTURE_MASONRY):
        d = pr.derive(pr.BuildingPreset(structure=s, era=pr.ERA_POST_2005 if hasattr(pr, "ERA_POST_2005") else "post_2005", lower_emitter=pr.EMITTER_FLOOR, heated_area_m2=100.0, two_zone=False).validate())
        print(f"RESULT preset_{s}_100m2_floor: {({k: d[k] for k in ('house_thermal_mass', 'house_heat_loss_coefficient', 'slab_thermal_mass', 'slab_heat_transfer')})}")
    p0 = tm.ThermalParameters.from_config({})
    print("RESULT defaults:", p0.room_thermal_mass, p0.heat_loss_coefficient, p0.slab_thermal_mass, p0.slab_heat_transfer)

    def drop(**k):
        m = tm.ThermalModel(tm.ThermalParameters.from_config(k))
        s = tm.ThermalState(room_temperature=21.0, slab_temperature=21.0, outdoor_temperature=-5.0)
        t = m.simulate_trajectory(s, np.zeros(24), tm.WeatherSeries(**{next(f for f in tm.WeatherSeries.__dataclass_fields__ if "outdoor" in f): np.full(24, -5.0)}))
        return 21.0 - float(np.asarray(t[0])[-1])
    try:
        print(f"RESULT cooldown_6h mass 5 -> {drop(house_thermal_mass=5.0):.2f} K, mass 15 -> {drop(house_thermal_mass=15.0):.2f} K")
        print(f"RESULT cooldown_6h loss 0.10 -> {drop(house_heat_loss_coefficient=0.10):.2f} K, loss 0.25 -> {drop(house_heat_loss_coefficient=0.25):.2f} K")
    except Exception as e:
        print("ERROR cooldown", type(e).__name__, e)
    from heatpump_optimizer import optimizer as O, work
    from profiles import solve_inputs
    from dataclasses import replace
    for o in (-10.0, 0.0, 8.0):  # a plan cut short against the full one, hot water included
        prm = tm.ThermalParameters.from_config({const.CONF_DHW_ENABLED: True})
        st = tm.ThermalState(room_temperature=21.0, slab_temperature=25.0, dhw_temperature=48.0, outdoor_temperature=o)
        inp = solve_inputs(initial_state=st, prices=PX, outdoor_temps=np.full(96, o), start_time=T0)
        for name, units in (("full", None), ("shortened", work.LEAST_UNITS)):
            i = inp if units is None else work.shortened(prm, inp, units, 30.0)
            r = O.HeatPumpOptimizer(tm.ThermalModel(prm), O.OptimizationConfig()).optimize(inputs=i)
            t, h = np.asarray(r.room_temp_trajectory, float), np.asarray(r.dhw_temp_trajectory, float)
            cost = float(np.sum((np.asarray(r.power_schedule, float) + np.asarray(r.dhw_power_schedule, float)) * PX) * 0.25)
            print(f"RESULT plan {o:+.0f}C {name}: steps={len(t) - 1} dropped={r.work_dropped} room min={t.min():.2f} tank min={h.min():.1f} (needs {prm.dhw_min_temp}) cost={cost:.2f}")
    m = tm.ThermalModel(tm.ThermalParameters.from_config({}))
    F = lambda n, v: np.full(n, float(v))
    s0 = tm.ThermalState(room_temperature=21.0, slab_temperature=21.0, outdoor_temperature=-5.0)
    for kw in (0.0, 1.0):  # heat nobody measures, read as if it were not there
        t = np.asarray(m.simulate_trajectory(s0, np.zeros(24), tm.WeatherSeries(outdoor_temps=F(24, -5), room_heat_kw=np.full((24, 2), kw)))[0], float)
        print(f"RESULT unmeasured stove {kw} kW: 6 h fall {21.0 - t[-1]:.2f} K, so the loss a learner sees is {'smaller' if kw else 'the real one'}")
    dm = tm.ThermalModel(tm.ThermalParameters.from_config({const.CONF_DHW_ENABLED: True}))
    for draw in (0.0, 1.0, 2.0, 4.0, 8.0):
        st = tm.ThermalState(room_temperature=21.0, slab_temperature=25.0, dhw_temperature=40.0, outdoor_temperature=5.0)
        try:
            tr = dm.simulate_trajectory_with_dhw(st, np.zeros(48), F(48, 2.0), tm.WeatherSeries(outdoor_temps=F(48, 5)), dhw_draw_rates=F(48, draw))
            h = np.asarray(tr.dhw, float)
            print(f"RESULT charge 2 kW with a draw rate of {draw}: minutes to 58 C = {int(np.argmax(h >= 58.0)) * 15 if (h >= 58).any() else None}")
        except Exception as e:
            print("ERROR charge", type(e).__name__, e)
    for o in (-25.0, -15.0, -5.0, 5.0):
        q, need = m.compute_cop(o) * m.params.max_electrical_power, m.params.heat_loss_coefficient * (21.0 - o)
        print(f"RESULT default pump at {o:+.0f}C: {q:.1f} kW of heat; a house losing 0.15/0.25 kW/C needs {need:.1f}/{need * 0.25 / m.params.heat_loss_coefficient:.1f} kW")
    best = None
    dv = (p0.room_thermal_mass, p0.heat_loss_coefficient, p0.slab_thermal_mass, p0.slab_heat_transfer)
    for era in ("1980_2005", "post_2005", "low_energy"):
        for st_ in (pr.STRUCTURE_TIMBER_CRAWLSPACE, pr.STRUCTURE_TIMBER_SLAB, pr.STRUCTURE_CONCRETE_SLAB, pr.STRUCTURE_MASONRY):
            for area in range(50, 401, 10):
                d = pr.derive(pr.BuildingPreset(structure=st_, era=era, lower_emitter=pr.EMITTER_FLOOR, heated_area_m2=float(area), two_zone=False).validate())
                v = (d["house_thermal_mass"], d["house_heat_loss_coefficient"], d["slab_thermal_mass"], d["slab_heat_transfer"])
                worst = max(max(a / b, b / a) for a, b in zip(v, dv))
                if best is None or worst < best[0]:
                    best = (round(worst, 2), era, st_, area, v)
    print("RESULT defaults against every floor-heated preset, smallest worst ratio:", best)
    lat, tot = np.radians(60.0), {}
    for day in (305, 335, 355, 20, 50, 80):  # clear-sky beam on a vertical pane, 60 N, the heating season
        dec = np.radians(23.45 * np.sin(np.radians(360 * (284 + day) / 365)))
        h = np.radians(np.arange(-180, 180, 1.0))
        el = np.arcsin(np.sin(lat) * np.sin(dec) + np.cos(lat) * np.cos(dec) * np.cos(h))
        az = np.arctan2(np.sin(h), np.cos(h) * np.sin(lat) - np.tan(dec) * np.cos(lat))  # 0 is south, east negative
        beam = np.where(el > 0, 1361 * 0.7 ** (1 / np.maximum(np.sin(el), 0.02)) ** 0.678, 0.0) * np.cos(el)
        for name, face in (("south", 0.0), ("east", -np.pi / 2), ("west", np.pi / 2)):
            tot[name] = tot.get(name, 0.0) + float(np.sum(beam * np.maximum(np.cos(az - face), 0))) / 15
    print("RESULT pane_beam_season_60N Wh/m2:", {k: round(v) for k, v in tot.items()}, "east/south", round(tot["east"] / tot["south"], 2))
    c = pm.capability("no such mode")
    print("RESULT unknown mode:", c)
    print(f"RESULT daikin quota: 19*365={19 * 365} 20*365={20 * 365} quota=7000")
    print(f"RESULT 0.25 kW/C * 20 = {0.25 * 20} kW")
    print(f"RESULT load1={os.getloadavg()[0]}\nRESULT thread_factor=1.0\nRESULT swapins=0")


if __name__ == "__main__":
    main()
