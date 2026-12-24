"""Run from the root of a tree at d46b45d398, with and without SPIKE.patch, beside
dev/audit/rounds/r12pre/D17-k1/E/common.py from r12pre/find/D17-k1:
PYTHONPATH=tests/hastub:tests python3 probe_reconfigure.py"""
import sys, asyncio
sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/E")
from common import *  # noqa
from common import untouched_post
from harness import FakeHass, FakeEntry
from heatpump_optimizer import config_flow as cf
async def ok(h,t): return "ok" if t!="bad" else "invalid_auth"
cf.validate_tibber_token=ok
T,P,S=const.CONF_TIBBER_TOKEN,const.CONF_PRICE_ENTITY,const.CONF_PRICE_SOURCE
W={"name":"H",const.CONF_WEATHER_ENTITY:"weather.home"}
IND={const.CONF_INDOOR_TEMP_ENTITY:"sensor.in"}
def nm(schema): return [str(getattr(m,"schema",m)) for m in schema.schema]
async def walk(name,stored,source,own,other):
    """other: keep, clear"""
    hass=FakeHass(); d={k:v for k,v in stored.items() if k!=P}; o={P:stored[P]} if stored.get(P) else {}
    e=FakeEntry(data=d,options=o); e.entry_id="a"; e.unique_id=cf.entry_identity(stored); e.title="H"
    log={}
    hass.config_entries.entries += [e]
    def upd(entry,**k):
        log.update(k)
        if "data" in k: e.data=k["data"]
        if "options" in k: e.options=k["options"]
    hass.config_entries.async_update_entry=upd
    async def rl(i): return True
    hass.config_entries.async_reload=rl
    f=cf.HeatPumpOptimizerConfigFlow(); f.hass=hass; f.context={"source":"reconfigure","entry_id":"a"}
    f._abort_if_unique_id_configured=lambda *a,**k:None
    want={S:source,**own}; oth=P if source=="tibber" else T
    r=await f.async_step_reconfigure(None); pages=[]
    for _ in range(6):
        if r["type"]!="form": break
        pages.append((r["step_id"],[k for k in nm(r["data_schema"]) if k in (T,P)]))
        post=untouched_post(r["data_schema"])
        for k in list(nm(r["data_schema"])):
            if k in want: post[k]=want[k]
        for m in r["data_schema"].schema:
            sv=(getattr(m,"description",None) or {}).get("suggested_value")
            if sv is not None and str(getattr(m,"schema",m)) not in want: post[str(getattr(m,"schema",m))]=sv
        if other=="clear": post.pop(oth,None)
        r=await getattr(f,"async_step_"+r["step_id"])(post)
    eff={**e.data,**e.options}
    fresh={**{k:v for k,v in W.items()},**IND,S:source,**own}
    print(f"{name:44s} {r.get('reason')} token={eff.get(T,'-')} sensor={eff.get(P,'-')} same id as fresh setup={log.get('unique_id')==cf.entry_identity(fresh)}\n    pages {pages}")
    return f,e
async def main():
    base={**W,**IND}
    if hasattr(cf.HeatPumpOptimizerConfigFlow,"async_step_price_sensor"):
        hass=FakeHass(); st={**base,S:"tibber",T:"tok",P:"sensor.p"}; e=FakeEntry(data={k:v for k,v in st.items() if k!=P},options={P:"sensor.p"}); e.entry_id="a"; hass.config_entries.entries+=[e]
        f=cf.HeatPumpOptimizerConfigFlow(); f.hass=hass; f.context={"entry_id":"a"}
        r=await f.async_step_reconfigure(None); r=await f.async_step_user(untouched_post(r["data_schema"]))
        r=await f.async_step_price_tibber({T:"bad"})
        print("refused token, sensor cleared: page shows",{str(m.schema):(m.description or {}).get("suggested_value") for m in r["data_schema"].schema},r["errors"])
    ent="entity" if not hasattr(const,"PRICE_SOURCE_ENTITY") else const.PRICE_SOURCE_ENTITY; tib=const.PRICE_SOURCE_TIBBER
    for act in ("keep","clear"):
        await walk(f"tibber -> sensor, {act} token",{**base,S:tib,T:"tok"},ent,{P:"sensor.p"},act)
        await walk(f"sensor -> tibber, {act} sensor",{**base,S:ent,P:"sensor.p"},tib,{T:"tok"},act)
        await walk(f"stays on sensor, both held, {act} token",{**base,S:ent,T:"tok",P:"sensor.p"},ent,{P:"sensor.p"},act)
    await walk("NULL tibber only, unchanged",{**base,S:tib,T:"tok"},tib,{T:"tok"},"keep")
asyncio.run(main())
