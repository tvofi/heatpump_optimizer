"""D6-s6-08 / -09. (a) minutes from a manual switch-off during a fault hold to the next switch.turn_on; (b) select_option call minutes
over 60 min with the mode reading Cooling and no_cooling_circuit on, per pump_duty_mode (off/observe/control).
Cycle every DEFAULT_OPTIMIZATION_INTERVAL, minute ticks through the registered time-interval callbacks.
Run from a tree root: PYTHONPATH=tests/hastub:tests:custom_components python3 h_timing.py"""
import asyncio, logging
from datetime import timedelta
logging.disable(logging.CRITICAL)
from homeassistant.util import dt
from harness import FakeEntry, FakeHass, FakeState
from plants import _LC_DATA, _R11AR_T0 as T0, _r11ar_plan
from heatpump_optimizer import pump_arbiter as pa, const
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
timers=[]
pa.async_track_time_interval=lambda h,fn,i:(timers.append(fn),(lambda:None))[1]
CY=const.DEFAULT_OPTIMIZATION_INTERVAL
async def run(plan_str,duty,*,switch=True,mode="Heating",extra=None,fault="on",off_at=None,end=72,ncc=False):
    timers.clear()
    st={"select.hp_mode":FakeState(mode,last_updated=T0-timedelta(hours=1),attributes={"options":["Heating","Cooling","DHW (Hot Water)","Heating + DHW","Cooling + DHW"]}),
        "sensor.outdoor":FakeState("5",unit="°C",last_updated=T0),"binary_sensor.f":FakeState(fault,last_updated=T0-timedelta(minutes=30))}
    if switch: st["switch.hp"]=FakeState("on",last_updated=T0-timedelta(hours=1))
    h=FakeHass(st); calls=[]; sel=[]; m=[0]
    def sw(v):
        async def f(call):
            calls.append((m[0],v)); h.states.set("switch.hp",FakeState(v,last_updated=T0+timedelta(minutes=m[0])))
        return f
    async def so(call): sel.append(m[0])
    h.services.async_register("switch","turn_on",sw("on")); h.services.async_register("switch","turn_off",sw("off"))
    h.services.async_register("select","select_option",so)
    d={k:v for k,v in _LC_DATA.items() if k!="frost_hold"}
    d.update({"outdoor_temp_entity":"sensor.outdoor","heat_pump_mode_entity":"select.hp_mode","pump_duty_mode":duty,"no_cooling_circuit":ncc,
              "heat_pump_fault_entity":"binary_sensor.f"})
    if switch: d["heat_pump_switch_entity"]="switch.hp"
    c=C(h,FakeEntry(data=d,entry_id="x%d"%id(h))); c._mode="auto"; plan=_r11ar_plan(plan_str)
    for i in range(end+1):
        now=T0+timedelta(minutes=i); dt.freeze(now); m[0]=i
        if off_at is not None and i==off_at: h.states.set("switch.hp",FakeState("off",last_updated=now))
        if i%CY==0:
            c._optimization_result,c._last_optimization=plan,now
            await c._update_current_state()
            c._cut_action(HeatPumpOptimizer(c._thermal_model,c._ctx._opt_config))
            await c._apply_action()
            async with pa.state_for(c).tail_lock: await c._async_step_tail()
        if i:
            for t in list(timers): await t(now)
    dt.freeze(None)
    on=[t for t,v in calls if v=="on" and off_at is not None and t>=off_at]
    return (on[0]-off_at if on else None), sel
async def main():
    for off in (1,8,17):
        for p in ("ssssssss","--------"):
            r,_=await run(p,"observe",off_at=off)
            print(f"RESULT off_at={off} plan={p[0]} minutes_to_on={r}")
    r,_=await run("ssssssss","observe",off_at=8,fault="off"); print("RESULT nofault_off_at=8 minutes_to_on",r)
    for duty in ("off","observe","control"):
        for switch,p in ((True,"ssssssss"),(False,"ssssssss"),(True,"--------")):
            _,sel=await run(p,duty,switch=switch,mode="Cooling",ncc=True,fault="off",end=60)
            print(f"RESULT kept_cooling duty={duty} switch={switch} plan={p[0]} mode_writes={len(sel)} at={sel[:4]}")
    _,sel=await run("ssssssss","observe",mode="Cooling",ncc=False,fault="off",end=60); print("RESULT null_no_cooling_circuit_off writes",len(sel))
asyncio.run(main())
