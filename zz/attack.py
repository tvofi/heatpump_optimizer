"""attack.py: hostile states and setups against the head's option pages (reviewer's own probes)."""
import asyncio, math, sys
import cfs_lib as S
from cfs_lib import *  # noqa
const=S.const; N={"unit_of_measurement":"SEK/kWh"}
async def go(page, ans, opts=None, state=None, ent="sensor.chosen"):
    flow, entry, hass = S.fresh_options(pre_options=dict(opts or {}))
    if state is not None: hass.states.set(ent, state)
    r = await S.submit(flow, page, {**ans, **S.SAVE_CLOSE})
    return r.get("type"), r.get("errors"), (r.get("data") or {})
async def main():
    pv={const.CONF_PV_ENABLED:True, const.CONF_PV_EXPORT_PRICE_ENTITY:"sensor.chosen"}
    fee={const.CONF_GRID_FEE_MODE:"entity", const.CONF_GRID_FEE_ENTITY:"sensor.chosen"}
    for name,page,a in (("pv","solar_pv",pv),("fee","grid_fees",fee)):
        for lab,st in (("missing",None),("unavail",S.FakeState("unavailable")),("unknown",S.FakeState("unknown")),("nan",S.FakeState("nan",attributes=N)),("inf",S.FakeState("inf",attributes=N)),
                       ("nounit",S.FakeState("0.4")),("ore",S.FakeState("40",attributes={"unit_of_measurement":"öre/kWh"})),("neg",S.FakeState("-0.1",attributes=N)),("zero",S.FakeState("0",attributes=N)),("eurmwh",S.FakeState("40",attributes={"unit_of_measurement":"EUR/MWh"}))):
            t,e,d=await go(page,a,None,st); print(name,lab,t,e)
        off=dict(a); off[const.CONF_PV_ENABLED if name=="pv" else const.CONF_GRID_FEE_MODE]=False if name=="pv" else "none"
        print(name,"chosen while off, missing",(await go(page,off))[:2])
        print(name,"cleared from in-force",(await go(page,{k:v for k,v in a.items() if v!="sensor.chosen"},a))[:2])
        print(name,"swap to missing",(await go(page,a,{**a,**{k:"sensor.old" for k,v in a.items() if v=="sensor.chosen"}}))[:2])
    P={const.CONF_PRICE_SOURCE:"entity",const.CONF_PRICE_ENTITY:"sensor.chosen"}
    print("price dormant->used", (await go("entities",P,{const.CONF_PRICE_SOURCE:"tibber",const.CONF_PRICE_ENTITY:"sensor.chosen"}))[:2])
    # cleared tank answers reach every consumer as the defaults
    from heatpump_optimizer import entry_config, thermal_model, topology, external_heat, quick_setup as q
    n={const.CONF_WOOD_TANK_VOLUME:None,const.CONF_WOOD_TANK_TOP_ENTITY:None,const.CONF_WOOD_TANK_BOTTOM_ENTITY:None}
    a=entry_config.EntryConfig.from_mapping(n); b=entry_config.EntryConfig.from_mapping({})
    print("None==absent", a.wood_tank_volume==b.wood_tank_volume, a==b)
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
    base={"tibber_token":"x","weather_entity":"weather.home","wood_furnace_enabled":True}
    p=[C(S.FakeHass(),S.FakeEntry(data=base,options=o))._thermal_params for o in ({},n)]
    print("params equal", p[0]==p[1])
    # building page renders and saves over stored None
    flow,_e,_h=S.fresh_options(pre_options={**n,"wood_furnace_enabled":True})
    f=await flow.async_step_building(None); print("building over None", f.get("type"), f.get("errors"))
    # probe picked together with a "no"
    print("no + new probe", {k:v for k,v in q.derive({"wood_buffer_tank":False,const.CONF_WOOD_TANK_TOP_ENTITY:"sensor.t"},{const.CONF_WOOD_TANK_VOLUME:500}).items() if "wood_tank" in k})
asyncio.run(main())
