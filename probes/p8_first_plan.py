"""The first plan after a start, for zone groups whose tank nothing reads: from the level each tree starts at.

    python3 p8_first_plan.py <tree> [part of the name]        Group: r13-one-engine-end.

The level is the tree's own (TankMemory.stand_in, else the constructor's), and the plan is the tree's own. Beside it the
plan from a tank read at 33 degrees, which is what the house has after a normal day."""
import logging
import sys
from dataclasses import replace
from datetime import datetime, timezone
from types import SimpleNamespace

from lib import use

name = use(sys.argv[1])
logging.disable(logging.CRITICAL)
import numpy as np  # noqa: E402
from heatpump_optimizer import optimizer as om, tank_memory as tm, zone_answers as za  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
from profiles import solve_inputs  # noqa: E402

N = 96
T = np.arange(N) / 4.0
AT = datetime(2026, 1, 13, 17, tzinfo=timezone.utc)
PRICE = 1.0 + 1.2 * np.exp(-((T - 14.0) / 1.5) ** 2) + 1.6 * np.exp(-((T - 1.5) / 2.0) ** 2)
GROUPS = [za.ZoneAnswer("a", ("sensor.a",), "slab", 50.0), za.ZoneAnswer("b", ("sensor.b",), "direct", 50.0, 1.4), za.ZoneAnswer("c", ("sensor.c",), "direct", 30.0, 1.0, 19.0)]
for house in ("one zone", "three groups", "two floors", "three groups beside two floors"):
    for valve in ("none", "manual"):
        for volume in (35.0, 300.0):
            if len(sys.argv) > 2 and sys.argv[2] not in f"{house} | valve {valve}":
                continue
            cfg = {"indoor_temp_entity": "sensor.room", "room_temperature_entities": ["sensor.a", "sensor.b", "sensor.c"], "heat_pump_max_electrical_power": 3.0,
                   "heat_pump_cop_nominal": 4.0, "dhw_enabled": False, "buffer_tank_volume": volume, "mixing_valve_mode": valve}
            if "two floors" in house:
                cfg.update({"two_zone_mode": "on", "upper_floor_heat_loss": 0.10, "lower_floor_heat_loss": 0.12})
            if "groups" in house:
                cfg["zone_groups"] = za.build_groups(GROUPS, cfg, ThermalParameters.from_config(cfg))
            p = ThermalParameters.from_config(cfg)
            level, source = tm.TankMemory.stand_in(SimpleNamespace(records={}), p, EntryConfig.from_mapping(cfg), AT)("buffer")
            begun = ThermalState().buffer_tank_temperature if level is None else level
            rows = []
            for tank in (begun, 33.0):
                opt = om.HeatPumpOptimizer(ThermalModel(p), replace(om.OptimizationConfig.from_mapping(cfg), horizon_hours=24, time_step_minutes=15))
                start = ThermalState(room_temperature=20.4, slab_temperature=23.0, upper_floor_temperature=20.6, lower_floor_temperature=20.2, buffer_tank_temperature=tank, outdoor_temperature=-4.0,
                                     **({"zone_temperatures": (20.4, 20.9, 19.0), "zone_slab_temperatures": (23.0, 24.0, 19.0)} if p.nzone_active else {}))
                plan = opt.optimize(inputs=solve_inputs(initial_state=start, prices=PRICE, outdoor_temps=-4.0 + 4.0 * np.cos((T - 22.0) * np.pi / 12.0), wind_speeds=np.full(N, 3.0),
                                                        precipitation=np.zeros(N), solar_radiation=np.zeros(N), start_time=AT))
                power = np.asarray(plan.power_schedule, dtype=float)
                rows.append(f"from {tank:.0f}: first hour {power[:4].sum() / 4:.3f} kWh, day {power.sum() / 4:.3f} kWh, cost {float(power @ PRICE) / 4:.3f}")
            print(f"{name} {house} | valve {valve} | {volume:.0f} l | level {level} {source}: " + "; ".join(rows), flush=True)
