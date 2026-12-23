"""D6-s6-03. Metric: notice ids left in the issue registry after a FRESH coordinator (as after a reload; unload deletes no issue)
ran 3 healthy cycles with the notice pre-seeded as the previous instance left it. Control: solve_failures (cleared unconditionally).
Run from a tree root: PYTHONPATH=tests/hastub:tests:custom_components python3 h_reload.py"""
import asyncio, logging, os, re
from datetime import datetime, timedelta, timezone
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
logging.disable(logging.CRITICAL)
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry
from homeassistant.util import dt
from homeassistant.helpers import issue_registry as ir
import heatpump_optimizer as I
T0=datetime(2026,1,14,12,0,tzinfo=timezone.utc)
IDS=["price_feed_stale","pump_mode_unreadable","dhw_legionella_off_step","dhw_legionella_overdue","dhw_legionella_mode_blocked",
     "dhw_disinfection_write_failed","pump_mode_cooling","pump_mode_cooling_kept","pump_write_ignored","solve_failures"]
async def one():
    dt.freeze(T0); h=FakeHass(); h.bus.async_fire=lambda *a,**k:None
    tasks=[]
    def spawn(c,name=None,eager_start=True):
        tasks.append(asyncio.get_running_loop().create_task(c)); return tasks[-1]
    h.async_create_task=spawn
    async def settle():
        while tasks:
            p=tasks[:]; tasks.clear(); await asyncio.wait(p,timeout=20)
    hour=T0.replace(minute=0)
    def S(e,v,unit=None,**a): h.states.set(e,FakeState(v,unit=unit,attributes=a,last_updated=dt.now()))
    def world():
        S("sensor.prices","0.5",raw_today=[{"start":(hour+timedelta(hours=i)).isoformat(),"value":0.5+0.1*(i%5)} for i in range(-2,60)])
        S("sensor.in","21","°C"); S("sensor.out","0","°C"); S("sensor.dhw","55","°C")
        S("select.mode","Heating + DHW",options=["Heating","DHW (Hot Water)","Heating + DHW","Cooling","Cooling + DHW"])
        S("number.dhw","50","°C",min=35,max=70,step=1); S("switch.dis","off")
    world()
    e=FakeEntry(data={"price_source":"entity","price_entity":"sensor.prices","indoor_temp_entity":"sensor.in","outdoor_temp_entity":"sensor.out",
        "dhw_enabled":True,"dhw_temp_entity":"sensor.dhw","heat_pump_mode_entity":"select.mode","pump_duty_mode":"control",
        "dhw_setpoint_entity":"number.dhw","dhw_setpoint":50.0,"dhw_disinfection_switch_entity":"switch.dis"})
    for i in IDS:
        ir.async_create_issue(h,"heatpump_optimizer",i,is_fixable=False,severity="warning",translation_key=i)
    assert await ha_setup_entry(I,h,e); await settle()
    for n in range(3):
        dt.freeze(T0+timedelta(minutes=30*(n+1))); world(); await e.runtime_data.async_refresh(); await settle()
    left={x[1] for x in h.issues if x[0]=="heatpump_optimizer"}
    ok=e.runtime_data.last_update_success
    return left, ok
left,ok=asyncio.run(one())
for i in IDS: print(f"RESULT {i}_left={int(i in left)}")
print("RESULT healthy_last_update_success", ok)
print(f"RESULT left_of_nine={sum(i in left for i in IDS[:-1])} count")
