#!/usr/bin/env python3
"""D10-s1-71, 72, 73, 75, 76, 77, independent. One section per finding; METRIC on each RESULT line's comment.
RUN: $HOME/venv-ci/bin/python3 $HOME/verify-D10-1/h7x_rules.py   (tree root; 76 also reads the real HA
package_constraints.txt from $HOME/work/typ-clean)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import R, tail
import asyncio, inspect, json, pathlib, re, threading, logging
from unittest import mock
from unittest.mock import AsyncMock
from harness import FakeEntry, FakeHass, FakeState
import golden
import custom_components.heatpump_optimizer as pkg
from custom_components.heatpump_optimizer import config_flow as cf, const as c, entry_config as ec, services, coordinator as co
logging.disable(logging.CRITICAL)
P=pathlib.Path("custom_components/heatpump_optimizer"); sec=lambda s: print("##",s)
CFG=dict(golden.coordinator_scenarios()["coord_minimal"])
def H(): return FakeHass({"weather.home":FakeState("sunny",attributes={"temperature":1.0}),"sensor.np":FakeState("0.5")})

sec("71: Tibber POSTs per day at each end of the UI range, from POSTs counted over 6 real _async_update_data calls")
class Resp:
    status=503
    async def __aenter__(s): return s
    async def __aexit__(s,*a): return False
    async def json(s,*a,**k): return {}
    async def text(s): return ""
async def polls(mins):
    cfg={**CFG,c.CONF_OPTIMIZATION_INTERVAL:mins}; k=[0]
    class S:
        def post(s,*a,**kw): k[0]+=1; return Resp()
    x=co.HeatPumpOptimizerCoordinator(H(),FakeEntry(data=cfg)); err=set()
    with mock.patch.object(co,"async_get_clientsession",return_value=S()):
        for _ in range(6):
            try: await x._async_update_data()
            except Exception as e: err.add(type(e).__name__)
    return x.update_interval.total_seconds()/60,k[0],err
for m in (10,30,120):
    iv,k,err=asyncio.run(polls(m)); R(f"posts_per_day_at_{m}min",k/6*1440/m,f"posts/day (posts {k} in 6 cycles, raised {err}, constructor interval {m}->{iv:.2f} min at last)")
rows=[r for r in cf._OPTION_FIELDS if re.search("interval|_minutes",r.key)]
print("user-editable interval-like options:",[(r.step,r.key) for r in rows])
R("options_rows_optimization_interval",sum(r.key==c.CONF_OPTIMIZATION_INTERVAL for r in cf._OPTION_FIELDS))

sec("73: does an options page edit price_entity, and does its place change what the integration reads")
R("options_pages_editing_price_entity",sum(r.key==c.CONF_PRICE_ENTITY for r in cf._OPTION_FIELDS),str([r.step for r in cf._OPTION_FIELDS if r.key==c.CONF_PRICE_ENTITY]))
for k in sorted(ec.DATA_ONLY): R(f"options_pages_editing_{k}",sum(r.key==k for r in cf._OPTION_FIELDS))
eff={"name":"HP",c.CONF_PRICE_SOURCE:c.PRICE_SOURCE_ENTITY,c.CONF_PRICE_ENTITY:"sensor.np",c.CONF_WEATHER_ENTITY:"weather.home"}
d,o=ec.placed(eff)
with mock.patch.object(ec,"DATA_ONLY",ec.DATA_ONLY|{c.CONF_PRICE_ENTITY}): d2,o2=ec.placed(eff)
a,b=(ec.EntryConfig.from_mapping({**x,**y}) for x,y in ((d,o),(d2,o2)))
R("config_read_differs_by_place",int(a!=b)); R("keys_in_both_places",len(set(d)&set(o)))
m=[k for k in re.findall(r'CONF_\w*ENTITY\w*',(P/"config_flow.py").read_text())]
R("entity_ids_editable_in_options",sum(r.key.endswith("_entity") for r in cf._OPTION_FIELDS),"(all stored in options)")

sec("72: is the name asked, is it prefilled, and what does it become (title / entity ids)")
async def user():
    f=cf.HeatPumpOptimizerConfigFlow(); f.hass=H(); f.context={"source":"user"}
    form=await f.async_step_user(); out={}
    for k in form["data_schema"].schema:
        n=str(getattr(k,"schema",k)); df=getattr(k,"default",None)
        out[n]=(type(k).__name__, df() if callable(df) else df)
    return out
u=asyncio.run(user()); print(u); R("user_step_asks_name",int("name" in u))
async def title(nm):
    f=cf.HeatPumpOptimizerConfigFlow(); f.hass=H(); f.context={"source":"user"}
    with mock.patch.object(cf,"price_entity_error",return_value=None):
        await f.async_step_user({"name":nm,"price_source":c.PRICE_SOURCE_ENTITY,"weather_entity":"weather.home"})
        await f.async_step_price_sensor({c.CONF_PRICE_ENTITY:"sensor.np"}); await f.async_step_user_sensors({})
        return (await f.async_step_setup_overview({})).get("title")
R("title_follows_name",int(asyncio.run(title("Cabin"))=="Cabin"))

sec("75: services registered by async_setup with no config entry; thread they register on; shape")
async def setup():
    h=FakeHass(); n=[]; o=h.services.async_register
    def reg(dom,svc,*a,**k): n.append((svc,threading.get_ident())); return o(dom,svc,*a,**k)
    h.services.async_register=reg; ok=await pkg.async_setup(h,{}); return ok,n,threading.get_ident()
ok,n,t=asyncio.run(setup()); import yaml
R("services_registered_without_entry",len(n),f"of {len(yaml.safe_load((P/'services.yaml').read_text()))}"); R("registered_off_loop_thread",sum(x[1]!=t for x in n))
R("async_register_services_is_coroutine",int(inspect.iscoroutinefunction(services.async_register_services)))
R("name_async_setup_services_present",int(hasattr(services,"async_setup_services")))
R("callback_marked",int(bool(getattr(services.async_register_services,"_hass_callback",False))))

sec("76: requirements without '==', and what the installed HA release itself pins")
req=json.loads((P/"manifest.json").read_text())["requirements"]; R("requirements_without_exact_pin",sum("==" not in r for r in req),str(req))
pc=pathlib.Path.home()/"work/typ-clean/lib/python3.14/site-packages/homeassistant/package_constraints.txt"
print("HA 2026.12.4 constraints:",[l for l in pc.read_text().splitlines() if re.match(r"(numpy|scipy)\b",l)], "hacs floor", json.loads(pathlib.Path("hacs.json").read_text()).get("homeassistant"))

sec("77: unique_id suffixes with the platform name as an underscore token, and collisions, over every entity")
from custom_components.heatpump_optimizer import sensor,binary_sensor,button,climate,switch,datetime as dtp
async def ents():
    h=H(); e=FakeEntry(entry_id="E1",data=dict(CFG),options={"dhw_enabled":True,"hybrid_source_enabled":True}); e.runtime_data=co.HeatPumpOptimizerCoordinator(h,e); r=[]
    for nme,mod in (("sensor",sensor),("binary_sensor",binary_sensor),("button",button),("climate",climate),("switch",switch),("datetime",dtp)):
        b=[]; await mod.async_setup_entry(h,e,b.extend); r+=[(nme,getattr(x,'unique_id',None) or x._attr_unique_id) for x in b]
    return r
E=asyncio.run(ents()); hit=[x for x in E if f"_{x[0]}_" in f"_{x[1].removeprefix('E1_')}_"]
R("entities",len(E)); R("platform_token_in_unique_id",len(hit),str(hit)); R("unique_id_collisions",len(E)-len(set(E))); tail()
