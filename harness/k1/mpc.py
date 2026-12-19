"""V2 independent harness for D0-k1-1: does the one-shot J gap of the extra 0.75 start realise in closed loop?

Run from the worktree root (production carries the V2_LEVEL env hook; unset = baseline tree):
    PYTHONPATH=tests/hastub python3 <this> CELL [CELL...]      CELL in plan:<price>:<weather> | coord:<price>
    V2_LEVEL=0.75 PYTHONPATH=tests/hastub python3 <this> ...   (the finder's startset.patch, parametrised)

Own metric: a 24 h receding-horizon loop (re-plan every 2 h, 24 h horizon, plant = the optimizer's own
ThermalModel, i.e. no model error), scoring the EXECUTED schedule:
  sek      = sum((space+dhw kW) * 0.25 h * price)                              (energy bill, SEK)
  floor_dh = sum over steps of max(0, comfort floor(hour) - min(zone temps)) * 0.25    (degree-hours)
  dhw_dh   = sum over steps inside DHW windows of max(0, dhw_min_temp - tank) * 0.25    (degree-hours)
  J0       = production objective_value of the first plan (one-shot sanity vs the finder's cell J)
  Jsum     = sum over replans of the objective_value of each plan's first 2 h? (not separable) -> not used;
             instead end-state value: room/slab/tank at the end of the day are printed so a lower bill
             bought by draining stored heat shows up.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio, time
from datetime import timedelta
from unittest import mock
sys.path[:0] = ["tests", "custom_components"]
import numpy as np
import golden, profiles
from profiles import solve_inputs, DT
from heatpump_optimizer.thermal_model import ThermalState, WeatherSeries
from heatpump_optimizer.dhw_schedule import hour_in_windows

REPLAN = int(2 / DT)
DAY = int(24 / DT)
H = int(24 / DT)
WEATHER = {"summer_typical": "summer_cool", "summer_negative": "summer_cool", "shoulder": "shoulder"}


def tile(a, n):
    a = np.asarray(a, float)
    return np.tile(a, int(np.ceil(n / len(a))))[:n]


def build_plan(price, weather, two_zone=True, dhw=True):
    s = golden.make(two_zone=two_zone, dhw=dhw, price_profile=price, weather_profile=weather)
    return s["optimizer"], s["state"]


def build_coord(price):
    from harness import FakeEntry, FakeHass
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import coordinator as cm
    S = golden.START
    p = profiles.prices(price, S)
    ot, wi, ra, so = profiles.weather(WEATHER.get(price, "winter_cold"), S)
    seen = {}

    async def inline(hass, optimizer, inputs):
        seen["opt"], seen["inp"] = optimizer, inputs
        seen["res"] = optimizer.optimize(inputs=inputs)
        return seen["res"]
    saved = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE
    dt_util.freeze(S)
    try:
        coord = cm.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=golden.coordinator_scenarios()["coord_two_zone"]))
        coord._prices = [{"total": float(p[i % 96]), "starts_at": (S + timedelta(minutes=15 * i)).isoformat(),
                          "level": "NORMAL"} for i in range(192)]
        coord._weather_forecast = [{"datetime": (S + timedelta(hours=h)).isoformat(),
                                    "temperature": float(ot[(4 * h) % 96]), "wind_speed": float(wi[(4 * h) % 96]),
                                    "precipitation": float(ra[(4 * h) % 96]), "humidity": 85.0} for h in range(48)]
        coord._solar_radiation_forecast = [float(so[(4 * h) % 96]) for h in range(48)]
        with mock.patch.object(cm, "_await_optimize", inline):
            asyncio.run(coord.async_run_optimization())
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved
    return seen["opt"], seen["inp"].state, seen["res"].objective_value


def loop(opt, state, price, weather):
    S = golden.START
    span = DAY + H + 4
    pr = tile(profiles.prices(price, S), span)
    ot, wi, ra, so = (tile(a, span) for a in profiles.weather(weather, S))
    model = opt.model
    par = model.params
    dhw = bool(par.dhw_enabled)
    two = bool(par.two_zone_enabled)
    windows = par.dhw_windows if dhw else []
    sek = floor_dh = dhw_dh = 0.0
    J0 = None
    roommin = 99.0
    plans = []
    for step in range(DAY):
        now = S + timedelta(hours=step * DT)
        if step % REPLAN == 0:
            if os.environ.get("V2_WARM") and plans:
                opt._prev_shipped_plan = np.asarray(plan.power_schedule, dtype=float).copy()  # coordinator._warm_seeded
            plan = opt.optimize(inputs=solve_inputs(
                initial_state=state, prices=pr[step:step + H], outdoor_temps=ot[step:step + H],
                wind_speeds=wi[step:step + H], precipitation=ra[step:step + H], solar_radiation=so[step:step + H],
                start_time=now))
            plans.append(plan.objective_value)
            if J0 is None:
                J0 = plan.objective_value
        k = step % REPLAN
        sp = float(plan.power_schedule[k])
        dp = float(plan.dhw_power_schedule[k]) if plan.dhw_power_schedule else 0.0
        w = WeatherSeries(outdoor_temps=ot[step:step + 1], wind_speeds=wi[step:step + 1],
                          precipitation=ra[step:step + 1], solar_radiation=so[step:step + 1])
        if dhw:
            es = []
            room, slab, upper, lower, tank, *_ = model.simulate_trajectory_with_dhw(
                initial_state=state, space_power_schedule=np.array([sp]), dhw_power_schedule=np.array([dp]),
                weather=w, step_hours=np.array([now.hour + now.minute / 60.0]), dt_hours=DT, end_state=es)
            state = es[-1]
            tankT = float(tank[-1])
        else:
            room, slab, upper, lower, *_ = model.simulate_trajectory(
                initial_state=state, power_schedule=np.array([sp]), weather=w, dt_hours=DT)
            state = ThermalState(
                room_temperature=float(room[-1]), slab_temperature=float(slab[-1]),
                outdoor_temperature=float(ot[step]), upper_floor_temperature=float(upper[-1]),
                lower_floor_temperature=float(lower[-1]), dhw_temperature=state.dhw_temperature,
                buffer_tank_temperature=state.buffer_tank_temperature,
                wood_tank_temperature=state.wood_tank_temperature,
                dhw_hours_since_legionella=state.dhw_hours_since_legionella)
            tankT = None
        r = min(float(upper[-1]), float(lower[-1])) if two else float(room[-1])
        roommin = min(roommin, r)
        fl = opt.config.get_temp_bounds((now.hour + now.minute / 60.0 + DT) % 24)[0]
        floor_dh += max(0.0, fl - r) * DT
        if dhw and hour_in_windows((now.hour + now.minute / 60.0 + DT) % 24, windows):
            dhw_dh += max(0.0, par.dhw_min_temp - tankT) * DT
        sek += (sp + dp) * DT * float(pr[step])
    return dict(J0=J0, sek=sek, floor_dh=floor_dh, dhw_dh=dhw_dh, roommin=roommin,
                end_room=float(state.room_temperature), end_upper=float(state.upper_floor_temperature or 0),
                end_lower=float(state.lower_floor_temperature or 0), end_slab=float(state.slab_temperature),
                end_tank=float(state.dhw_temperature), sumJ=float(np.sum(plans)))


if __name__ == "__main__":
    lvl = os.environ.get("V2_LEVEL", "base") + ("+warm" if os.environ.get("V2_WARM") else "")
    for cell in sys.argv[1:]:
        kind, *rest = cell.split(":")
        if kind == "plan":
            opt, st = build_plan(rest[0], rest[1])
            weather = rest[1]
            Jcell = None
        else:
            opt, st, Jcell = build_coord(rest[0])
            weather = WEATHER.get(rest[0], "winter_cold")
        r = loop(opt, st, rest[0], weather)
        print(f"RESULT {cell} level={lvl} " + " ".join(f"{k}={v:.4f}" for k, v in r.items())
              + (f" Jcell={Jcell:.6f}" if Jcell is not None else "") + f" load1={os.getloadavg()[0]:.2f}", flush=True)
