import sys,asyncio,logging,inspect,contextlib,json
sys.path.insert(0,'tests')
logging.disable(logging.CRITICAL)
from harness import FakeHass,FakeEntry,FakeState
from homeassistant.helpers import storage
from homeassistant.util import dt as dt_util
import custom_components.heatpump_optimizer.coordinator as co
import custom_components.heatpump_optimizer.pump_arbiter as pa
from custom_components.heatpump_optimizer import off_restore
SP="number.flow_sp"; MODE="select.mode"; FLAG="binary_sensor.hp_night_mode_frequency_reduction_active"
NK="number.hp_night_mode_start_minute"
CFG={"price_source":"entity","price_entity":"sensor.prices","weather_entity":"weather.home",
     "space_setpoint_entity":SP,"space_setpoint_unit":"flow","heat_pump_mode_entity":MODE,"heat_pump_capacity_limited_entity":FLAG}
NSLOT=[s for s in pa._NIGHT_SLOTS if pa._slot_entity(CFG,s)==NK][0]
ORIG=inspect.getsource(pa._write); FN=pa._write; WRITING=off_restore.writing
ARMS={"in":[],
 "no_grid":[(" if entity and value is not None and slot in _NIGHT_KEYS else value"," if False else value")],
 "grid_every_slot":[("value is not None and slot in _NIGHT_KEYS else","value is not None and slot not in ('mode',) else")],
 "release_counts_as_landed":[("return not release","return True")],
 "no_unavailable_gate":[("if not delivers_to(state):","if False:")],
 "no_same_value_skip":[(" or (recorded and not _differs(slot, recorded[0], value))","")],
 "always_ROW_fence":[('CONSUMER if slot == "space_setpoint" else ROW',"ROW")],
 "no_fence":[]}
def install(arm):
    src=ORIG
    for old,new in ARMS[arm]:
        assert src.count(old)==1,(arm,old); src=src.replace(old,new)
    pa._write=FN
    if ARMS[arm]: exec(src,pa.__dict__)
    if arm=="no_fence":
        @contextlib.asynccontextmanager
        async def nofence(*a): yield
        off_restore.writing=nofence
    else: off_restore.writing=WRITING
def setup(sp="30",night="0",mode="heat_dhw",step=1):
    storage._reset_store_disk()
    hass=FakeHass()
    hass.states.set(SP,FakeState(sp,attributes={"unit_of_measurement":"°C","step":1,"min":20,"max":60}))
    hass.states.set(NK,FakeState(night,attributes={"step":step,"min":0,"max":59}))
    hass.states.set(MODE,FakeState(mode,attributes={"options":["heat","heat_dhw","dhw"]}))
    c=co.HeatPumpOptimizerCoordinator(hass,FakeEntry(data=CFG))
    return hass,c
async def case(slot,value,release=False,record=None,**kw):
    hass,c=setup(**kw); now=dt_util.now()
    if record is not None: pa.state_for(c).written[slot]=(record,now)
    try: ret=await pa._write(c,c.arbiter_inputs(),slot,value,now,release=release)
    except Exception as e: ret=f"{type(e).__name__}: {e}"
    sent=[d.get("value",d.get("option",d.get("temperature"))) for _,_,d in hass.services.calls]
    rec=pa.state_for(c).written.get(slot)
    return f"ret={ret} sent={sent} record={rec[0] if rec else None}"
async def overtake():
    hass,c=setup(); landed=[]; gate=asyncio.Event(); started=asyncio.Event()
    async def set_value(call):
        v=call.data["value"]
        if v==40: started.set(); await gate.wait()
        landed.append(v)
        hass.states.set(SP,FakeState(str(v),attributes={"unit_of_measurement":"°C","step":1,"min":20,"max":60}))
    hass.services.async_register("number","set_value",set_value)
    now=dt_util.now()
    await pa._write(c,c.arbiter_inputs(),"space_setpoint",35.0,now)
    w=asyncio.create_task(pa._write(c,c.arbiter_inputs(),"space_setpoint",40.0,now))
    await asyncio.wait_for(started.wait(),2)
    r=asyncio.create_task(off_restore.async_restore(hass,c.entry,c._ctx._config,"off",only={pa.CONSUMER:True}))
    for _ in range(50): await asyncio.sleep(0)
    gate.set(); await w; n=await r
    return f"landed order={landed} final={hass.states.get(SP).state} restores={n}"
CASES=[("NULL mode write, available",dict(slot="mode",value="heat")),
 ("night min 15, step 1",dict(slot=NSLOT,value=15)),
 ("night min 15, step 10",dict(slot=NSLOT,value=15,step=10)),
 ("space 35.4 (step 1)",dict(slot="space_setpoint",value=35.4)),
 ("same value as record",dict(slot=NSLOT,value=15,record=15)),
 ("value None",dict(slot=NSLOT,value=None)),
 ("unavailable, step",dict(slot=NSLOT,value=15,night="unavailable")),
 ("unavailable, release",dict(slot=NSLOT,value=15,night="unavailable",release=True)),
 ("unknown state, release",dict(slot=NSLOT,value=15,night="unknown",release=True))]
async def main():
    base={}
    for arm in ARMS:
        install(arm); out={}
        for n,kw in CASES: out[n]=await case(**kw)
        out["restore during in-flight space write"]=await overtake()
        if arm=="in":
            base=out; print("== in"); [print(f"  {n:40s}{v}") for n,v in out.items()]
        else:
            d={n:v for n,v in out.items() if v!=base[n]}
            print(f"== {arm}: {len(d)} differ; null equal={out[CASES[0][0]]==base[CASES[0][0]]}")
            [print(f"  {n:40s}{v}") for n,v in d.items()]
asyncio.run(main())
