"""A zone nobody measures, after a restart: the plan starts it at the living room's temperature. Run in a tree: python zone_start.py

Two heated zones (tests/zone_rows.py). The true second zone is at TRUE; the plan is solved from the living room's 21.2 C in both
zones, or (control) from the truth, and either plan is walked from the truth on the tree's own model, 24 h with no correction.
"""
from datetime import datetime

import numpy as np
import zone_rows
from profiles import solve_inputs
from heatpump_optimizer import optimizer as O, thermal_model as TM
from heatpump_optimizer.zone_groups import zone_temperatures


def go(slab, true_c, out, n=96):
    groups = zone_rows.groups(2)
    for g in groups:
        g.update(emitter_share=1.0, emitter_kind="slab" if slab else "direct", slab_mass_kwh_per_k=4.0 if slab else 0.0,
                 slab_transfer_kw_per_k=0.5 if slab else 0.0)
    cfg = {"zone_groups": groups, "buffer_tank_volume": 0, "dhw_enabled": False, "target_temperature": 21.0, "min_temperature": 19.0,
           "max_temperature": 23.5, "comfort_temp_day": 21.0, "comfort_temp_night": 20.0, "mixing_valve_mode": "none"}
    steps = np.arange(n)

    def start(c):
        return TM.ThermalState(room_temperature=21.2, upper_floor_temperature=21.2, lower_floor_temperature=21.2, slab_temperature=23.0,
                               buffer_tank_temperature=35.0, outdoor_temperature=out, zone_temperatures=(21.2, c), zone_slab_temperatures=(23.0, c + 1.8))
    for name, second in (("living room's", 21.2), ("its own (control)", true_c)):
        p = TM.ThermalParameters.from_config(cfg)
        p.dhw_enabled = False
        opt = O.HeatPumpOptimizer(TM.ThermalModel(p), O.OptimizationConfig.from_mapping(cfg))
        r = opt.optimize(inputs=solve_inputs(
            initial_state=start(second), prices=1.0 + 0.5 * np.sin(steps / 96 * 4 * np.pi), outdoor_temps=np.full(n, out), wind_speeds=np.full(n, 2.0),
            precipitation=np.zeros(n), solar_radiation=np.zeros(n), start_time=datetime(2026, 1, 15)))
        s, track = start(true_c), []
        for kw in r.power_schedule:
            s = opt.model.simulate_step(s, electrical_power=float(kw), outdoor_temp=out, wind_speed=2.0, precipitation=0.0, solar_radiation=0.0, dt_hours=0.25)
            track.append(float(zone_temperatures(p, s)[0][1]))
        print(f"{'slab' if slab else 'direct':6s} out {out:5.1f} true {true_c}: start from {name:18s} {sum(r.power_schedule) / 4:5.1f} kWh, "
              f"second zone at 3, 6, 12, 24 h {[round(track[k], 2) for k in (11, 23, 47, 95)]}", flush=True)


for slab in (False, True):
    for out in (-5.0, 5.0):
        for c in (17.5, 21.2):
            go(slab, c, out)
