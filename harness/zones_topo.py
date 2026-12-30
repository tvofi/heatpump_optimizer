"""zones_topo.py <tree> <out.json>: save zone groups through the real options-flow editor and dump describe_setup per case."""
import asyncio, json, logging, os, sys, types

sys.dont_write_bytecode = True
tree, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
sys.path[:0] = [tree + "/tests", tree + "/tests/hastub", tree + "/custom_components"]
os.chdir(tree)
logging.disable(logging.CRITICAL)
sys.argv = ["x"]
_p = tree + "/tests/config_flow_steps.py"
_s = open(_p, encoding="utf-8").read()
T = types.ModuleType("steps"); T.__file__ = _p; sys.modules["steps"] = T
exec(compile(_s[:_s.rindex("sys.exit(asyncio.run(main()))")], _p, "exec"), T.__dict__)
from heatpump_optimizer import const as c
from heatpump_optimizer.topology import describe_setup
import zone_rows

# (label, room sensor, emitter, area)
ZONES = [("Kitchen", "sensor.kitchen_temp", "slab", 25.0), ("Bedrooms", "sensor.bedrooms_temp", "direct", 40.0),
         ("Garage", "sensor.garage_temp", "direct", 30.0), ("Office", "sensor.office_temp", "slab", 12.0),
         ("Hall", "sensor.hall_temp", "direct", 10.0), ("Attic", "sensor.attic_temp", "direct", 18.0),
         ("Cellar", "sensor.cellar_temp", "slab", 22.0), ("Bathroom", "sensor.bathroom_temp", "slab", 8.0)]
BASE = {"indoor_temp_entity": "sensor.indoor", "dhw_temp_entity": "sensor.tank"}


async def save(n):
    """n groups through async_step_zone_groups / zone_group; returns (entry, log)."""
    pre = {**BASE, c.CONF_ROOM_TEMPERATURE_ENTITIES: [z[1] for z in ZONES[:n]]}
    flow, entry, _ = T.fresh_options(pre_options=pre)
    log = []
    res = await flow.async_step_zone_groups(None)
    for label, room, emitter, area in ZONES[:n]:
        res = await flow.async_step_zone_groups(dict(res["data_schema"]({"zone_pick": "add"})))
        assert res.get("step_id") == "zone_group", res
        answers = res["data_schema"]({"zone_label": label, "zone_rooms": [room], "zone_emitter": emitter,
                                      "zone_area_m2": area, "zone_loss_factor": 1.0})
        res = await flow.async_step_zone_group(dict(answers))
        log.append((label, res.get("step_id"), res.get("errors") or None))
        assert res.get("step_id") == "zone_groups" and not res.get("errors"), res
    res = await flow.async_step_zone_groups({"zone_pick": "done", **T.SAVE_CLOSE})
    log.append(("done", res.get("type"), res.get("errors") or None))
    # An options flow's create_entry data is what Home Assistant stores as the options.
    if res.get("type") == "create_entry" and c.CONF_ZONE_GROUPS in (res.get("data") or {}):
        entry.options = dict(res["data"])
        log.append(("options taken from", "create_entry data"))
    return entry, log


def case(cfg, stored):
    return {"setup_topology": describe_setup(cfg, "en"), "zone_groups": stored,
            "learner_progress": json.loads(json.dumps(zone_rows.progress(stored)).replace(":g0", ":" + (stored[0]["group_id"] if stored else "g0"))), "rows": zone_rows.attributes(stored, 0)}


async def main():
    await T.seed_base_entry()
    result, merged3 = {}, None
    for n in (3, 5, 8):
        entry, log = await save(n)
        merged = {**entry.data, **entry.options}
        stored = merged.get(c.CONF_ZONE_GROUPS)
        print(f"editor n={n}: {log}")
        print(f"editor n={n} stored ids: {[g['group_id'] for g in stored or []]}")
        if stored is None:
            raise SystemExit("editor stored nothing")
        result[f"groups{n}"] = case(merged, stored)
        if n == 3:
            merged3 = merged
            dumped = json.dumps({c.CONF_ZONE_GROUPS: stored, c.CONF_ROOM_TEMPERATURE_ENTITIES: merged[c.CONF_ROOM_TEMPERATURE_ENTITIES]}, indent=1)
            print("--- stored (first 60 lines of", len(dumped.splitlines()), ")")
            print("\n".join(dumped.splitlines()[:60]))
            print("--- entry.options keys:", sorted(entry.options), "two_zone_mode:", merged.get("two_zone_mode"))
    plain = {k: v for k, v in merged3.items() if k != c.CONF_ZONE_GROUPS}
    result["nogroups_off"] = case({**plain, "two_zone_mode": "off"}, [])
    result["nogroups_on"] = case({**plain, "two_zone_mode": "on", "lower_floor_temp_entity": "sensor.lower"}, [])
    for name in ("groups3", "nogroups_off", "nogroups_on"):
        s = result[name]["setup_topology"]
        short = {k: s.get(k) for k in ("two_zone", "layout", "zone_emitters", "edges")}
        short["slots"] = [(x["key"], x["place"], x["entity"], x["label"]) for x in s["slots"]]
        short["plant_zone_parts"] = [p for p in s["plant"]["parts"] if p["kind"] == "zone"]
        short["top_keys"] = sorted(s)
        short["labels_anywhere"] = [z[0] for z in ZONES if z[0] in json.dumps(s)]
        print(f"--- describe_setup {name}:", json.dumps(short))
    json.dump(result, open(out, "w"), indent=1)


asyncio.run(main())
