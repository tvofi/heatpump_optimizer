"""D14-s3-93: one cycle with a reading missing, on a joined two-tank plant and on separate tanks.

Run from the tree under test: PYTHONPATH=tests/hastub:tests:custom_components python3 <path>/provenance_gap.py
The plant is the judge's (`harness/judge_unregistered.py`, arm s3_03, at da482b32d7).
"""
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import external_heat as eh
from heatpump_optimizer.thermal_model import ThermalParameters

T0 = datetime(2026, 1, 15, 10, tzinfo=timezone.utc)
OPT = {"topology_layout": "two_tank_4way", "two_zone_mode": "on", "mixing_valve_mode": "smart_write",
       "wood_furnace_enabled": True, "external_heat_enabled": True, "tank_coupling": "joined",
       "pump_inlet": "joining_pipe", "wood_tank_volume": 500, "buffer_tank_volume": 200,
       "buffer_tank_temp_entity": "sensor.buf", "wood_tank_top_entity": "sensor.wt",
       "wood_tank_bottom_entity": "sensor.wb", "heat_pump_supply_temp_entity": "sensor.sup",
       "heat_pump_power_entity": "sensor.pwr", "optimization_interval": 15}


def run(missing, plant, gap_cycles=1):
    p = ThermalParameters.from_config({**OPT, **plant})
    p.charge_offset_space_k = 5.0
    d = eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True, wood_tank_volume_l=500.0))
    out = []
    for k in range(10 + gap_cycles):
        d.state.active = True
        obs = dict(now=T0 + timedelta(minutes=15 * k), wood_top=60.0, wood_bottom=45.0, buffer_temp=58.0, hp_tank_temp=35.0,
                   outlet_temp=50.0, space_demand_kw=4.0, plant=p, pump_heat_kw=8.0 if k < 8 else 1.5)
        if missing and 8 <= k < 8 + gap_cycles:
            obs[missing] = None
        d.update(eh.ExternalHeatObservation(**obs))
        out.append((round(d.state.pump_origin_kwh, 2), round(d.state.fire_share, 2)))
    return f"before {out[7]}, at the gap {out[8]}, after it {out[8 + gap_cycles]}"


SEPARATE = {"tank_coupling": "separate", "pump_inlet": "buffer_bottom"}
for name in (None, "pump_heat_kw", "buffer_temp", "hp_tank_temp", "wood_top"):
    print(f"joined, {name or 'no gap'}: (pump-origin kWh, fire share) {run(name, {})}")
print("joined, wood_top missing for 2 h:", run("wood_top", {}, 8))
print("null control, separate tanks, pump_heat_kw:", run("pump_heat_kw", SEPARATE))
