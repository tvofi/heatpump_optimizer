"""Closed loop of one house on tests/house_plant.py's plant under an outside power limit, per rule for a limit no level fits under.

Run: PYTHONPATH=tests/hastub python3 cf_loop.py --house H --limit none|low|zero3h|eve|day --rule off|trim|hold|reach|built --span all|now
"""
import argparse, dataclasses, json, os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
R = os.environ.get("REPO", os.getcwd())
sys.path[:0] = [f"{R}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
from datetime import datetime, timedelta
import logging
logging.disable(logging.CRITICAL)
import numpy as np
import house_plant as HP
import generality_matrix as gm
from profiles import prices, weather, solve_inputs
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, WeatherSeries

BASE = {"target_temperature": 21.0, "min_temperature": 19.0, "max_temperature": 23.0,
        "heat_loss_coefficient": 0.2, "heat_pump_max_power": 5.0, "heat_pump_min_power": 1.0, "compressor_modulation": "modulating",
        "dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_setpoint": 52.0, "dhw_min_temperature": 43.0,
        "dhw_daily_consumption": 180.0, "dhw_windows": "06:00-08:30, 17:00-22:00", "buffer_tank_volume": 35.0, "window_area": 15.0}
ONOFF = {"compressor_modulation": "on_off", "heat_pump_min_power": 3.5, "heat_pump_max_power": 3.5}
TWO = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 4.5, "upper_floor_heat_loss": 0.10,
       "lower_floor_heat_loss": 0.09, "inter_zone_heat_transfer": 0.3, "radiator_power_fraction": 0.4}
NODHW = {"dhw_enabled": False}
BUF = {"buffer_tank_volume": 500.0, "mixing_valve_mode": "smart_read"}
MAN = {"buffer_tank_volume": 500.0, "mixing_valve_mode": "manual"}
HOUSES = {
    "one": {}, "one_onoff": ONOFF, "one_nodhw_onoff": {**ONOFF, **NODHW}, "one_nodhw": NODHW,
    "two": TWO, "two_onoff": {**TWO, **ONOFF}, "buf": BUF, "buf_onoff": {**BUF, **ONOFF}, "man_onoff": {**MAN, **ONOFF},
    "two_buf_onoff": {**TWO, **BUF, **ONOFF},
}


def config(name):
    if name.startswith("combi"):
        return gm.two_tanks({**BASE, **BUF, **(ONOFF if "onoff" in name else {})})
    return {**BASE, **HOUSES[name]}


def limit_at(kind, hour):
    if kind == "low":
        return 0.5  # stands for the whole run, under every pump's lowest level
    if kind == "day":
        return 2.0  # stands for the whole run
    if kind in ("zero3h", "eve") and 17 <= hour < 20:
        return 0.0 if kind == "zero3h" else 2.0
    return None


def main():
    a = argparse.ArgumentParser()
    for name, default in (("--house", "one"), ("--limit", "none"), ("--rule", "off"), ("--span", "all"), ("--weather", "winter_cold")):
        a.add_argument(name, default=default)
    a.add_argument("--days", type=int, default=2)
    a.add_argument("--lead", type=int, default=2)
    o = a.parse_args()
    cfg = config(o.house)
    p = ThermalParameters.from_config(cfg)
    p.dhw_enabled = hot = bool(cfg["dhw_enabled"])
    model = ThermalModel(p)
    onoff = cfg["compressor_modulation"] == "on_off"
    opt = HeatPumpOptimizer(model, OptimizationConfig(
        horizon_hours=24, time_step_minutes=30, target_temp=21.0, min_temp=19.0, max_temp=23.0, clamp_planned_levels=onoff))
    start = datetime(2026, 1, 15)
    n = o.days * 48
    span = n + 100

    def tile(s):
        return np.tile(np.asarray(s, float)[:96].reshape(48, 2).mean(axis=1), span // 48 + 1)[:span]

    px = tile(prices("winter_typical", start))
    ot, wi, ra, so = (tile(x) for x in weather(o.weather, start))
    s = HP.House(cfg, p, 1, min(40.0, p.buffer_max_temp - 5))
    lo, hi, tap = float(p.min_electrical_power), float(p.max_electrical_power), float(p.dhw_min_temp)
    held = running = False
    starts = brk = lifted = 0
    cost = kwh = over = deg = told = 0.0
    lowest = tank_low = 99.0
    e0 = s.held()

    def need_from(st, k, hour):
        """Steps a stopped pump may still wait before the rooms or the tank go under their floor."""
        z = np.zeros(48)
        we = WeatherSeries(outdoor_temps=ot[k:k+48], wind_speeds=wi[k:k+48], precipitation=ra[k:k+48], solar_radiation=so[k:k+48])
        if hot:
            tr = model.simulate_trajectory_with_dhw(initial_state=st, space_power_schedule=z, dhw_power_schedule=z, weather=we,
                                                    step_hours=np.array([(hour + i * .5) % 24 for i in range(48)]), dt_hours=.5)
        else:
            tr = model.simulate_trajectory(initial_state=st, power_schedule=z, weather=we, dt_hours=.5)
        room = np.minimum(tr[2], tr[3]) if p.two_zone_enabled else np.asarray(tr[0])
        bad = room < 19.0
        if hot:
            bad = bad | (np.asarray(tr[4]) < tap)
        return max(0, (int(np.argmax(bad)) if bad.any() else 48) - o.lead)

    plan = None
    for k in range(n):
        now = start + timedelta(hours=k * .5)
        hour = now.hour + now.minute / 60
        lim = limit_at(o.limit, hour)
        if k % 2 == 0:
            st = HP.measured(s, ot[k])
            caps = None
            if lim is not None:
                caps = np.full(48, hi)
                m = 48 if o.span == "all" else 3 if o.span == "life" else 2
                if lim >= lo or o.rule == "off":
                    caps[:m] = lim
                elif o.rule == "built":
                    caps[:m] = 0.0
                elif o.rule == "trim":
                    caps[:m] = lo
                elif o.rule == "hold":
                    short = min(s.T) < 19.0 or (hot and st.dhw_temperature < tap)
                    clear = min(s.T) >= 19.5 and (not hot or st.dhw_temperature >= tap + 2)
                    held = short or (held and not clear)
                    caps[:m] = lo if held else 0.0
                else:
                    first = need_from(st, k, hour)
                    caps[:m] = 0.0
                    caps[first:m] = lo
                lifted += 1 * bool(caps[0] > lim + 1e-9)
            ins = solve_inputs(
                initial_state=st, prices=px[k:k+48], outdoor_temps=ot[k:k+48], wind_speeds=wi[k:k+48],
                precipitation=ra[k:k+48], solar_radiation=so[k:k+48], start_time=now, power_caps_extra=caps)
            if o.rule == "built" and lim is not None and lim < lo:
                why = np.full(48, "idle_power_limit", dtype=object)
                ins = dataclasses.replace(ins, limits=dataclasses.replace(
                    ins.limits, power_caps_reasons=why, relief=(np.where(np.arange(48) < m, lo, hi), why)))
            plan = opt.optimize(inputs=ins)
            brk += "fail" in plan.status
            told = max(told, float((plan.predictive_info or {}).get("power_cap_breach_c", 0.0)))
        j = k % 2
        sp = float(plan.power_schedule[j])
        dh = float(plan.dhw_power_schedule[j]) if plan.dhw_power_schedule else 0.0
        for mn in range(30):
            s.minute(sp, dh, 0.0, ot[k], so[k], hour + mn / 60, 21.0)
        t = min(s.T)
        lowest = min(lowest, t)
        deg += max(0.0, 19.0 - t) * .5
        if hot:
            tank_low = min(tank_low, s.S[0][0] if s.combi else s.dhw)
        tot = sp + dh
        starts += tot > .1 and not running
        running = tot > .1
        cost += tot * .5 * px[k]
        kwh += tot * .5
        if lim is not None:
            over += max(0.0, tot - lim) * .5
    print("ROW " + json.dumps(dict(
        house=o.house, limit=o.limit, rule=o.rule, span=o.span, cost=round(cost, 2), kwh=round(kwh, 1), over_kwh=round(over, 1),
        room_low=round(lowest, 2), under_Kh=round(deg, 1), tank_low=round(tank_low, 1), missed_h=round(s.missed, 1), starts=int(starts),
        held_delta=round(s.held() - e0, 1), fails=int(brk), told_K=round(told, 2), lifted_h=lifted)), flush=True)


main()
