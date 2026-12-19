"""V2 independent check for D12-k1-1.

Metric (own): dead_advice = advisor rows R such that, after the user follows
  the advice (config + {R.key: "sensor.x"}), the plant feature the row is about
  is still not modelled with that sensor's learner live:
    lower_floor_temp_entity -> ThermalParameters.from_config(cfg+).two_zone_enabled False
                               (coordinator._async_learn_lower_floor_loss returns at
                               `if not params.two_zone_enabled`)
    dhw_temp_entity         -> the ORIGINAL cfg had no hot water (dhw_enabled_from_config
                               False), i.e. the row asks for a sensor on a tank the
                               plant does not have.
  Summed over my own grid. Also reports spread_c of the lower-floor row.
Perturbation (--fix): rank_sensor_advisor re-compiled in memory with its
  `candidates = [...]` line gated by the two feature answers (source text patch).
Null: cells where both features are configured (auto two-zone via a
  TWO_ZONE_FIELDS key; explicit two_zone_mode on; DHW via tank) -> expected 0.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/v_k1_1_advice_dead.py [--fix]
"""
import os, sys, inspect, textwrap
sys.path.insert(0, "tests")
import harness  # noqa: F401
from heatpump_optimizer import topology, const
from heatpump_optimizer.thermal_model import ThermalParameters, dhw_enabled_from_config, two_zone_from_config

if "--fix" in sys.argv:
    src = textwrap.dedent(inspect.getsource(topology.rank_sensor_advisor))
    old = "candidates = [key for key in _ADVISOR_CANDIDATES if not config.get(key)]"
    assert old in src
    new = ("candidates = [key for key in _ADVISOR_CANDIDATES if not config.get(key) and not "
           "(key == 'lower_floor_temp_entity' and not __tz(config)) and not "
           "(key == 'dhw_temp_entity' and not __dhw(config))]")
    g = topology.__dict__
    g["__tz"], g["__dhw"] = two_zone_from_config, dhw_enabled_from_config
    exec(compile(src.replace(old, new), topology.__file__, "exec"), g)

I, O = const.CONF_INDOOR_TEMP_ENTITY, const.CONF_OUTDOOR_TEMP_ENTITY
base = {I: "sensor.i", O: "sensor.o"}
grid = {
    # phenomenon expected
    "one_zone_no_dhw": {},
    "one_zone_mode_off_with_tank_explicit_off": {const.CONF_TWO_ZONE_MODE: "off", const.CONF_DHW_TANK_VOLUME: 180.0, const.CONF_DHW_ENABLED: False},
    "one_zone_floor_return_buffer": {const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.fr", const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.b"},
    "no_indoor_one_zone": {I: None},
    # null controls
    "NULL_auto_two_zone_fields_dhw_tank": {const.CONF_UPPER_FLOOR_THERMAL_MASS: 8.0, const.CONF_DHW_TANK_VOLUME: 250.0},
    "NULL_mode_on_dhw_switch": {const.CONF_TWO_ZONE_MODE: "on", const.CONF_DHW_ENABLED: True},
}
total = null_total = 0
for name, extra in grid.items():
    cfg = {**base, **extra}
    adv = topology.rank_sensor_advisor(cfg) or {}
    dead = []
    for row in adv.get("candidates", []):
        k = row["key"]
        if k == const.CONF_LOWER_FLOOR_TEMP_ENTITY:
            after = {**cfg, k: "sensor.x"}
            if not ThermalParameters.from_config(after).two_zone_enabled:
                dead.append((k, row.get("spread_c")))
        elif k == const.CONF_DHW_TEMP_ENTITY and not dhw_enabled_from_config(cfg):
            dead.append((k, row.get("priced")))
    print(f"CELL {name}\tkeys={[r['key'] for r in adv.get('candidates', [])]}\tdead={dead}")
    if name.startswith("NULL"):
        null_total += len(dead)
    else:
        total += len(dead)
print(f"RESULT dead_advice={total} count")
print(f"RESULT null_dead_advice={null_total} count")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
