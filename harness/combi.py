"""A combi store: heating water and hot water in one tank. The product's step beside the same house under the plain thermostat, 30 days.

Run as arms.py. plain: both houses heat rooms and water alike, the saving is 0. shift: the rooms 1 K up in the cheapest 8 hours and 1 K down
in the dearest 8, and hot water bought in the cheapest 6. The house is the model itself (taps and charge included) with its loss scaled.
"""
import arms, os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace


def one(job):
    name, ctl, loss, days = job
    import kinds, month
    from heatpump_optimizer.zone_physics import WalkTrail
    from heatpump_optimizer import saving_house as SH
    from heatpump_optimizer.optimizer import HeatPumpOptimizer
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalState, WeatherSeries
    opt, _c, _g = kinds.build(kinds.houses()[name], {}); p = opt.model.params; real = HeatPumpOptimizer(ThermalModel(month.scaled(p, loss)), opt.config)
    O, U, P = arms.sky("jan", days + 5, 11); heat = opt._stored_thermal_energy
    ser = lambda x, y: WeatherSeries(outdoor_temps=np.full(2, x), wind_speeds=np.full(2, 2.), precipitation=np.zeros(2), solar_radiation=np.full(2, y))
    s = t = ThermalState(room_temperature=21., slab_temperature=22., upper_floor_temperature=21., lower_floor_temperature=21., buffer_tank_temperature=45., dhw_temperature=50.)
    hr = np.arange(48) / 2; want = np.where((hr >= 22) | (hr < 6.5), 19.5, 21.); house = (None, None); tot = dict.fromkeys("paid kwh twin dh kw sh water twater".split(), 0.); cops = []
    def go(st, kw, dw, x, y, k):
        trail = WalkTrail(); real.model.simulate_trajectory_with_dhw(st, np.full(2, kw), np.full(2, dw), ser(x, y), step_hours=np.array([k % 48 / 2, k % 48 / 2 + .25]), dt_hours=.25, trail=trail); return trail.states[-1]
    for k in range((days + 3) * 48):
        q = k % 48; x, y, pr = float(O[k]), float(U[k]), float(P[k]); goal = float(want[q]); day = P[k - q:k - q + 48]; r = np.argsort(np.argsort(day, kind="stable"), kind="stable")[q]
        aim = goal + (0. if ctl == "plain" else 1. if r < 16 else -1. if r >= 32 else 0.); th = lambda st, a, g: opt._compute_baseline_power(ser(x, y), st, .25, np.full(2, a), start=g)
        held = lambda st: float(np.clip((50. - st.dhw_temperature) * p.dhw_store.capacity_kwh_per_c / .5 / opt.model.marginal_cop(x, "dhw", 50.) + .15, 0., 2.5))
        kw, tkw = float(np.mean(th(s, aim, s)[0])), float(np.mean(th(t, goal, t)[0])); tdw = held(t); dw = tdw if ctl == "plain" else held(s) if r < 12 else 0.
        e, f = go(s, kw, dw, x, y, k), go(t, tkw, tdw, x, y, k)
        gap = house[0] or {}
        now = SH.step(opt, gap, s, e, {"electrical_power": kw, "outdoor_temp": x, "wind_speed": 2., "precipitation": 0., "solar_radiation": y, "humidity": None, "external_heat_kw": 0.}, .5, goal, fire=False, taught=house[1]); house = (now.gap, now.taught)
        if k >= 144:
            E = .5 * pr; tot["paid"] += (kw + dw) * E; tot["kwh"] += (kw + dw) * .5; tot["twin"] += (tkw + tdw) * E; tot["dh"] += heat(e) - heat(s) - heat(f) + heat(t); tot["kw"] += (now.kw + tdw) * E; tot["sh"] += now.stored_kwh
            tot["water"] += dw * .5; tot["twater"] += tdw * .5; cops.append(opt.model.compute_cop(x))
        s, t = e, f
    each = tot["paid"] / tot["kwh"] / np.mean(cops); true = tot["twin"] - tot["paid"] + tot["dh"] * each; shown = tot["kw"] - tot["paid"] + tot["sh"] * each
    return f"{name:14s} {ctl:6s} loss x{loss:.2f} bill {tot['paid']:7.1f} true {true:7.1f} shown {shown:7.1f} off {shown - true:+6.1f} ({100 * (shown - true) / tot['paid']:+.1f}% of bill) | water kWh real {tot['water']:.0f} thermostat {tot['twater']:.0f} | tank gap {now.gap['buffer_tank_temperature']:+.1f}"


if __name__ == "__main__":
    jobs = [(n, c, l, int((sys.argv[1:] or [30])[0])) for n in ("1z combi dhw", "2z combi dhw") for c in ("plain", "shift") for l in (1., .87)]
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "4"))) as ex:
        for r in ex.map(one, jobs): print(r, flush=True)
