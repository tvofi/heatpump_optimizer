"""zones_rename.py <tree> <out.json>: rename a stored zone group in the real editor; what id and label are stored, and which of them describe_setup publishes."""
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
    entry, _ = await save(3)
    flow = T.config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry); flow.hass = T.FakeHass()
    flow.hass.config_entries.entries.append(entry)
    res = await flow.async_step_zone_groups(None)
    widget = next(v for k, v in res["data_schema"].schema.items() if str(k) == "zone_pick")
    options = [o["value"] if isinstance(o, dict) else o for o in widget.config["options"]]
    print("the list offers:", widget.config["options"]); pick = next(o for o in options if o not in ("add", "done", "clear"))
    res = await flow.async_step_zone_groups(dict(res["data_schema"]({"zone_pick": pick})))
    assert res.get("step_id") == "zone_group", res
    res = await flow.async_step_zone_group(dict(res["data_schema"]({"zone_label": "Guest wing", "zone_rooms": ["sensor.kitchen_temp"], "zone_emitter": "slab", "zone_area_m2": 25.0, "zone_loss_factor": 1.0})))
    print("rename errors:", res.get("errors"))
    res = await flow.async_step_zone_groups({"zone_pick": "done", **T.SAVE_CLOSE})
    data = {**entry.data, **res["data"]}; stored = data[c.CONF_ZONE_GROUPS]; topo = describe_setup(data, "en")
    print("stored (id, label):", [(g["group_id"], g["label"]) for g in stored])
    print("published zone_emitters:", topo["zone_emitters"], "| 'Guest wing' published:", "Guest wing" in json.dumps(topo))
    json.dump({"groups3": case(data, stored)}, open(out, "w"))


asyncio.run(main())
