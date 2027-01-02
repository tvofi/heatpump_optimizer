"""The reviewer's own measurements of the hot-water wish: one solve each, in the tree it is run from.

Command (from a tree's root): PYTHONPATH=tests:tests/hastub python3 ../h/rev.py PART [--jobs 1] [--only a,b]
Metric: tap = degC at the tap when the wish falls due; sek = the day's bill; runs = the plan's own charges.
Null control: PART null prints a digest of every result field; the same rows in the unpatched tree must be equal.
"""
import argparse, hashlib, json, os, sys, time, traceback
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import timedelta
sys.path[:0] = [".", "tests", "custom_components"]
import numpy as np
import golden as g
from profiles import DT, solve_inputs
from heatpump_optimizer import dhw_schedule
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries

W1 = {"dhw_windows": "06:30-08:00"}
COMBI = {"mixing_valve_mode": "manual", "mixing_valve_target": 21.0, "buffer_max_temperature": 60.0, "buffer_tank_volume": 500.0, "dhw_tank_volume": 200.0}


def H(start=14, hours=24, cfg=None, st=None, par=None, opt=None, extra=None, **k):
    return dict(start=start, hours=hours, cfg={**W1, **(cfg or {})}, st=st or {}, par=par or {}, opt=opt or {}, extra=extra or {}, k=k)


HOUSES = {
    "own200": H(cfg={"dhw_tank_volume": 200.0, "dhw_setpoint": 52.0, "dhw_min_temperature": 42.0}, st={"dhw_temperature": 41.0}),
    "own120_mild": H(cfg={"dhw_tank_volume": 120.0, "dhw_setpoint": 55.0}, st={"dhw_temperature": 38.0}, weather_profile="winter_mild"),
    "own500_two": H(cfg={"dhw_tank_volume": 500.0, "dhw_setpoint": 50.0, "dhw_min_temperature": 42.0}, st={"dhw_temperature": 36.0}, two_zone=True),
    "own300_two_shoulder": H(cfg={"dhw_setpoint": 50.0, "dhw_min_temperature": 42.0}, st={"dhw_temperature": 40.0}, two_zone=True, weather_profile="shoulder", price_profile="shoulder"),
    "own300_weak1.5kW": H(cfg={"heat_pump_max_power": 1.5, "heat_pump_min_power": 0.5, "dhw_setpoint": 50.0, "dhw_min_temperature": 42.0}, st={"dhw_temperature": 30.0}),
    "own180_summer": H(cfg={"dhw_tank_volume": 180.0, "dhw_setpoint": 53.0}, st={"dhw_temperature": 42.0}, price_profile="summer_typical", weather_profile="summer_warm"),
    "own300_outlet45": H(cfg={"dhw_setpoint": 50.0, "dhw_min_temperature": 40.0}, par={"pump_max_outlet_c": 45.0}, st={"dhw_temperature": 38.0}),
    "own300_outlet48": H(cfg={"dhw_setpoint": 55.0, "dhw_min_temperature": 42.0}, par={"pump_max_outlet_c": 48.0}, st={"dhw_temperature": 38.0}),
    "layered": H(cfg={**COMBI, "combi_store": "layered"}, st={"dhw_temperature": 42.0, "buffer_tank_temperature": 36.0}),
    "layered_two": H(cfg={**COMBI, "combi_store": "layered"}, st={"dhw_temperature": 42.0, "buffer_tank_temperature": 36.0}, two_zone=True),
    "layered_outlet45": H(cfg={**COMBI, "combi_store": "layered"}, par={"pump_max_outlet_c": 45.0}, st={"dhw_temperature": 42.0, "buffer_tank_temperature": 36.0}),
    "tankintank": H(cfg={**COMBI, "combi_store": "tank_in_tank"}, st={"dhw_temperature": 42.0, "buffer_tank_temperature": 36.0}),
    "tankintank_two": H(cfg={**COMBI, "combi_store": "tank_in_tank"}, st={"dhw_temperature": 42.0, "buffer_tank_temperature": 36.0}, two_zone=True),
    "mixed": H(cfg={**COMBI, "combi_store": "uniform"}, st={"dhw_temperature": 40.0, "buffer_tank_temperature": 36.0}),
    "mixed_two": H(cfg={**COMBI, "combi_store": "uniform"}, st={"dhw_temperature": 40.0, "buffer_tank_temperature": 36.0}, two_zone=True),
    "mixed_outlet48": H(cfg={**COMBI, "combi_store": "uniform"}, par={"pump_max_outlet_c": 48.0}, st={"dhw_temperature": 40.0, "buffer_tank_temperature": 36.0}),
    "hygiene_tonight": H(cfg={"dhw_setpoint": 52.0, "dhw_min_temperature": 42.0}, st={"dhw_temperature": 41.0, "dhw_hours_since_legionella": 163.0}),
    "hygiene_tonight_two": H(cfg={"dhw_setpoint": 52.0, "dhw_min_temperature": 42.0}, st={"dhw_temperature": 41.0, "dhw_hours_since_legionella": 163.0}, two_zone=True),
    "away_cold": H(cfg={"dhw_setpoint": 52.0, "dhw_min_temperature": 42.0}, par={"dhw_min_temp": 20.0, "dhw_idle_min_temp": 20.0, "dhw_daily_consumption": 0.0}, st={"dhw_temperature": 21.0}),
    "ext_heat": H(cfg={"dhw_setpoint": 52.0, "dhw_min_temperature": 42.0}, st={"dhw_temperature": 46.0, "external_heat_active": True}),
    "ext_heat_cold": H(cfg={"dhw_setpoint": 52.0, "dhw_min_temperature": 42.0}, st={"dhw_temperature": 38.0, "external_heat_active": True}),
    "fuse": H(cfg={"dhw_setpoint": 52.0, "dhw_min_temperature": 42.0}, st={"dhw_temperature": 38.0}, extra={"caps": 0.45}),
    "pv": H(start=9, cfg={"dhw_setpoint": 52.0}, st={"dhw_temperature": 42.0}, extra={"pv": True}, weather_profile="shoulder", price_profile="shoulder"),
    "wood_coil": "wood_coil",
    "mixed07": H(cfg={**COMBI, "combi_store": "uniform", "combi_charge_below": 0.7}, st={"dhw_temperature": 40.0, "buffer_tank_temperature": 36.0}),
    "mixed07_two": H(cfg={**COMBI, "combi_store": "uniform", "combi_charge_below": 0.7}, st={"dhw_temperature": 40.0, "buffer_tank_temperature": 36.0}, two_zone=True),
    "mixed07_outlet48": H(cfg={**COMBI, "combi_store": "uniform", "combi_charge_below": 0.7}, par={"pump_max_outlet_c": 48.0}, st={"dhw_temperature": 40.0, "buffer_tank_temperature": 36.0}),
    "mixed07_mild": H(cfg={**COMBI, "combi_store": "uniform", "combi_charge_below": 0.7}, st={"dhw_temperature": 42.0, "buffer_tank_temperature": 33.0}, weather_profile="winter_mild"),
    "start5K": H(cfg={"dhw_setpoint": 52.0, "dhw_min_temperature": 42.0}, par={}, st={"dhw_temperature": 41.0, "dhw_start_hysteresis_k": 5.0}),
}


def build(name):
    spec = HOUSES[name]
    if isinstance(spec, str):
        spec = dict(g.SCENARIOS[spec]); cfg = {**spec.pop("config_overrides", {}), **W1}
        spec = dict(start=14, hours=24, cfg=cfg, st=spec.pop("state_overrides", {}), par=spec.pop("param_overrides", {}), opt=spec.pop("opt_overrides", {}), extra={}, k=spec)
    n, lead = int(spec["hours"] / DT), int(spec["start"] / DT)
    made = g.make(hours=48, config_overrides=spec["cfg"], state_overrides=spec["st"], param_overrides=spec["par"], opt_overrides=spec["opt"], **spec["k"])
    cut = lambda a: np.asarray(a, float)[lead:lead + n]
    series = {k: cut(made[k]) for k in ("prices", "outdoor", "wind", "rain", "solar")}
    conf = replace(made["optimizer"].config, horizon_hours=spec["hours"])
    start = g.START + timedelta(hours=spec["start"])
    st = replace(made["state"], outdoor_temperature=float(series["outdoor"][0]))
    return made["optimizer"].model.params, conf, st, series, start, spec["extra"]


def solve(name, tap=None, due=5.0, use=0.25, pins=None, tweak=None, grab=None, off=None):
    params, conf, st, s, start, extra = build(name)
    if tap is not None:
        full = float(params.dhw_store.tap_temp_for_store(params.dhw_tank_setpoint))
        at = start + timedelta(hours=due)
        want = tap if not isinstance(tap, str) else full if tap=="full" else full - float(tap[1:])
        params = replace(params, dhw_wish=dhw_schedule.HotWaterBy(at, at + timedelta(hours=use), want))
    if tweak:
        st, s = tweak(st, dict(s))
    opt = HeatPumpOptimizer(ThermalModel(params), conf)
    if grab is not None:
        inner = opt._solve_space

        names = list(__import__("inspect").signature(inner).parameters)

        def seen(*args, **k):
            out = inner(*args, **k)
            got = {**dict(zip(names, args)), **k}
            grab.append((np.array(got["dhw_plan"], float), got["objective"], got["p_max"], None, None))
            return out
        opt._solve_space = seen
    n = len(s["prices"])
    more = {}
    if "caps" in extra:
        more["power_caps_extra"] = np.full(n, params.max_electrical_power * extra["caps"])
    if extra.get("pv"):
        more["pv_surplus"] = np.clip(s["solar"] / 420.0 * 2.5, 0, None)
    if pins is not None:
        more["dhw_pins"] = pins(n, start)
    if off is not None:
        more["off_steps"] = off(n, start)
    t = time.process_time()
    r = opt.optimize(inputs=solve_inputs(initial_state=st, prices=s["prices"], outdoor_temps=s["outdoor"], wind_speeds=s["wind"], precipitation=s["rain"],
                                         solar_radiation=s["solar"], start_time=start, **more))
    return opt, st, s, start, r, time.process_time() - t


def rows(opt, st, s, start, r, due=5.0, use=1.0):
    p = opt.model.params
    space, dhw = np.asarray(r.power_schedule, float), np.asarray(r.dhw_power_schedule, float)
    tap = np.asarray(p.dhw_store.tap_temp_for_store(np.asarray(r.dhw_temp_trajectory, float)), float)
    k = int(round(due / DT)); m = k + int(round(use / DT))
    rooms = np.asarray(r.room_temp_trajectory, float)
    runs_ = []
    for i in np.flatnonzero(dhw > 1e-6):
        if runs_ and runs_[-1][1]==i:
            runs_[-1][1] = i + 1
        else:
            runs_.append([int(i), int(i) + 1])
    hhmm = lambda i: (start + timedelta(hours=i * DT)).strftime("%H:%M")
    return dict(tap=round(float(tap[k]), 2), held=round(float(tap[k:m + 1].min()), 2), sek=round(float(np.sum(s["prices"] * (space + dhw)) * DT), 2),
                dhw_sek=round(float(np.sum(s["prices"] * dhw) * DT), 2), space_kwh=round(float(space.sum() * DT), 2), dhw_kwh=round(float(dhw.sum() * DT), 2),
                room_min=round(float(rooms[1:].min()), 2), end=round(float(tap[-1]), 1), runs=" ".join(f"{hhmm(a)}-{hhmm(b)}" for a, b in runs_),
                last_hour_kwh=round(float(dhw[max(0, k - 4):k].sum() * DT), 2), status=r.status,
                dig=hashlib.sha256(np.concatenate([space, dhw]).tobytes()).hexdigest()[:12])


def met(job):
    name, tap, due = job
    a = solve(name, tap, due)
    p = a[0].model.params
    return dict(rows(*a[:5], due=due), most=round(float(p.dhw_store.tap_temp_for_store(p.dhw_tank_setpoint)), 1), cpu=round(a[5], 1))


def null(job):
    name = job[0]
    opt, st, s, start, r, cpu = solve(name)
    h = hashlib.sha256()
    for k in sorted(vars(r)):
        v = getattr(r, k)
        if "time" in k or "seconds" in k or "_ms" in k:
            continue
        if isinstance(v, np.ndarray):
            h.update(k.encode() + v.tobytes())
        elif isinstance(v, (int, float, str, bool, type(None), list, tuple)):
            h.update(f"{k}={v!r}".encode())
    return dict(rows(opt, st, s, start, r), all=h.hexdigest()[:16], cpu=round(cpu, 1))


def pin(job):
    name, tap, a_, b_, due = job

    def pins(n, start):
        arr = np.full(n, np.nan)
        arr[int(a_ / DT):int(b_ / DT)] = 0.0
        return arr
    got = solve(name, tap, due, pins=pins)
    return dict(rows(*got[:5], due=due), released=[int(x) for x in got[4].manual_released_dhw])


def guard(job):
    f, args = job
    try:
        return f, args, {"met": met, "null": null, "pin": pin}[f](args)
    except Exception:
        return f, args, dict(error=traceback.format_exc()[-900:])


def main():
    a = argparse.ArgumentParser(); a.add_argument("part"); a.add_argument("--jobs", type=int, default=1); a.add_argument("--only", default=""); a.add_argument("--due", default="5")
    a.add_argument("--taps", default="none,45,full"); a = a.parse_args()
    names = [h for h in HOUSES if not a.only or h in a.only.split(",")]
    conv = lambda t: None if t in ("none",) else t if t in ("full",) or t.startswith("-") else float(t)
    jobs = {"met": [("met", (h, conv(t), float(d))) for h in names for d in a.due.split(",") for t in a.taps.split(",")],
            "null": [("null", (h,)) for h in names],
            "pin": [("pin", (h, t, x, y, 5.0)) for h in names for t in (None, 45.0) for x, y in ((0.0, 5.0), (0.0, 7.0))]}[a.part]
    t0 = time.time()

    def out(x):
        print(x[0], json.dumps(x[1]), json.dumps(x[2]), flush=True)
    if a.jobs < 2:
        for j in jobs:
            out(guard(j))
    else:
        with ProcessPoolExecutor(a.jobs) as ex:
            for x in ex.map(guard, jobs):
                out(x)
    print(f"DONE {a.part} jobs={len(jobs)} wall_s={time.time() - t0:.0f}", flush=True)


if __name__=="__main__":
    main()
