"""Whole cycles of a house in Control whose pump reports a fault; the clock is set back 3 h an hour later. Writes and notices by real minute."""
import os, sys
root=sys.argv[1]; os.chdir(root); sys.path.insert(0,os.path.join(root,"tests/hastub")); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lvbase import *
from homeassistant.helpers import storage
U={"unit_of_measurement":"°C","min":5,"max":65,"step":0.5}; O={"options":["heat","dhw","heat+dhw","off"]}
async def run(back, ignored):
    storage._reset_store_disk(); REG.issues.clear(); dt_util.freeze(T0)
    hass=new_hass(); calls=[]
    async def call(d,s,data=None,**k): calls.append(f"{s} {(data or {}).get('entity_id')}")
    hass.services.async_call=call; hass.bus.async_fire=lambda *a,**k: None
    for s,v,a in (("sensor.tank","44",U),("number.space","35",U),("number.dhw","50",U),("select.mode","heat+dhw",O)): hass.states.set(s,FakeState(v,attributes=a))
    f=FakeState("on"); f.last_changed=f.last_updated=f.last_reported=T0; hass.states.set("binary_sensor.f",f)
    e=FakeEntry(data=house(dhw_enabled=True,dhw_tank_volume=200.0,dhw_temp_entity="sensor.tank",pump_duty_mode="control",space_setpoint_entity="number.space",dhw_setpoint_entity="number.dhw",heat_pump_mode_entity="select.mode",heat_pump_fault_entity="binary_sensor.f",fault_hold=True),entry_id="01H")
    hass.config_entries.entries+=[e]; dt_util.freeze(T0+timedelta(minutes=15)); c=await setup(hass,e); rows=[]
    for m in range(30,330,30):
        dt_util.freeze(T0+timedelta(minutes=m)-timedelta(hours=back if m>=90 else 0)); calls.clear()
        await whole_cycle(c); await hass.settle()
        if ignored and m==30: REG.ignore(DOMAIN,next(i for _d,i in REG.issues if "fault_hold" in i))
        rows.append((m,len(calls),any("fault_hold" in i for _d,i in REG.issues),any("fault_hold" in i for i in REG.shown())))
    print(f"set back {back} h, ignored {ignored}: (minute, writes to the pump, notice there, notice shown)",rows)
async def main():
    for b,i in ((0,False),(3,False),(0,True),(3,True)): await run(b,i)
asyncio.run(main())
