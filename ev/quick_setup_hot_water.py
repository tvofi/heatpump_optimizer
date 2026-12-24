"""Run from the root of a tree at d46b45d398, with and without SPIKE.patch, beside
dev/audit/rounds/r12pre/D17-k1/E/common.py from r12pre/find/D17-k1:
PYTHONPATH=tests/hastub python3 quick_setup_hot_water.py"""
import sys, asyncio
sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/E")
from common import *  # noqa
from common import untouched_post, options_flow, hass_with_states, BASE
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.thermal_model import dhw_enabled_from_config, two_zone_from_config
ST = {"sensor.wtop": FakeState("70"), "sensor.wbot": FakeState("40")}
A = const.CONF_HEATED_AREA; W = const.CONF_WOOD_TANK_VOLUME; T=const.CONF_WOOD_TANK_TOP_ENTITY; B=const.CONF_WOOD_TANK_BOTTOM_ENTITY
async def go(name, change, options=None, data=None, drop=()):
    kw = {"data": {**BASE, **data}} if data else {}
    flow, entry, hass = options_flow(options=dict(options or {}), hass=hass_with_states(ST), **kw)
    before = {**entry.data, **entry.options}
    post = untouched_post((await flow.async_step_quick_setup(None))["data_schema"])
    q = {k: post.get(k) for k in ("two_zone","buffer_tank","dhw_tank","wood_furnace","wood_buffer_tank")}
    for k in drop: post.pop(k, None)
    post.update(change); post["after_save"] = "menu"
    await flow.async_step_quick_setup(post)
    after = {**entry.data, **entry.options}
    f2, _, _ = options_flow(data=entry.data, options=entry.options, hass=hass_with_states(ST))
    nxt = untouched_post((await f2.async_step_quick_setup(None))["data_schema"])
    keys = (const.CONF_DHW_ENABLED, const.CONF_TWO_ZONE_MODE, const.CONF_BUFFER_TANK_VOLUME, W, T, B, const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT)
    print(f"## {name}\n   suggested {q}\n   hot water {dhw_enabled_from_config(before)} -> {dhw_enabled_from_config(after)}; two-zone {two_zone_from_config(before)} -> {two_zone_from_config(after)}")
    print("   " + "; ".join(f"{k}: {before.get(k,'-')} -> {after.get(k,'-')}" for k in keys if before.get(k,'-') != after.get(k,'-')))
    print("   next page:", {k: nxt.get(k) for k in q})
async def main():
    nd={k:v for k,v in BASE.items() if k!="dhw_tank_volume"}
    global BASE_; import builtins
    for nm,opt in (("no hot water at all, nothing stored; only the area changes",{}),("same, only wood furnace changes",{}),("CONTROL no hot water, stored off; area changes",{const.CONF_DHW_ENABLED:False})):
        g=globals(); g["BASE"]=nd; await go(nm, {"wood_furnace":True} if "wood" in nm else {A:200.0}, opt, {"x_probe":1})
    await go("typed heat loss 0.31, hot water stored off; only wood furnace changes", {"wood_furnace": True}, {const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.31, const.CONF_DHW_ENABLED: False}, {"x_probe": 1})
asyncio.run(main())
