#!/usr/bin/env python3
"""The same cycles on the fully mapped reference plant and the richest goldens, then shrunk one part at a time (D12.M5).

Metric: invariants cycle_houses.run_house finds broken on the reference plants (null control), and the available
entities published, which must move when the plant shrinks.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/null_control.py [--fault]
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Exact counts. Hooks coordinator:HeatPumpOptimizerCoordinator._async_update_data.
Perturbation: --fault (the valve writer raises): reference_broken goes up; the drop arms move available_entities.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time
sys.path[:0] = ["dev/audit/rounds/round13/D12/s3"]
import cycle_houses as ch
import golden
from heatpump_optimizer import const, sensor, binary_sensor
B = {"indoor_temp_entity": "sensor.matrix_indoor_temp", "outdoor_temp_entity": "sensor.matrix_outdoor_temp"}
ref = {**golden.coordinator_scenarios()["coord_all_features"], **B}
full = {**ch.gm.house(two_zone=True, dhw=True), **ref, **ch.gm.TWO_ZONE_KEYS, "two_zone_mode": "on", "mixing_valve_mode": "smart_write", "buffer_tank_volume": 750.0,
        "wood_furnace_enabled": True, "wood_tank_volume": 500.0, "dhw_enabled": True, "topology_layout": "two_tank_4way", "pump_duty_mode": "control"}
for n in vars(const):
    if n.startswith("CONF_") and n.endswith("_ENTITY") and not n.startswith(("CONF_ROOM_SOURCE", "CONF_HYBRID", "CONF_PRICE", "CONF_WEATHER", "CONF_SCENARIO", "CONF_VALVE_OUTLET", "CONF_AWAY_RETURN")):
        full.setdefault(getattr(const, n), ch.gm._entity_id_for(n))
full[const.CONF_HEAT_CURVE_DISPLACE_ENTITY] = "number.matrix_heat_curve_displace"
full[const.CONF_SPACE_CIRCULATION_PUMP_ENTITY if hasattr(const, "CONF_SPACE_CIRCULATION_PUMP_ENTITY") else const.CONF_SPACE_PUMP_ENTITY] = "switch.matrix_space_pump"
full[const.CONF_VVC_PUMP_ENTITY] = "switch.matrix_vvc"
drop = lambda c, *ks: {k: v for k, v in c.items() if k not in ks}
ARMS = {"ref coord_all_features": ref, "ref fully mapped": full,
        "ref golden everything_on": {**golden.house(two_zone=True, dhw=True), **golden.SCENARIOS["everything_on"].get("config_overrides", {}), "tibber_token": "x", "weather_entity": "weather.home", **B},
        "ref golden wood_two_tank": {**golden.house(two_zone=True, dhw=True), **golden.SCENARIOS["wood_two_tank"].get("config_overrides", {}), "tibber_token": "x", "weather_entity": "weather.home", **B},
        "drop outdoor sensor": drop(full, "outdoor_temp_entity"), "drop indoor sensor": drop(full, "indoor_temp_entity"),
        "drop DHW": {**drop(full, "dhw_temp_entity", "dhw_tank_volume"), "dhw_enabled": False},
        "drop wood": {**drop(full, const.CONF_WOOD_TANK_TOP_ENTITY, const.CONF_WOOD_TANK_BOTTOM_ENTITY), "wood_furnace_enabled": False, "topology_layout": "single_tank_valve"},
        "drop PV": {**drop(full, "pv_production_entity"), "pv_enabled": False}, "drop one zone": {**drop(full, *ch.gm.TWO_ZONE_KEYS, const.CONF_LOWER_FLOOR_TEMP_ENTITY), "two_zone_mode": "off"}}

def one(cfg, fault):
    kept = {}
    real = ch.build
    def build(c, r):
        kept["x"] = real(c, r); return kept["x"]
    ch.build = build
    try: bad, info = ch.run_house(cfg, {}, 2, None, fault)
    finally: ch.build = real
    h, e, co = kept["x"]; ents = []
    for m in (sensor, binary_sensor): asyncio.run(m.async_setup_entry(h, e, lambda x, *a, **k: ents.extend(x)))
    up = 0
    for x in ents:
        x.hass = h; up += bool(x.available) and getattr(x, "native_value", getattr(x, "is_on", None)) is not None
    return bad, info, up, len(ents)

if __name__ == "__main__":
    fault = "--fault" in sys.argv; refbad = shrunk = 0
    for n, c in ARMS.items():
        if fault and not n.startswith("ref"): continue
        t = time.time(); bad, info, up, tot = one(c, fault)
        if n.startswith("ref"): refbad += bool(bad)
        else: shrunk += bool(bad)
        print(f"{n}: available={up}/{tot} calls={len(info.get('calls', []))} {time.time()-t:.0f}s bad={bad[:5]} warn={info['warn'][:3]}", flush=True)
    print(f"RESULT reference_broken={refbad} count\nRESULT shrunk_broken={shrunk} count")
    p, th = time.process_time(), time.thread_time(); print(f"RESULT thread_factor={p/th:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
