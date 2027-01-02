"""Every service call and MQTT message of the real coordinator over four cycles (0, 20, 40, 75 min) with both new fields unset: a hash per house.
Run: PYTHONPATH=tests/hastub python3 cmds.py REPO PART(0-3)"""
import sys, asyncio, logging, hashlib
from datetime import timedelta
REPO,PART=sys.argv[1],int(sys.argv[2])
sys.path[:0]=[f"{REPO}/{d}" for d in ("tests","tests/hastub","custom_components")]
logging.disable(logging.CRITICAL)
from unittest import mock
import generality_matrix as gm
from harness import FakeState
from homeassistant.util import dt as dt_util
from homeassistant.components import mqtt
from plants import _R9F13_NOW as NOW, _r9f13_make as make
from heatpump_optimizer import coordinator as cm, boost
ON={"compressor_modulation":"on_off","heat_pump_min_power":3.0,"heat_pump_max_power":3.0}
A={"heat_pump_switch_entity":"switch.hp","dhw_enabled":True,"dhw_tank_volume":200.0,"dhw_setpoint_entity":"number.dhw","space_setpoint_entity":"number.space","space_setpoint_unit":"flow_temperature","heat_pump_mode_entity":"select.mode","pump_duty_mode":"control","dhw_temp_entity":"sensor.tank"}
SM={"buffer_tank_volume":750.0,"mixing_valve_mode":"smart_write"}
FUSE={"fuse_guard_enabled":True,"main_fuse_amperes":16,"house_power_entity":"sensor.house"}
MG={"mold_guard_enabled":True,"indoor_humidity_entity":"sensor.rh"}
ECL={"ecl110_displace_set_topic":"ecl/set","ecl110_command_topic":"ecl/cmd"}
def mode(m): return lambda c: setattr(c,"_mode",m)
def bst(ch): return lambda c: boost.held_for(c).until.__setitem__(ch,NOW+timedelta(minutes=50))
def blk(ch): return lambda c: boost.held_for(c).blocked.__setitem__(ch,NOW+timedelta(minutes=50))
H={
 "control modulating":(A,None,{}),"control on/off":({**A,**ON},None,{}),"heat only mode":(A,None,{"mode":"Heating"}),"water only mode":(A,None,{"mode":"DHW (Hot Water)"}),
 "fuse nearly full":({**A,**FUSE},None,{"house":"9000"}),"fuse, on/off, full":({**A,**ON,**FUSE},None,{"house":"10900"}),"comfort":(A,mode("comfort"),{}),"boost mode, fuse":({**A,**FUSE},mode("boost"),{"house":"9000"}),
 "boost rooms":(A,bst("space"),{}),"boost tank, on/off":({**A,**ON},bst("dhw"),{}),"block rooms":(A,blk("space"),{}),"economy, fuse":({**A,**FUSE},mode("economy"),{"house":"9000"}),
 "smart valve written":({**A,**SM,"mixing_valve_write_entity":"number.valve"},None,{}),"combi":(gm.two_tanks({**A,**SM}),None,{}),"two floors, curve by MQTT":({**A,**ECL,"two_zone_mode":"on"},None,{}),"silent and off windows":({**A,"quiet_off_windows":"12:00-13:00,18:00-19:00"},None,{}),
 "interval 15, on/off":({**A,**ON,"optimization_interval":15},None,{}),"guard, steady damp":({**A,**MG},None,{"rh":["66"]}),"guard, sensor dies":({**A,**MG},None,{"rh":["66","66","unavailable","unavailable"]}),"CONTROL guard, a shower":({**A,**MG},None,{"rh":["45","80","80","50"]}),
}
async def go(name):
    extra,state,st=H[name]; log=[]
    dt_util.freeze(NOW); hass,entry,c=make("cmd"+name,extra)
    entry.async_create_background_task=lambda h,j,name=None,**k:j.close()
    f=lambda e,v,**a:hass.states.set(e,FakeState(v,attributes=a))
    f("switch.hp","off"); f("number.dhw","50",min=30,max=65,step=1,unit_of_measurement="°C"); f("number.space","30",min=20,max=60,step=1,unit_of_measurement="°C"); f("number.valve","30",min=10,max=60,step=.5)
    f("select.mode",st.get("mode","Heating + DHW"),options=["Heating","DHW (Hot Water)","Heating + DHW"]); f("sensor.tank","44",unit_of_measurement="°C"); f("sensor.house",st.get("house","1000"),unit_of_measurement="W"); f("sensor.indoor","20.1")
    if state: state(c)
    async def solve(_h,o,i): return cm.optimize_in_process(o,i)
    async def pub(*a,**k): log.append(("mqtt",*map(str,a[1:])))
    plans=[]
    with mock.patch.object(cm,"_await_optimize",solve), mock.patch.object(mqtt,"async_publish",pub):
        for i,m in enumerate((0,20,40,75)):
            dt_util.freeze(NOW+timedelta(minutes=m)); rh=st.get("rh",["50"]); f("sensor.rh",rh[min(i,len(rh)-1)],unit_of_measurement="%")
            await c._async_update_data(); log.append(("cycle",m)); p=c._optimization_result
            plans.append(None if p is None else (p.power_schedule,p.dhw_power_schedule,p.predicted_cost)); plans.append(sorted((k,repr(v)) for k,v in c._current_action.items()))
    log+= [("call",*map(repr,x)) for x in hass.services.calls]
    h=lambda o:hashlib.sha256(repr(o).encode()).hexdigest()[:12]
    print(f"CMDS {name}: {len(hass.services.calls)} calls {sum(x[0]=='mqtt' for x in log)} mqtt, commands {h(log)}, plans and actions {h(plans)}",flush=True)
for n in (sys.argv[3:] or list(H)[PART::2]):
    try: asyncio.run(go(n))
    except Exception as e: print("CMDS",n,"ERR",type(e).__name__,str(e)[:150],flush=True)
