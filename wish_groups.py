"""A wish in a house of three zone groups: a living room on the house's figures, a bedroom on its own (18/17 °C),
and a hall without an emitter, warmed by its neighbours. One winter day from 16:00, until 22:00.

Per wish: each group's mean air 19-22 h, what it is held to then, and the plan's cost. Ablations: a house wish
that also asks the hall, and one that gives the bedroom the house's figure instead of its own distance.
Run: PYTHONPATH=tests:tests/hastub python3 wish_groups.py
"""
import logging, sys
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
logging.disable(logging.CRITICAL)
from dataclasses import replace
from datetime import datetime
import numpy as np
from profiles import house, prices, weather, solve_inputs
from heatpump_optimizer import optimizer as O, zone_solver as Z
from heatpump_optimizer.comfort_floor import HOUSE, Asked
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.zone_groups import ZoneGroupSpec

S = datetime(2026, 1, 15, 16)
TEN = S.replace(hour=22)
groups = (
    ZoneGroupSpec("living", "living", thermal_mass_kwh_per_k=3.0, adjacency=(("hall", 0.2), ("bed", 0.02))),
    ZoneGroupSpec("bed", "bed", thermal_mass_kwh_per_k=2.0, ua_share=0.7, emitter_share=0.7, comfort_day_c=18.0, comfort_night_c=17.0,
                  comfort_min_c=16.0, comfort_max_c=21.0, adjacency=(("living", 0.02), ("hall", 0.02))),
    ZoneGroupSpec("hall", "hall", thermal_mass_kwh_per_k=1.0, ua_share=0.15, emitter_share=0.0, comfort_day_c=19.0, comfort_night_c=18.0,
                  comfort_min_c=17.0, comfort_max_c=24.0, adjacency=(("living", 0.2), ("bed", 0.02))),
)
params = replace(ThermalParameters.from_config(house(two_zone=False, dhw=False)), zone_groups=groups)
base = O.OptimizationConfig(target_temp=21.0, min_temp=19.0, max_temp=24.0, comfort_temp_day=21.0, comfort_temp_night=19.5, zones=Z.zone_comforts(groups))
out, wind, rain, sun = weather("winter_cold", S.replace(hour=0))
price = np.asarray(prices("winter_typical", S.replace(hour=0)))
roll = lambda a: np.roll(np.asarray(a, float), -16 * (len(a) // 24 if len(a) % 24 == 0 and len(a) // 24 > 1 else 1))
REAL = Z.zone_configs


def solve(asked, ways=None):
    """The plan under ``asked``, ``ways`` rewriting whose wish each group reads."""
    def rewritten(config):
        return tuple(replace(own, asked_as=ways(zone, own)) for zone, own in zip(config.zones, REAL(config)))
    O.zone_configs = REAL if ways is None else rewritten
    opt = O.HeatPumpOptimizer(ThermalModel(params), replace(base, asked=asked))
    state = ThermalState(room_temperature=20.0, slab_temperature=21.0, outdoor_temperature=float(out[0]), upper_floor_temperature=20.0,
                         lower_floor_temperature=20.0, dhw_temperature=50.0, buffer_tank_temperature=40.0, zone_temperatures=(20.0, 18.0, 17.5))
    r = opt.optimize(inputs=solve_inputs(initial_state=state, prices=roll(price), outdoor_temps=roll(out), wind_speeds=roll(wind),
                                         precipitation=roll(rain), solar_radiation=roll(sun), start_time=S))
    dt = opt.config.dt_hours
    late = slice(int(3 / dt) + 1, int(6 / dt) + 1)
    air = {k: np.asarray(v, float)[late].mean() for k, v in r.zone_temps.items()}
    when = S.replace(hour=20)
    held = {z.group_id: own.get_temp_bounds(20.0, when)[0] for z, own in zip(base.zones, O.zone_configs(opt.config))}
    O.zone_configs = REAL
    return air, held, r.predicted_cost, float(np.sum(r.power_schedule) * dt)


first = None
for name, asked, ways in (
    ("no wish", {}, None),
    ("the house 22.5", {HOUSE: Asked(22.5, TEN)}, None),
    ("  ablation: the hall asked too", {HOUSE: Asked(22.5, TEN)},
     lambda z, own: own.asked_as or ((HOUSE, own.comfort_temp_day - base.comfort_temp_day),)),
    ("  ablation: every group the same figure", {HOUSE: Asked(22.5, TEN)}, lambda z, own: ((HOUSE, 0.0),) if z.heated else ()),
    ("the living room 22.5", {"zone_living": Asked(22.5, TEN)}, None),
    ("the bedroom 20", {"zone_bed": Asked(20.0, TEN)}, None),
    ("the house 19.5", {HOUSE: Asked(19.5, TEN, True)}, None),
    ("  ablation: every group the same figure", {HOUSE: Asked(19.5, TEN, True)}, lambda z, own: ((HOUSE, 0.0),) if z.heated else ()),
):
    air, held, cost, kwh = solve(asked, ways)
    first = first or (cost, kwh)
    print(f"{name:40s} " + "  ".join(f"{k} {air[k]:.2f} (floor {held[k]:.1f})" for k in air) + f"  cost {cost - first[0]:+.2f} ({first[0]:.1f})  kWh {kwh - first[1]:+.2f}", flush=True)
