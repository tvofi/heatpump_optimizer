"""Hot water at the stated return from an absence, against the rooms' temperature.

Closed loop of 15-minute real coordinator cycles from 12 h before an away calendar's end_time to 3 h
after it. The plant is the published plan: the next tank and room readings are the plan's own next step.
RESULT tank_at_return: the tank at the return, against the configured minimum.
RESULT dhw_restored_h: hours before the return at which the solve first plans with the configured minimum.
Run from a tree's root: PYTHONPATH=tests/hastub:custom_components:tests python3 <this> [--room C] [--out C] [--present]
--present: null control, the same house with nobody away.
"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import FakeState, const, coordinator, datetime, freeze, new_entry, new_hass, save, solve, timedelta, timezone  # noqa: E402
from heatpump_optimizer import away as away_mode  # noqa: E402


def arg(name, default):
    return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


ROOM, OUT, TANK, PMAX = arg("--room", 22.0), arg("--out", 15.0), arg("--tank", 22.0), arg("--pmax", 0.0)
LITRES = arg("--litres", 0.0)
PRESENT = "--present" in sys.argv
RETURN = datetime(2026, 5, 14, int(arg("--hour", 17)), 0, tzinfo=timezone.utc)
LEAD = arg("--lead", 5.0)
START = RETURN - timedelta(hours=LEAD)


def main():
    freeze(START)
    hass = new_hass({"calendar.away": FakeState("off" if PRESENT else "on", attributes={
        "start_time": (START - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S"),
        "end_time": RETURN.strftime("%Y-%m-%d %H:%M:%S")})})
    hass.states.set("sensor.indoor", FakeState(f"{ROOM}"))
    hass.states.set("sensor.tank", FakeState(f"{TANK}"))
    data = {const.CONF_DHW_ENABLED: True, const.CONF_DHW_TEMP_ENTITY: "sensor.tank"}
    if PMAX:
        data[next(getattr(const, n) for n in ("CONF_HEAT_PUMP_MAX_POWER", "CONF_MAX_POWER", "CONF_MAX_ELECTRIC_POWER") if hasattr(const, n))] = PMAX
    if LITRES:
        data[const.CONF_DHW_TANK_VOLUME] = LITRES
    entry = new_entry(hass, data=data, entry_id="atr")
    assert save(hass, entry, "away", {const.CONF_AWAY_PRESENCE_ENTITY: "calendar.away", const.CONF_AWAY_TEMPERATURE: 16.0},
                after_save=const.AFTER_SAVE_CLOSE).get("type") == "create_entry"
    coord = coordinator(hass, entry, START)
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4), "starts_at": (START + timedelta(hours=h - 2)).isoformat(),
                      "level": "NORMAL"} for h in range(80)]
    coord._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": OUT,
                                "wind_speed": 3.0, "precipitation": 0.0, "humidity": 70.0} for h in range(80)]
    room, tank, at, restored, first, ready, rec = ROOM, TANK, None, None, None, None, None
    params = coord._ctx._thermal_params
    for i in range(int((LEAD + 1) * 4) + 1):
        t = START + timedelta(minutes=15 * i)
        left = (RETURN - t).total_seconds() / 3600.0
        freeze(t)
        if left <= 0:
            at = tank if at is None else at
            hass.states.set("calendar.away", FakeState("off", attributes={}))
        hass.states.set("sensor.indoor", FakeState(f"{room:.3f}"))
        hass.states.set("sensor.tank", FakeState(f"{tank:.3f}"))
        _r, view = solve(coord)
        plan, st = coord._optimization_result, coord._away_state
        _c, dhw = away_mode.solve_bands(coord._ctx._opt_config, params, st)
        if restored is None and dhw["dhw_min_temp"] == params.dhw_min_temp:
            restored = left
        if rec is None and getattr(st, "recovery_active", False):
            rec = left
        if first is None and plan.dhw_power_schedule and plan.dhw_power_schedule[0] > 0.05:
            first = left
        if ready is None and tank >= params.dhw_min_temp - 0.5:
            ready = left
        room, tank = float(plan.room_temp_trajectory[1]), float(plan.dhw_temp_trajectory[1])
    f = lambda x: "never" if x is None else f"{x:.2f}"
    print(f"RESULT configured_min={params.dhw_min_temp:.1f} C away_min={coord._away_state.dhw_min_temperature or 'home'} tank_l={params.dhw_tank_volume} pmax={params.max_electrical_power}")
    print(f"RESULT tank_at_return={at:.2f} C short={max(0.0, params.dhw_min_temp - at):.2f} K")
    print(f"RESULT dhw_restored_h={f(restored)} rooms_recovery_h={f(rec)} first_charge_h={f(first)} tank_ready_h={f(ready)} (hours before the return)")


main()
