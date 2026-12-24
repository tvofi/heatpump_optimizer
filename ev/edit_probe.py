"""Pump off when control starts, no baseline armed. The switch reads on; the set-point entity still shows the
off number for `lag` s, then the pump's own. Which number does the off restore capture, and is a dropped
write's fallback adopted as an edit?"""
import sys, asyncio, inspect
sys.path[:0] = ["tests", "custom_components"]
from datetime import timedelta
from harness import FakeEntry, FakeState
from plants import _r11ar_hass, _r11ar_config, _r11ar_coord, _r11ar_plan, _R11AR_T0
from homeassistant.util import dt as dt
from heatpump_optimizer import pump_arbiter as pa, off_restore
from heatpump_optimizer.const import MODE_AUTO
ids = iter(range(999))

async def run(lag, armed, drops, unit="flow", tick=60):
    off_restore_reads={}
    hass = _r11ar_hass(); n=[0]
    e = FakeEntry(data={**_r11ar_config(), "space_setpoint_unit": unit}, entry_id=f"sw{next(ids)}")
    c = _r11ar_coord(hass, e); c._mode = MODE_AUTO; c._optimization_result = _r11ar_plan("s"*16)
    dev = {"own": "45" if unit=="flow" else "21.0"}
    offn = "25" if unit=="flow" else "16"
    attrs = {"min": 25 if unit=="flow" else 5, "max": 63 if unit=="flow" else 30, "step": 1}
    seen=[]; pa.async_track_state_change_event = lambda _h, i, a: (seen.append((list(i), a)), (lambda: None))[1]
    tasks=[]; hass.async_create_task = lambda co: tasks.append(co)
    def at(s): dt.freeze(_R11AR_T0+timedelta(seconds=s)); c._last_optimization=dt.now()
    def setp(v): hass.states.set("number.water_set", FakeState(v, attributes=attrs))
    async def fire(ent):
        for i,a in seen[:1]:
            if ent in i: a(None)
        while tasks: await tasks.pop()
    async def land(ok=True):
        got=[]
        for d,s,data in list(hass.services.calls):
            ent=(data or {}).get("entity_id")
            if ent=="number.water_set":
                got.append(data["value"])
                if ok: dev["own"]=str(data["value"]); setp(dev["own"])
            elif ent in("select.pump_mode",): hass.states.get(ent).state=data["option"]
            elif ent=="number.dhw_set": hass.states.get(ent).state=str(data["value"])
        hass.services.calls.clear(); return got
    log=[]
    if armed:
        at(0); hass.states.set("switch.hp", FakeState("on", last_updated=dt.now()-timedelta(hours=1))); setp("40" if unit=="flow" else "20")
        await pa.apply(c); log.append(("arm", await land()))
        own=dev["own"]
    at(300); hass.states.set("switch.hp", FakeState("off", last_updated=dt.now())); setp(offn); await pa.apply(c); await land(); await fire("switch.hp"); await land()
    if armed: dev["own"]="45" if unit=="flow" else "21"   # power-on reset
    at(600)
    if lag==0: setp(dev["own"])
    hass.states.set("switch.hp", FakeState("on", last_updated=dt.now())); await fire("switch.hp")
    log.append(("on", await land(ok=not drops)))
    if lag and hass.states.get("number.water_set").state==offn:
        at(600+lag); setp(dev["own"]); await fire("number.water_set"); log.append((f"+{lag}", await land()))
    for m in (1,2,3):
        at(600+tick*m); await pa.apply(c); log.append((f"tick{m}", await land()))
    edits=[]
    for m,v in ((5,"47"),(8,"48")) if unit=="flow" else ((5,"22"),(8,"23")):
        at(600+60*m); dev["own"]=v; setp(v); await fire("number.water_set"); w=await land()
        for k in (1,2):
            at(600+60*(m+k)); await pa.apply(c); w+=await land()
        bb=await off_restore.async_armed_entry(hass, e, pa.CONSUMER)
        edits.append((v,"baseline",bb and bb["value"],"writes",w,"miss",dict(pa.state_for(c).misses)))
    print("   EDITS",edits)
    from heatpump_optimizer.const import MODE_OFF
    from heatpump_optimizer.coordinator import _ctx_of
    b=await off_restore.async_armed_entry(hass, e, pa.CONSUMER)
    pre=hass.states.get("number.water_set").state
    at(1300); hass.services.calls.clear()
    await off_restore.async_mode_change(hass, e, _ctx_of(c)._config, MODE_AUTO, MODE_OFF)
    offw=[(d or {}).get("value") for _a,_s,d in hass.services.calls if (d or {}).get("entity_id")=="number.water_set"]
    return "baseline",b and b["value"],"Off writes",offw,"before Off",pre, hass.states.get("number.water_set").state, pa.state_for(c).misses, log
for unit in ("flow","indoor"):
  for lag in (0,3,25):
    for armed,drops in ((False,False),(False,True),(True,False),(True,True)):
        try: r=asyncio.run(run(lag,armed,drops,unit))
        except Exception as x: r=repr(x)
        print(unit,"lag",lag,"armed" if armed else "unarmed","drops" if drops else "takes",r)
