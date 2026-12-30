"""Does a standing space pump teach the in-memory valve curve shift, and does it move the plan?

Run from the repo root:
    PYTHONPATH=tests/hastub:custom_components:tests python3 <this file>
Writes nothing in the tree. Parts: A unit, B coordinator input cycle + pump drive, C optimizer,
D optimizer against a noise floor.
"""
import asyncio
import logging
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import datetime, timedelta
from types import SimpleNamespace

import numpy as np
from harness import FakeEntry, FakeHass, FakeState, UTC
from homeassistant.util import dt as dt_util
import solve_state  # noqa: F401  test-only setters for the published plan
from profiles import prices as profile_prices, solve_inputs

from heatpump_optimizer import circulation, const, valve_store
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

logging.disable(logging.CRITICAL)

OUTDOOR, TANK, PIPE = 2.0, 55.0, 24.0
CFG = {  # product defaults for the band; one zone, radiators, manual valve, 500 L
    "target_temperature": const.DEFAULT_TARGET_TEMP, "min_temperature": const.DEFAULT_MIN_TEMP,
    "max_temperature": const.DEFAULT_MAX_TEMP, "comfort_temp_day": const.DEFAULT_COMFORT_TEMP_DAY,
    "comfort_temp_night": const.DEFAULT_COMFORT_TEMP_NIGHT, "mixing_valve_mode": "manual",
    "buffer_tank_volume": 500.0, "upper_floor_emitter": "radiators", "lower_floor_emitter": "radiators",
    "heat_pump_max_power": 6.0, "heat_pump_min_power": 1.0,
}


class Reader:
    def __init__(self, outlet):
        self.values = {const.CONF_VALVE_OUTLET_TEMP_ENTITY: outlet, const.CONF_BUFFER_TANK_TEMP_ENTITY: TANK,
                       const.CONF_INDOOR_TEMP_ENTITY: 0.0}

    def read(self, key):
        v = self.values.get(key)
        return SimpleNamespace(ok=v is not None, ok_value=v, problem=None if v is not None else "not_configured")


def part_a():
    print("=== A: valve_store.observe_valve_shift, unit ===")
    for mode in ("manual", "smart_read", "smart_write"):
        p = ThermalParameters.from_config({**CFG, "mixing_valve_mode": mode})
        model = ThermalModel(p)
        target = p.mixing_valve_target or p.comfort_ceiling
        curve = model.flow_target_for_indoor(target, OUTDOOR)
        print(f"mode={mode}: mixing_valve_target={p.mixing_valve_target} comfort_ceiling={p.comfort_ceiling} "
              f"learner target={target} day target={CFG['comfort_temp_day']} curve={curve:.2f} C, "
              f"two_zone={p.two_zone_enabled} buffer_is_store={p.buffer_is_store}")
        for room in (21.0, 21.5, 22.0, 22.9, 23.0, 23.5):
            got = []
            for outlet in (PIPE, curve):
                state = ThermalState(room_temperature=room, outdoor_temperature=OUTDOOR)
                got.append(valve_store.observe_valve_shift(valve_store.ValveCurveShift(), Reader(outlet), model, state, 100.0))
            owner = valve_store.valve_sample_owner(PIPE, TANK, (room,), target)
            print(f"  room={room:5.1f} owner={owner!s:6} shift(outlet {PIPE:.0f}, standing)={got[0]:+7.2f} K"
                  f"   shift(outlet=curve, null)={got[1]:+6.2f} K")


def part_a_variants():
    print("--- A2: size of the taught shift, manual valve, rooms 22 (curve depends on house and weather)")
    for loss in (const.DEFAULT_HOUSE_HEAT_LOSS_COEFFICIENT, 0.30):
        for outdoor in (2.0, -10.0, -20.0):
            p = ThermalParameters.from_config({**CFG, "house_heat_loss_coefficient": loss})
            model = ThermalModel(p)
            curve = model.flow_target_for_indoor(p.comfort_ceiling, outdoor)
            state = ThermalState(room_temperature=22.0, outdoor_temperature=outdoor)
            got = [valve_store.observe_valve_shift(valve_store.ValveCurveShift(), Reader(pipe), model, state, 100.0)
                   for pipe in (20.0, 24.0, 30.0)]
            print(f"  loss={p.heat_loss_coefficient:.2f} kW/K outdoor={outdoor:+5.1f}: curve={curve:5.2f}  "
                  f"shift at standing pipe 20/24/30 C = " + " / ".join(f"{g:+.2f}" for g in got))


T0 = datetime(2026, 3, 10, 12, 0, tzinfo=UTC)


def put(hass, when, **values):
    for name, value in values.items():
        entity = "switch.circ" if name == "circ" else f"sensor.{name}"
        kw = {} if name == "circ" else {"unit": "°C"}
        hass.states.set(entity, FakeState(str(value), last_updated=when, **kw))


async def cycle(coord, when):
    """The coordinator's own input read, then its own pump drive."""
    dt_util.freeze(when)
    try:
        await coord._update_current_state()
        await coord._async_drive_pumps()
    finally:
        dt_util.freeze(None)


async def scenario(name, standing):
    hass = FakeHass({})
    cfg = {**CFG, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
           "space_circulation_pump_entity": "switch.circ", "valve_outlet_temp_entity": "sensor.outlet",
           "buffer_tank_temp_entity": "sensor.tank"}
    coord = Coord(hass, FakeEntry(data=cfg, entry_id=f"shift_{name}"))
    coord._mode = "auto"
    coord._optimization_result = SimpleNamespace(
        power_schedule=[1.0] * 96, dhw_power_schedule=[0.0] * 96, optimal_setpoints=[21.0] * 96,
        room_temp_trajectory=[], timestamps=[T0 + timedelta(minutes=15 * i) for i in range(96)])
    coord._current_action = {"heat_pump_on": True, "displace_value": 0.0}
    coord._plan_is_stale = lambda *a, **k: False
    curve = ThermalModel(ThermalParameters.from_config(cfg)).flow_target_for_indoor(const.DEFAULT_MAX_TEMP, OUTDOOR)
    # minute, room, outlet, switch state as the pump entity reports it, its last change
    if standing:
        steps = [(0, 23.5, round(curve, 2), "on", -180), (15, 22.0, PIPE, "off", 1),
                 (30, 22.0, PIPE, "off", 1), (45, 22.0, PIPE, "off", 1),
                 (90, 20.9, PIPE, "off", 1), (105, 20.9, round(curve, 2), "on", 91)]
    else:
        steps = [(m, r, round(curve, 2), "on", -180) for m, r in ((0, 22.0), (15, 22.0), (30, 22.0))]
    print(f"-- {name}: curve at {const.DEFAULT_MAX_TEMP} C = {curve:.2f}")
    for minute, room, outlet, pump, changed in steps:
        when = T0 + timedelta(minutes=minute)
        put(hass, when, indoor=room, outdoor=OUTDOOR, tank=TANK, outlet=outlet)
        put(hass, T0 + timedelta(minutes=changed), circ=pump)
        before = len(hass.services.calls)
        await cycle(coord, when)
        sent = [c[1] for c in hass.services.calls[before:] if "turn_" in c[1]]
        dt_util.freeze(when)
        frozen = coord._learning_frozen("indoor_temp_entity")
        dt_util.freeze(None)
        held = circulation._standing(coord.entry)
        ctx = getattr(coord, "_ctx", coord)
        print(f"  t+{minute:3d} room={room} outlet={outlet} pump={pump}: stand={held.tank.holds} alone={held.alone} "
              f"sent={sent} flow_of={circulation.flow_of(coord)} frozen={frozen} "
              f"params.shift={ctx._thermal_params.valve_curve_shift_k:+.2f} "
              f"model.shift={coord._thermal_model.params.valve_curve_shift_k:+.2f}")
    return coord


def part_b():
    print("\n=== B: coordinator _update_current_state + _async_drive_pumps ===")

    async def both():
        await scenario("standing", True)
        await scenario("null_pump_on", False)

    asyncio.run(both())


def part_c(learnt):
    print(f"\n=== C: optimizer, shift 0 vs learnt {learnt:+.2f} K (1e-9 is the solver-noise control; -6 and -15 are injected, not learnt here); outdoor {OUTDOOR} C, winter_typical prices, 24 h ===")
    start = datetime(2026, 1, 15, 0, 0)
    price = np.asarray(profile_prices("winter_typical", start), dtype=float)[:96]
    out, calm = np.full(96, OUTDOOR), np.zeros(96)
    for room in (22.0, 21.3):
        state = ThermalState(room_temperature=room, slab_temperature=room + 0.5, outdoor_temperature=OUTDOOR,
                             upper_floor_temperature=room, lower_floor_temperature=room,
                             buffer_tank_temperature=TANK)
        plans, models = {}, {}
        for shift in (0.0, 1e-9, learnt, -6.0, -15.0):
            p = ThermalParameters.from_config(CFG)
            p.dhw_enabled = False
            p.valve_curve_shift_k = shift
            models[shift] = ThermalModel(p)
            opt = HeatPumpOptimizer(models[shift], replace(OptimizationConfig.from_mapping(CFG),
                                                           horizon_hours=24, time_step_minutes=15))
            plans[shift] = opt.optimize(inputs=solve_inputs(
                initial_state=state, prices=price, outdoor_temps=out, wind_speeds=calm, precipitation=calm,
                solar_radiation=calm, start_time=start))
        print(f"-- start room={room}, tank={TANK}")
        for shift, r in plans.items():
            u = np.asarray(r.power_schedule)
            print(f"  plan shift={shift:+6.2f}: status={r.status} min_room={min(r.room_temp_trajectory):.2f} "
                  f"end_room={r.room_temp_trajectory[-1]:.2f} kWh={u.sum() * .25:.2f} cost={float((u * price).sum()) * .25:.2f} "
                  f"predicted_cost={r.predicted_cost:.2f} max_tank={max(r.buffer_temp_trajectory):.2f} "
                  f"end_tank={r.buffer_temp_trajectory[-1]:.2f}")
        a = np.asarray(plans[0.0].power_schedule)
        for shift, r in plans.items():
            b = np.asarray(r.power_schedule)
            tr = models[0.0].simulate_trajectory(state, b, weather(out, calm), dt_hours=0.25)
            rooms, tank = np.asarray(tr[0]), np.asarray(tr[4])
            print(f"  TRUE model (shift 0) runs plan made with {shift:+6.2f}: room min={rooms.min():.2f} max={rooms.max():.2f} "
                  f"end={rooms[-1]:.2f} h_below_21={int((rooms[1:] < 21.0).sum()) * .25:.2f} "
                  f"h_above_23={int((rooms[1:] > 23.0).sum()) * .25:.2f} cost={float((b * price).sum()) * .25:.2f} "
                  f"kWh={b.sum() * .25:.2f} end_tank={tank[-1]:.2f} | vs shift-0 plan: "
                  f"{int((np.abs(a - b) > 0.05).sum())}/96 steps differ, max {np.abs(a - b).max():.2f} kW, "
                  f"first 4 steps {np.round(b[:4], 2).tolist()}")
        print("  hourly mean kW, shift 0     :", np.round(a.reshape(24, 4).mean(1), 1).tolist())
        print("  hourly mean kW, learnt shift:", np.round(np.asarray(plans[learnt].power_schedule).reshape(24, 4).mean(1), 1).tolist())


def weather(out, calm):
    from heatpump_optimizer.thermal_model import WeatherSeries
    return WeatherSeries(outdoor_temps=out, wind_speeds=calm, precipitation=calm, solar_radiation=calm)


D_CFG = {**CFG, "house_heat_loss_coefficient": 0.30}
D_OUTDOOR, D_PIPE = 1.0, 22.0


def d_setup():
    p0 = ThermalParameters.from_config(D_CFG)
    learnt = valve_store.observe_valve_shift(
        valve_store.ValveCurveShift(), Reader(D_PIPE), ThermalModel(p0),
        ThermalState(room_temperature=22.0, outdoor_temperature=D_OUTDOOR), 100.0)
    ocfg = replace(OptimizationConfig.from_mapping(D_CFG), horizon_hours=24, time_step_minutes=15)
    start = datetime(2026, 1, 15, 0, 0)
    times = [start + timedelta(minutes=15 * i) for i in range(96)]
    comfort = np.array([ocfg.get_comfort_temp(t.hour + t.minute / 60.0, t) for t in times])
    return p0, learnt, ocfg, start, comfort


def d_scenario(case):
    """Five plans for one (price profile, tank, room); returns (printed lines, verdicts)."""
    profile, tank0, room = case
    p0, learnt, ocfg, start, comfort = d_setup()
    cfg, outdoor = D_CFG, D_OUTDOOR
    out, calm = np.full(96, outdoor), np.zeros(96)
    shifts = {"0": 0.0, "1e-9": 1e-9, "-0.05": -0.05, "+0.05": 0.05, "learnt": learnt}
    price = np.asarray(profile_prices(profile, start), dtype=float)[:96]
    lines, verdicts = [], []
    state = ThermalState(room_temperature=room, slab_temperature=room + 0.5, outdoor_temperature=outdoor,
                         upper_floor_temperature=room, lower_floor_temperature=room, buffer_tank_temperature=tank0)
    lines.append(f"-- {profile} tank={tank0:.0f} room={room}")
    got = {}
    for name, shift in shifts.items():
        models = []
        for value in (shift, 0.0):
            par = ThermalParameters.from_config(cfg)
            par.dhw_enabled = False
            par.valve_curve_shift_k = value
            models.append(ThermalModel(par))
        plan = HeatPumpOptimizer(models[0], ocfg).optimize(inputs=solve_inputs(
            initial_state=state, prices=price, outdoor_temps=out, wind_speeds=calm, precipitation=calm,
            solar_radiation=calm, start_time=start))
        u = np.asarray(plan.power_schedule)
        tr = models[1].simulate_trajectory(state, u, weather(out, calm), dt_hours=0.25)
        rooms, slab, tank = (np.asarray(tr[i]) for i in (0, 1, 4))
        cost = float((u * price).sum()) * .25
        tank_kwh = p0.buffer_tank_thermal_mass * (tank[-1] - 20.0) / p0.cop_nominal
        house_kwh = (p0.room_thermal_mass * (rooms[-1] - 20.0) + p0.slab_thermal_mass * (slab[-1] - 20.0)) / p0.cop_nominal
        m = got[name] = {
            "cost": cost, "obj_tank": cost - tank_kwh * price.mean(), "obj_tank_cheap": cost - tank_kwh * price.min(),
            "obj_all": cost - (tank_kwh + house_kwh) * price.mean(),
            "degh": float(np.maximum(0.0, comfort - rooms[1:]).sum()) * .25}
        lines.append(f"   {name:>6}: cost={cost:6.2f} kWh={u.sum() * .25:5.2f} min_room={rooms.min():.2f} end_room={rooms[-1]:.2f} "
              f"end_tank={tank[-1]:.2f} obj_tank={m['obj_tank']:6.2f} obj_tank_cheap={m['obj_tank_cheap']:6.2f} "
              f"obj_all={m['obj_all']:6.2f} degh={m['degh']:6.2f} first_kW={u[0]:.2f}")
    line = []
    for key in ("obj_tank", "obj_tank_cheap", "obj_all", "degh"):
        floor = max(abs(got[n][key] - got["0"][key]) for n in ("1e-9", "-0.05", "+0.05"))
        delta = got["learnt"][key] - got["0"][key]
        word = "HARM" if delta > floor + 1e-9 else "BETTER" if delta < -floor - 1e-9 else "within"
        verdicts.append((key, word, delta, floor))
        line.append(f"{key} {delta:+.2f} (floor {floor:.2f}) {word}")
    lines.append("   learnt minus 0: " + "; ".join(line))
    return lines, verdicts


def part_d():
    """House loss 0.30, outdoor +1 C (the stop may hold), pipe 22 C = room 22: the coolest pipe in heated rooms."""
    p0, learnt, ocfg, _start, comfort = d_setup()
    curve = ThermalModel(p0).flow_target_for_indoor(p0.comfort_ceiling, D_OUTDOOR)
    print(f"=== D: loss 0.30 kW/K, outdoor {D_OUTDOOR:+.0f} C, pipe {D_PIPE:.0f} C; curve {curve:.2f}, learnt shift {learnt:+.2f} K ===")
    print(f"comfort target by hour: {sorted(set(comfort.tolist()))} C (day {ocfg.day_start_hour}-{ocfg.day_end_hour}); "
          f"C_tank={p0.buffer_tank_thermal_mass:.3f} C_room={p0.room_thermal_mass:.2f} C_slab={p0.slab_thermal_mass:.2f} kWh/K; "
          f"COP for end heat={p0.cop_nominal:.2f}")
    print("all rows: plan run under the TRUE model (shift 0). obj_tank = cost - end tank heat above 20 C / COP * price; "
          "obj_all adds end room and slab heat. price = horizon mean (cheap: horizon minimum). degh = degree-hours under target.")
    cases = [(profile, tank0, room) for profile in ("winter_typical", "winter_extreme")
             for tank0 in (55.0, 45.0) for room in (22.0, 21.3)]
    verdicts = []
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as pool:
        for lines, found in pool.map(d_scenario, cases):
            print("\n".join(lines))
            verdicts += found
    print("--- D summary over 8 scenarios, learnt minus shift-0 against the noise floor (positive is worse)")
    for key in ("obj_tank", "obj_tank_cheap", "obj_all", "degh"):
        rows = [v for v in verdicts if v[0] == key]
        print(f"  {key:14}: HARM {sum(v[1] == 'HARM' for v in rows)}, BETTER {sum(v[1] == 'BETTER' for v in rows)}, "
              f"within {sum(v[1] == 'within' for v in rows)}; delta {min(v[2] for v in rows):+.2f}..{max(v[2] for v in rows):+.2f}, "
              f"floor up to {max(v[3] for v in rows):.2f}")


if __name__ == "__main__":
    part_a()
    part_a_variants()
    part_b()
    p = ThermalParameters.from_config(CFG)
    target = p.comfort_ceiling
    part_c(valve_store.observe_valve_shift(
        valve_store.ValveCurveShift(), Reader(PIPE), ThermalModel(p),
        ThermalState(room_temperature=22.0, outdoor_temperature=OUTDOOR), 100.0))
    print()
    part_d()
