# real first-setup walk, all routes; then plan the entry it stores
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); sys.path.insert(0,os.environ["PRB"])
from n1 import *
import e2e_dhw as E
from heatpump_optimizer import config_flow as cf, const as K
from heatpump_optimizer.thermal_model import ThermalParameters
async def walk(sensor,preset=None,typed=None,quick=None):
    flow=cf.HeatPumpOptimizerConfigFlow(); flow.hass=FakeHass(); flow.hass.states.set("sensor.tank",FakeState("48",unit="°C"))
    if preset: flow._data.update(preset)
    r=await flow.async_step_user(None); menus=["temperature","thermal"]; sug="page not shown"; steps=[]
    for _ in range(40):
        if r["type"]=="create_entry": return sug,{**r["data"],**r.get("options",{})},steps
        if r["type"]=="menu":
            opts=list(r["menu_options"]); steps.append("menu")
            if quick is not None and "quick" in " ".join(opts):
                p=[o for o in opts if "quick" in o][0]
            else: p=menus.pop(0) if menus and menus[0] in opts else opts[0]
            r=await getattr(flow,f"async_step_{p}")(None); continue
        s=r["step_id"]; steps.append(s); a=E.shown(r.get("data_schema"))
        if s=="user": a.update({"name":"x",K.CONF_WEATHER_ENTITY:"weather.home"})
        if s=="price_tibber": a[K.CONF_TIBBER_TOKEN]="token"
        if s=="user_sensors" and sensor: a[K.CONF_DHW_TEMP_ENTITY]="sensor.tank"
        if s=="dhw": sug=a.get(K.CONF_DHW_ENABLED); a.update(typed or {})
        r=await getattr(flow,f"async_step_{s}")(a)
    raise RuntimeError(steps)
def go(n,**k):
    try: sug,st,steps=asyncio.run(walk(**k))
    except Exception as x: print(n,"EXC",repr(x)[:300]); return None
    print(f"{n:44s} suggested={sug} stored={st.get(K.CONF_DHW_ENABLED)} planned={ThermalParameters.from_config(st).dhw_enabled} quick={[s for s in steps if 'quick' in s]}"); return st
a=go("sensor, untouched",sensor=True); b=go("no sensor, untouched",sensor=False)
u=go("sensor for display, unticked",sensor=True,typed={K.CONF_DHW_ENABLED:False}); go("no sensor, ticked",sensor=False,typed={K.CONF_DHW_ENABLED:True})
go("earlier no held, sensor",sensor=True,preset={K.CONF_DHW_ENABLED:False}); go("earlier yes held, no sensor",sensor=False,preset={K.CONF_DHW_ENABLED:True})
go("sensor cleared (None)",sensor=False,preset={K.CONF_DHW_TEMP_ENTITY:None})
go("device prefill of windows, no sensor",sensor=False,preset={K.CONF_DHW_WINDOWS:"06:00-08:00"})
go("quick route, sensor",sensor=True,quick=1); go("quick route, no sensor",sensor=False,quick=1)
def plan(st):
    x={k:v for k,v in (st or {}).items() if k.startswith("dhw_") and k!=K.CONF_DHW_TEMP_ENTITY}
    c,r=run(None,extra=x); d=c._opt_config.dt_hours; return dict(dhw=round(sum(r.dhw_power_schedule or [0])*d,2),space=round(sum(r.power_schedule)*d,2),room_min=round(min(r.room_temp_trajectory),2))
print("plan after untouched submit  ",plan(a)); print("plan after unticking        ",plan(u))
