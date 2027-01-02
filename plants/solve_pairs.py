"""Single solves on a held level against the house's own, rooms and hot water: does a level leave the tank or a room colder below its minimum,
after the product's second solve (room only)? Args: <seed> <count>."""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
sys.path[:0] = ["custom_components", "tests/hastub", "tests"]
import copy, dataclasses, random
from datetime import datetime, timedelta, timezone
import numpy as np
from profiles import house, prices, solve_inputs, weather
from heatpump_optimizer import draw_range, solve_record
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig, _dhw_shortfall_k
from heatpump_optimizer.dhw_planner import hot_water_gaps
from heatpump_optimizer.presets import *
from heatpump_optimizer.presets import BuildingPreset, derive
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState



def first_h(o, r):
    """Hours from now to the first step the tank is short of its requirement; None where it holds."""
    gaps = np.asarray(hot_water_gaps(o._dhw_requirement, r.dhw_temp_trajectory)) if o._dhw_requirement is not None else np.zeros(1)
    at = np.flatnonzero(gaps > 0.05)
    return float(at[0]) / 4 if at.size else None


seed, count = int(sys.argv[1]), int(sys.argv[2])
rng = random.Random(seed)
T0 = datetime(2026, 1, 15, tzinfo=timezone.utc)
for n in range(count):
    kind = rng.choice(["floor", "rad", "two_zone"])
    over = dict(two_zone=True) if kind == "two_zone" else derive(BuildingPreset(structure=STRUCTURE_TIMBER_SLAB, lower_emitter=EMITTER_FLOOR if kind == "floor" else EMITTER_RADIATORS))
    vol, use, pmax = rng.choice([120.0, 200.0, 300.0]), rng.choice([100.0, 200.0, 300.0]), rng.choice([4.0, 6.0])
    cfg = {**house(**over), "dhw_enabled": True, "dhw_tank_volume": vol, "dhw_daily_consumption": use, "heat_pump_max_power": pmax,
           "heat_pump_power_entity": "sensor.p", "space_setpoint_entity": "number.s", "space_setpoint_unit": "return", "pump_duty_mode": "control"}
    params, ec = ThermalParameters.from_config(cfg), EntryConfig.from_mapping(cfg)
    config = dataclasses.replace(OptimizationConfig.from_mapping(cfg), cycling_cost=ec.compressor_cycling_cost)
    wx, px, hour = rng.choice(["winter_cold", "winter_mild", "shoulder"]), rng.choice(["winter_typical", "flat", "winter_moderate"]), rng.randrange(24)
    roll = lambda x: np.roll(np.asarray(x)[:96], -4 * hour)
    out, wind, rain, sun = (roll(x) for x in weather(wx, T0))
    room, tank, level = rng.uniform(17.1, 21.0), rng.uniform(45.0, 54.0), round(rng.uniform(1.4, 0.9 * pmax), 2)
    st = ThermalState(room_temperature=room, slab_temperature=room + 1, outdoor_temperature=float(out[0]), upper_floor_temperature=room,
                      lower_floor_temperature=room, dhw_temperature=tank, buffer_tank_temperature=35.0)
    inp = dataclasses.replace(solve_inputs(initial_state=st, prices=roll(prices(px, T0)), outdoor_temps=out, wind_speeds=wind, precipitation=rain,
                                           solar_radiation=sun, start_time=T0 + timedelta(hours=hour)), compressor_running=True)
    got, reqs, tanks = [], [], []
    for lv in (None, level):
        c, p = solve_record.on_level(config, copy.deepcopy(params), lv)
        o = HeatPumpOptimizer(ThermalModel(p), c)
        r = o.optimize(inputs=copy.deepcopy(inp))
        reqs.append(copy.deepcopy(o._dhw_requirement)); tanks.append(list(r.dhw_temp_trajectory))
        t = np.asarray(r.dhw_temp_trajectory, dtype=float)
        got.append((r.room_gap_k, max(0.0, params.dhw_min_temp - float(t[1:].min())), float(np.clip(params.dhw_min_temp - t[1:], 0, None).sum() / 4),
                    float(np.sum(r.dhw_power_schedule) / 4), float(np.sum(r.power_schedule) / 4), float(r.dhw_breach_cost), _dhw_shortfall_k(o._dhw_requirement, r.dhw_temp_trajectory), first_h(o, r)))
    own, on = got
    # both tanks against the house's own requirement: each solve builds its own, and the two differ
    cross = [_dhw_shortfall_k(reqs[0], t) for t in tanks]
    low = [min(t[1:]) for t in tanks]
    second = on[0] > 0.05 and own[0] < on[0]
    ship = own if second else on
    flag = ("TANK " if ship[6] > own[6] + 0.05 else "") + ("ROOM " if ship[0] > own[0] + 0.05 else "")
    print(f"{kind:8s} {wx:11s} {px:15s} tank {vol:.0f} l use {use:.0f} pmax {pmax} level {level}: room gap own {own[0]:.2f} on {on[0]:.2f}; tank under min, K own {own[1]:.2f} "
          f"on {on[1]:.2f}, Kh {own[2]:.2f} {on[2]:.2f}; kWh tank {own[3]:.1f} {on[3]:.1f} space {own[4]:.1f} {on[4]:.1f}; priced tank breach {own[5]:.2f} {on[5]:.2f}, under the required, K {own[6]:.2f} {on[6]:.2f}, first after h {own[7]} {on[7]}{' second' if second else ''} {flag}; by the own requirement, K {cross[0]:.2f} {cross[1]:.2f}; lowest tank {low[0]:.1f} {low[1]:.1f}", flush=True)
