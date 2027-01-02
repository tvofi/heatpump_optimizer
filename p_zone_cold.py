"""A healthy house with a room list, no indoor sensor, and one zone without an emitter (a garage, a conservatory) colder than
its own target: what the cold alarm reads, beside what the rails of the same file read. Real zone configs, real floors."""
import types
from datetime import datetime, timedelta, timezone
import harness  # noqa: F401
import numpy as np
from heatpump_optimizer import away, cold_watch, pump_schedule, rooms
from heatpump_optimizer.optimizer import OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalParameters, ThermalState
from heatpump_optimizer.zone_groups import ZoneGroupSpec
from heatpump_optimizer.zone_solver import zone_comforts
import dataclasses

NOW = datetime(2027, 1, 11, 12, 0, tzinfo=timezone.utc)


def house(names, cold_target, cold_reads, warm_reads=21.0, warm_zones=1):
    groups = tuple(ZoneGroupSpec(f"z{i}", names[i], (f"sensor.r{i}",), from_house=True) for i in range(warm_zones)) + (
        ZoneGroupSpec("cold", names[-1], ("sensor.cold",), emitter_share=0.0, comfort_day_c=cold_target, from_house=True),)
    cfg = dataclasses.replace(OptimizationConfig(), zones=zone_comforts(groups))
    floors = away.delivered_floors_c(cfg, None, NOW, frozenset(), -10.0, lambda t: None)
    readings = [rooms.RoomReading(f"sensor.r{i}", warm_reads) for i in range(warm_zones)] + [rooms.RoomReading("sensor.cold", cold_reads)]
    params = types.SimpleNamespace(two_floors=False, zone_groups=groups)
    room, floor = pump_schedule.measured_beside_floor(params, None, floors, readings)
    cold, at = cold_watch.Cold(), None
    for i in range(0, 24 * 4):
        was, cold = cold, cold_watch.step(cold, NOW + timedelta(minutes=15 * i), room, floor, True)
        if cold.standing and not was.standing:
            at = i / 4
    return floors, room, floor, at


print("house floor, default config:", OptimizationConfig().min_temp, "comfort", OptimizationConfig().comfort_temp_day)
for warm in (1, 2, 3):
    for target, reads in ((16.0, 8.0), (16.0, 5.0), (14.0, 3.0), (12.0, 2.0), (12.0, -2.0), (10.0, 0.0), (10.0, -5.0)):
        floors, room, floor, at = house(["Living", "Bedrooms", "Office", "Garage"], target, reads, warm_zones=warm)
        print(f"{warm} heated zone(s) at 21.0, one without emitter, target {target:4.1f}, reads {reads:5.1f}: floors {[round(f, 1) for f in floors]}"
              f" mean {room:5.2f} beside {floor:5.2f} -> {'ALARM after %.2f h' % at if at is not None else 'none'}")
