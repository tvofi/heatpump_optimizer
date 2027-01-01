"""D8.M4 role plausibility: does each published reading come from the sensor assigned to its role?

metric: role_misrouted = (cycle, entity) pairs whose native_value is not its role's own sentinel; two cycles, all sentinels change.
run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3/m4_roles.py   (add --perturb: swaps two slots of
     coordinator.HeatPumpOptimizerCoordinator config in memory, tank<->room; role_misrouted must rise)
expected: 0 exact; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; linux x86_64, 4 cpu.
key: the delivered native_value (temperature entities), never the slot name.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import *  # noqa: F401,F403
ROLES = {  # role slot: (cycle 1, cycle 2, entity that republishes it)
    "indoor_temp_entity": (21.3, 20.7, "indoor_temperature_optimizer"),
    "outdoor_temp_entity": (-4.6, -7.9, "outdoor_temperature_optimizer"),
    "lower_floor_temp_entity": (22.4, 23.1, "lower_floor_temperature"),
    "floor_return_temp_entity": (27.6, 29.2, "floor_heating_return_temperature"),
    "dhw_temp_entity": (51.7, 48.3, "dhw_temperature"),
    "buffer_tank_temp_entity": (36.8, 39.4, "buffer_tank_temperature_model"),
}
ALIAS = {"upper_floor_temperature": "indoor_temp_entity"}  # stated two-zone convention, off by default


def measure(perturb):
    ids = {r: f"sensor.src_{r}" for r in ROLES}
    st = {ids[r]: FakeState(str(v[0]), attributes={"unit_of_measurement": "°C", "device_class": "temperature"}) for r, v in ROLES.items()}
    cfg = {**ids, const.CONF_DHW_TANK_VOLUME: 180.0, const.CONF_TWO_ZONE_MODE: "on"}
    if perturb:
        cfg["indoor_temp_entity"], cfg["dhw_temp_entity"] = cfg["dhw_temp_entity"], cfg["indoor_temp_entity"]
    hass, entry, coord = build(cfg, st)
    ents = {e._attr_translation_key: e for p, e in collect(coord, entry, hass) if p == "sensor"}
    want = {v[2]: r for r, v in ROLES.items()} | ALIAS
    bad = seen = off = 0
    for cyc in (0, 1):
        if cyc:
            for r, v in ROLES.items():
                hass.states.set(ids[r], FakeState(str(v[1]), attributes={"unit_of_measurement": "°C", "device_class": "temperature"}))
            asyncio.run(coord._update_current_state())
            coord.data = coord._build_data_dict()
        for key, r in want.items():
            e = ents[key]
            seen += 1
            ok = e.available and e.native_value == ROLES[r][cyc]
            bad += not ok
            on = enabled(e)
            off += key not in ALIAS and not on
            print(f"cycle{cyc + 1} {key:34s} role={r:26s} want={ROLES[r][cyc]} got={e.native_value} available={e.available} default_on={on}")
        cl = [e for p, e in collect(coord, entry, hass) if p == "climate"][0]
        ok = cl.current_temperature == ROLES["indoor_temp_entity"][cyc]
        seen += 1; bad += not ok
        print(f"cycle{cyc + 1} climate.current_temperature got={cl.current_temperature}")
    return bad, seen, off


b, n, off = measure("--perturb" in sys.argv)
# each role left empty in turn: its entity must go unavailable, or say in `source` what it reads instead
unsaid = 0
for r, v in ROLES.items():
    cfg = {x: f"sensor.src_{x}" for x in ROLES if x != r} | {const.CONF_DHW_TANK_VOLUME: 180.0, const.CONF_TWO_ZONE_MODE: "on"}
    st = {f"sensor.src_{x}": FakeState(str(w[0]), attributes={"unit_of_measurement": "°C", "device_class": "temperature"}) for x, w in ROLES.items() if x != r}
    hass, entry, coord = build(cfg, st)
    e = next(e for p, e in collect(coord, entry, hass) if p == "sensor" and e._attr_translation_key == v[2])
    src = (getattr(e, "extra_state_attributes", None) or {}).get("source")
    foreign = e.available and e.native_value in [w[0] for x, w in ROLES.items() if x != r] and not src
    unsaid += foreign or (e.available and e.native_value is not None and not src)
    print(f"empty {r:26s} {v[2]:34s} available={e.available} value={e.native_value} source={src} default_on={enabled(e)}")
print(f"RESULT empty_role_unsaid={unsaid} count of {len(ROLES)}")
print(f"RESULT role_pairs={n} count")
print(f"RESULT role_misrouted={b} count")
print(f"RESULT role_configured_but_default_off={off} count")
footer()
