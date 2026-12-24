"""Restart of Home Assistant while the pump is off. Baseline 40 armed and stored before the restart.
`sw`: what the switch reads at the first pass after it (off, or unavailable). Off number 25, pump's own 45, plan 38."""
import sys, asyncio
sys.path[:0] = ["tests", "custom_components"]
from datetime import timedelta
from harness import FakeEntry, FakeState
from plants import _r11ar_hass, _r11ar_config, _r11ar_coord, _r11ar_plan, _R11AR_T0
from homeassistant.util import dt as dt
from heatpump_optimizer import pump_arbiter as pa, off_restore
from heatpump_optimizer.const import MODE_AUTO, MODE_OFF
from heatpump_optimizer.coordinator import _ctx_of
ids = iter(range(999)); seen=[]
pa.async_track_state_change_event = lambda _h, i, a: (seen.append((list(i), a)), (lambda: None))[1]
async def run(armed, sw, drops, lag, atreading="25"):
    seen.clear(); hass=_r11ar_hass(); eid=f"rs{next(ids)}"
    tasks=[]; hass.async_create_task=lambda co: tasks.append(co)
    A={"min":25,"max":63,"step":1}; dev={"own":"40"}; log=[]
    def setp(v): hass.states.set("number.water_set", FakeState(v, attributes=A))
    def boot():
        e=FakeEntry(data=_r11ar_config(), entry_id=eid); c=_r11ar_coord(hass,e); c._mode=MODE_AUTO; c._optimization_result=_r11ar_plan("s"*16); return e,c
    def at(s):
        dt.freeze(_R11AR_T0+timedelta(seconds=s)); c._last_optimization=dt.now()
    async def fire(ent):
        for i,a in seen[-1:]:
            if ent in i: a(None)
        while tasks: await tasks.pop()
    def land(ok=True):
        got=[]
        for d,s,data in list(hass.services.calls):
            ent=(data or {}).get("entity_id")
            if ent=="number.water_set":
                got.append(data["value"])
                if ok: dev["own"]=str(data["value"]); setp(dev["own"])
            elif ent=="select.pump_mode": hass.states.get(ent).state=data["option"]
            elif ent=="number.dhw_set": hass.states.get(ent).state=str(data["value"])
        hass.services.calls.clear(); return got
    e,c=boot()
    if armed:
        at(0); hass.states.set("switch.hp",FakeState("on", last_updated=dt.now()-timedelta(hours=1))); setp("40"); await pa.apply(c); log.append(("arm",land()))
    at(300); hass.states.set("switch.hp",FakeState("off", last_updated=dt.now())); setp("25"); await pa.apply(c); land()
    dev["own"]="45"; e,c=boot()
    at(600); hass.states.set("switch.hp",FakeState(sw, last_updated=dt.now())); setp(atreading); await pa.apply(c); log.append(("boot "+sw,land(ok=False)))
    at(630); hass.states.set("switch.hp",FakeState("off", last_updated=dt.now())); await fire("switch.hp"); log.append(("off",land(ok=False)))
    at(720); await pa.apply(c); land(ok=False)
    at(900); hass.states.set("switch.hp",FakeState("on", last_updated=dt.now())); await fire("switch.hp"); log.append(("on",land(ok=not drops)))
    if hass.states.get("number.water_set").state==atreading:
        at(900+lag); setp(dev["own"]); await fire("number.water_set"); log.append((f"+{lag}",land()))
    for m in (1,2,3): at(900+60*m); await pa.apply(c); log.append((f"t{m}",land()))
    b=await off_restore.async_armed_entry(hass,e,pa.CONSUMER)
    return "baseline",b and b["value"],"reads",hass.states.get("number.water_set").state,"misses",dict(pa.state_for(c).misses),log
for armed in (True,False):
  for sw in ("off","unavailable"):
    for drops in (False,True):
      for lag in (3,25):
        try: r=asyncio.run(run(armed,sw,drops,lag))
        except Exception as x: r=repr(x)
        print("armed" if armed else "unarmed","boot",sw,"drops" if drops else "takes","lag",lag,*r)
for rd in ("unavailable","unknown"):
    print("reading at switch-on",rd,"unarmed",*asyncio.run(run(False,"off",False,3,rd)))
