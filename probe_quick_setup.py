"""Run from the root of a tree at d46b45d398, with and without SPIKE.patch, beside
dev/audit/rounds/r12pre/D17-k1/E/common.py from r12pre/find/D17-k1:
PYTHONPATH=tests/hastub:tests python3 probe_quick_setup.py"""
import sys, asyncio
sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/E")
from common import *  # noqa
import common
from common import untouched_post, options_flow, hass_with_states, BASE
from heatpump_optimizer.thermal_model import dhw_enabled_from_config as dhw
E_=const.CONF_DHW_ENABLED; bare={k:v for k,v in BASE.items() if k not in ("dhw_tank_volume",E_)}
async def go(name, change, data, after="menu", bare_post=False):
    flow, entry, hass = options_flow(data=data, options={}, hass=hass_with_states({}))
    before={**entry.data,**entry.options}
    post = untouched_post((await flow.async_step_quick_setup(None))["data_schema"]); sug=post.get("dhw_tank")
    if bare_post: post={}
    post.update(change); post["after_save"]=after
    res = await flow.async_step_quick_setup(post)
    eff={**entry.data,**entry.options,**(res.get("data") or {})}
    later={**eff,const.CONF_DHW_TEMP_ENTITY:"sensor.tank"}
    print(f"{name:52s} suggested={sug} hot water {dhw(before)}->{dhw(eff)} stored {before.get(E_,'-')}->{eff.get(E_,'-')} | tank sensor added later -> {dhw(later)}")
async def main():
    A={const.CONF_HEATED_AREA:200.0}
    for aft in ("menu","close"):
        await go(f"none, never answered; area ({aft})",A,bare,aft)
        await go(f"none, never answered; wood furnace ({aft})",{"wood_furnace":True},bare,aft)
        await go(f"none, never answered; hot water yes ({aft})",{"dhw_tank":True},bare,aft)
    await go("none, never answered; bare post",{},bare,"menu",True)
    await go("NULL tank by volume, never answered; area",A,{**bare,const.CONF_DHW_TANK_VOLUME:200})
    await go("tank by volume, never answered; hot water no",{"dhw_tank":False},{**bare,const.CONF_DHW_TANK_VOLUME:200})
    await go("NULL stored off; area",A,{**bare,E_:False})
    await go("NULL stored on; area",A,{**bare,E_:True})
asyncio.run(main())
