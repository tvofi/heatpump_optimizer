"""The slot table against many houses: wherever a row says nothing stands on a slot, does another value, or a dead sensor, move the plan or what is shown?

Args: the tree, the seed, how many houses. Each house draws its settings at random from HOUSE; the same seed gives the same houses. No solve:
two cycles of ``_update_current_state`` and the plan's own inputs (p_off2.house). One line per slot and kind of change, with the first house it was seen in.
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p_off2 as p  # noqa: E402
from heatpump_optimizer import slot_use  # noqa: E402

o, c, t = p.o, p.c, p.t
HOUSE = {
    "zones": ({c.CONF_TWO_ZONE_MODE: "off"}, {c.CONF_TWO_ZONE_MODE: "on"}, {c.CONF_TWO_ZONE_MODE: "off", c.CONF_ZONE_GROUPS: o.ZONES}, {c.CONF_TWO_ZONE_MODE: "auto"},
              {c.CONF_TWO_ZONE_MODE: "on", c.CONF_ZONE_GROUPS: o.ZONES[:1]}),
    "mould guard": ({"mold_guard_enabled": True}, {"mold_guard_enabled": False}),
    "valve": tuple({c.CONF_MIXING_VALVE_MODE: m} for m in ("none", "manual", "smart_read", "smart_write")),
    "hot water": ({"dhw_enabled": True}, {"dhw_enabled": False}),
    "furnace": tuple({"wood_furnace_enabled": a, "external_heat_detection_enabled": b} for a in (True, False) for b in (True, False)),
    "panels": ({"pv_enabled": True}, {"pv_enabled": False}),
    "second source": ({c.CONF_HYBRID_SOURCE_ENABLED: True}, {c.CONF_HYBRID_SOURCE_ENABLED: False}),
    "fee": ({c.CONF_GRID_FEE_MODE: "entity"}, {c.CONF_GRID_FEE_MODE: "none"}),
    "store": ({}, {}, {c.CONF_COMBI_STORE: "tank_in_tank"}, {c.CONF_COMBI_STORE: c.COMBI_STORE_VALUES[0] if isinstance(c.COMBI_STORE_VALUES, (list, tuple)) else sorted(c.COMBI_STORE_VALUES)[0]}),
    "tank": ({c.CONF_BUFFER_TANK_VOLUME: 300.0}, {c.CONF_BUFFER_TANK_VOLUME: 35.0}),
    "compressor": tuple({c.CONF_COMPRESSOR_MODULATION: m} for m in ("auto", "on_off", "modulating")),
}
OUT = {"no buffer probe": (c.CONF_BUFFER_TANK_TEMP_ENTITY,), "no wood probes": (c.CONF_WOOD_TANK_TOP_ENTITY, c.CONF_WOOD_TANK_BOTTOM_ENTITY),
       "no hot water probe": (c.CONF_DHW_TEMP_ENTITY,), "no speed sensor": (c.CONF_COMPRESSOR_FREQ_SENSOR,), "no speed number": (c.CONF_COMPRESSOR_FREQ_ENTITY,)}
OTHER = {**o.OTHER, c.CONF_PRICE_ENTITY: "3.5", c.CONF_INDOOR_HUMIDITY_ENTITY: "88"}


def main():
    rng, seen, looked, raised = random.Random(int(sys.argv[2])), {}, {}, {}
    for _ in range(int(sys.argv[3])):
        pick = {k: rng.randrange(len(v)) for k, v in HOUSE.items()}
        settings = {}
        for k, i in pick.items():
            settings.update(HOUSE[k][i])
        gone = [name for name in OUT if rng.random() < 0.25]
        without = tuple(key for name in gone for key in OUT[name])
        config = {**t.FEATURES, **{k: row[0] for k, row in t.K.items() if k not in without}, **settings}
        house = ", ".join(f"{k}={'/'.join(str(x)[:14] for x in HOUSE[k][i].values())}" for k, i in pick.items()) + "; " + ", ".join(gone)
        off = [k for k in slot_use.SLOT_IN_USE if k in t.K and k not in without and not slot_use.slot_in_use(config, k)]
        try:
            live = p.house(settings, without, {})
        except Exception as err:  # noqa: BLE001
            raised.setdefault(f"{type(err).__name__}: {str(err)[:160]}", house)
            continue
        for key in off:
            looked[key] = looked.get(key, 0) + 1
            for how, value in (("another value", OTHER[key]), ("dead", None)):
                try:
                    got = p.house(settings, without, {key: value})
                except Exception as err:  # noqa: BLE001
                    raised.setdefault(f"{key} {how}: {type(err).__name__}: {str(err)[:160]}", house)
                    continue
                for where, a, b in (("PLAN", live[0], got[0]), ("shown", live[1], got[1])):
                    for field, (x, y) in p.moved(a, b).items():
                        row = seen.setdefault((key, where, how, field), [0, house, x, y])
                        row[0] += 1
    print("houses in which each row said 'not in use':", looked, flush=True)
    for (key, where, how, field), (n, house, x, y) in sorted(seen.items()):
        print(f"{key} | {how} | {where} {field}: {str(x)[:30]} -> {str(y)[:30]} in {n} houses, first: {house}", flush=True)
    print("raised:", raised, flush=True)


if __name__ == "__main__":
    main()
