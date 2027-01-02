"""Ceilings and heating under a limit of 0 kW, the mode read from a real entity in a full cycle; and under the user's own block switch.
Run: PYTHONPATH=tests/hastub python3 modes.py REPO"""
import sys, asyncio, logging
from datetime import timedelta
from dataclasses import replace
REPO=sys.argv[1]
sys.path[:0]=[f"{REPO}/{d}" for d in ("tests","tests/hastub","custom_components")]
logging.disable(logging.CRITICAL)
from unittest import mock
import numpy as np, generality_matrix as gm
from harness import FakeState
from homeassistant.util import dt as dt_util
from plants import _R9F13_NOW as NOW, _r9f13_make as make
from heatpump_optimizer import coordinator as cm, boost
ON={"compressor_modulation":"on_off","heat_pump_min_power":3.0,"heat_pump_max_power":3.0,"power_limit_entity":"input_number.limit"}
W={"dhw_enabled":True,"dhw_tank_volume":200.0,"dhw_windows":"06:00-09:00,17:00-22:00","dhw_temp_entity":"sensor.tank"}
SM={"buffer_tank_volume":750.0,"mixing_valve_mode":"smart_read"}
STORES={"no tank":{}, "one tank":W, "buffer and tank":{**W,**SM}, "combi":gm.two_tanks({**W,**SM})}
SRC={"select":("select.mode",{"options":["Heating","DHW (Hot Water)","Heating + DHW"]}),"climate":("climate.hp",{}),"mqtt sensor":("sensor.mode",{})}
TXT={"heat":{"select":"Heating","climate":"heat","mqtt sensor":"Heating"},"dhw":{"select":"DHW (Hot Water)","climate":"DHW","mqtt sensor":"DHW (Hot Water)"},"both":{k:"Heating + DHW" for k in SRC}}
async def go(store,src,mode,room,tank,block=None,hour=17):
    at=NOW.replace(hour=hour,minute=0); dt_util.freeze(at)
    eid,attr=SRC[src]
    hass,entry,c=make(f"m{store}{src}{mode}{room}{tank}{block}{hour}",{**ON,**STORES[store],"heat_pump_mode_entity":eid})
    entry.async_create_background_task=lambda h,j,name=None,**k:j.close()
    hass.states.set(eid,FakeState(TXT[mode][src],attributes=attr)); hass.states.set("sensor.indoor",FakeState(str(room)))
    hass.states.set("sensor.tank",FakeState(str(tank),attributes={"unit_of_measurement":"°C"}))
    hass.states.set("input_number.limit",FakeState("0",attributes={"unit_of_measurement":"kW"}))
    if block: boost.held_for(c).blocked[block]=at+timedelta(hours=8); boost.held_for(c).block_length[block]=timedelta(hours=8)
    async def solve(_h,o,i): return cm.optimize_in_process(o,i)
    with mock.patch.object(cm,"_await_optimize",solve): await c._async_update_data()
    r=c._optimization_result; s=c._pump_signals
    if r is None: return print("MODE",store,src,mode,"no plan")
    sp=np.asarray(r.power_schedule)[:6]; hw=np.asarray(r.dhw_power_schedule or np.zeros(99))[:6]
    a=c._current_action
    print(f"MODE {store:15} {src:11} {mode:4} rooms {room} tank {tank} {('user blocks '+block+(' held off: '+str(boost.held_for(c).held_off.get(block,('no',))[0]))) if block else ''} {hour}h: blocked space {s.space_blocked} water {s.dhw_blocked}; ceiling {np.max(r.ceilings_kw[:6]):.1f}; planned in the limit's 1.5 h rooms {sp.sum()/4:.1f} water {hw.sum()/4:.1f} kWh; now {a.get('power') or 0:.1f}+{a.get('dhw_power') or 0:.1f} kW",flush=True)
arm=sys.argv[2]
if arm=="src":
    for st in STORES:
        for src in SRC:
            asyncio.run(go(st,src,"heat",21.0,30.0))        # cold tank, no water mode: 0
            asyncio.run(go(st,src,"dhw",15.0,55.0))         # cold rooms, no heat mode: 0
elif arm=="ctl":
    for st in STORES:
        asyncio.run(go(st,"select","both",21.0,30.0)); asyncio.run(go(st,"select","both",15.0,55.0))
        asyncio.run(go(st,"select","heat",15.0,30.0))
else:
    for st in ("one tank","combi"):
        for h in (16,17,2): asyncio.run(go(st,"select","both",21.0,30.0,"dhw",h))
        asyncio.run(go(st,"select","both",17.5,55.0,"space",17)); asyncio.run(go(st,"select","both",15.0,55.0,"space",17))
