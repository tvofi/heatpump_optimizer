"""Which paths switch the pump on while the main fuse leaves it nothing: as the code is (today), and with the three sites the note names repaired (three).
House: on/off pump of 3 kW behind a supply switch, tank, 16 A fuse guard on, 10.9 kW of other loads. Run: PYTHONPATH=tests/hastub python3 fuse.py REPO"""
import sys, asyncio, logging, contextlib
from datetime import timedelta
REPO=sys.argv[1]
sys.path[:0]=[f"{REPO}/{d}" for d in ("tests","tests/hastub","custom_components")]
logging.disable(logging.CRITICAL)
from unittest import mock
from harness import FakeState
from homeassistant.util import dt as dt_util
from plants import _R9F13_NOW as NOW, _r9f13_make as make
from heatpump_optimizer import coordinator as cm, boost, pump_arbiter as pa, sysid
OUT=sys.argv[2] if len(sys.argv)>2 else "-3.0"
H={"compressor_modulation":"on_off","heat_pump_min_power":3.0,"heat_pump_max_power":3.0,"heat_pump_switch_entity":"switch.hp",
   "dhw_enabled":True,"dhw_tank_volume":200.0,"fuse_guard_enabled":True,"main_fuse_amperes":16,"house_power_entity":"sensor.house"}
def zero(a):
    a.update(power=0.0,dhw_power=0.0,power_normalized=0.0,heat_pump_on=False,dhw_heating_active=False); return a
async def run(case, fixed, house="10900"):
    dt_util.freeze(NOW); hass,entry,c=make(f"f{case}{fixed}{house}",H)
    entry.async_create_background_task=lambda h,j,name=None,**k: j.close()
    hass.states.set("sensor.outdoor",FakeState(OUT)); [w.__setitem__("temperature",float(OUT)) for w in c._weather_forecast]; hass.states.set("sensor.indoor",FakeState("19.0"))
    hass.states.set("switch.hp",FakeState("off")); hass.states.set("sensor.house",FakeState(house,attributes={"unit_of_measurement":"W"}))
    async def solve(_h,o,i): return cm.optimize_in_process(o,i)
    with contextlib.ExitStack() as s:
        s.enter_context(mock.patch.object(cm,"_await_optimize",solve))
        if fixed:
            real=boost.overlay
            def ov(a,held,**k):
                real(a,held,**k)
                if held.until: zero(a)
            s.enter_context(mock.patch.object(boost,"overlay",ov))
            fm=cm.HeatPumpOptimizerCoordinator._fixed_mode_action
            s.enter_context(mock.patch.object(cm.HeatPumpOptimizerCoordinator,"_fixed_mode_action",lambda self: zero(dict(fm(self))) if self._mode=="boost" else fm(self)))
            lk=pa._level_kw
            s.enter_context(mock.patch.object(pa,"_level_kw",lambda i,n,b,r=None: 0.0 if b else lk(i,n,b,r)))
        await c._async_update_data()
        caps=None if c._optimization_result.ceilings_kw is None else c._optimization_result.ceilings_kw[:4].round(2).tolist()
        hass.services.calls.clear()
        held=boost.held_for(c)
        ch={"boost rooms":"space","boost tank":"dhw"}.get(case)
        if ch: held.until[ch]=NOW+timedelta(hours=2)
        if case in("boost mode","comfort mode"): c._mode=case.split()[0]
        if case=="experiment":
            cmd=sysid.override_action(c._current_action,3.0,"probe",3.0)
            async def exp(_p,self=c): boost.adopt_plan(self,cmd)
            c._run_system_identification=exp
            boost.adopt_plan(c,cmd); await c._actuate_plan()
        else:
            dt_util.freeze(NOW+timedelta(minutes=1)); await c._async_update_data()
    a=c._current_action; sw=[x[1] for x in hass.services.calls if x[0]=="switch"]
    print(f"FUSE {'three sites repaired' if fixed else 'today':20} house {float(house)/1000:4.1f} kW {case:13}: ceilings {caps}; action {a.get('power') or 0:.1f}+{a.get('dhw_power') or 0:.1f} kW, heat_pump_on {a.get('heat_pump_on')}; switch calls {sw}; cycle_on {c._cycle_on()}",flush=True)
for fixed in (False,True):
    for case in ("plan","boost rooms","boost tank","boost mode","comfort mode","experiment"): asyncio.run(run(case,fixed))
for case in ("plan","boost rooms"): asyncio.run(run(case,False,"2000"))
