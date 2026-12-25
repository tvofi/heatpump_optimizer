import sys,json,asyncio,logging,dataclasses
sys.path.insert(0,'tests')
logging.disable(logging.CRITICAL)
from harness import FakeHass,FakeEntry
from homeassistant.helpers import storage
import custom_components.heatpump_optimizer.coordinator as co
import custom_components.heatpump_optimizer.fabric_learning as fl
import custom_components.heatpump_optimizer.dhw_learning as dl
from custom_components.heatpump_optimizer import cop_law
KEYS=["indoor_temp_entity","lower_floor_temp_entity","outdoor_temp_entity","heat_pump_supply_temp_entity","buffer_tank_temp_entity","dhw_temp_entity","wood_tank_top_entity","wood_tank_bottom_entity"]
BASE={"tibber_token":"x","weather_entity":"weather.home","ecl110_displace_set_topic":"a/b","power_entity_unrelated":"sensor.u",**{k:"sensor."+k for k in KEYS}}
REAL=fl.sensor_changed
async def boot(cfg):
    c=co.HeatPumpOptimizerCoordinator(FakeHass(),FakeEntry(data=cfg))
    for f in (c._dhw_learner.async_load_profile,c._dhw_learner.async_load_draws,c._async_load_thermal_learning,c._async_load_accuracy): await f()
    return c
def view(c):
    p=c._ctx._thermal_params
    v={f"param.{f.name}":getattr(p,f.name) for f in dataclasses.fields(p)}
    v.update({"house_scale/n":(c._house_heat_loss_scale,c._house_heat_loss_samples),"lower_ratio/n":tuple(c._splits[co.LOWER]),
     "cop_scale/n":(c._cop_scale,c._cop_samples),"cop_baseline":dict(c._cop_baseline),"capacity_envelope":dict(c._capacity_envelope),
     "vent_cusum.stat":c._vent_cusum.stat,"solar_aperture":(c._solar_aperture["scale"],c._solar_aperture["n"]),
     "internal_gains":None if c._internal_gains_profile is None else c._internal_gains_profile[0],
     "curve.bias":c._curve_learner.bias,"flow_bias":c._flow_bias.as_dict(),"buffer_rate":c._buffer_cooling_rate,
     "defrost":c._defrost.as_dict().get("factors"),"dhw.rate/n":(c._dhw_learner.standby.rate,c._dhw_learner.standby.samples),
     "dhw.profile7":c._dhw_learner.hourly_profile[7],"dhw.draws":c._dhw_learner.draw_stats.as_dict()})
    return {k:repr(sorted(x.items(),key=repr) if isinstance(x,dict) else x) for k,x in v.items()}
async def seed():
    storage._reset_store_disk()
    c=await boot(BASE)
    fresh=view(c)
    t=c._thermal_learning_payload()
    t.update({"house_heat_loss_scale":1.3,"house_heat_loss_samples":50,"lower_floor_loss_ratio":1.4,"lower_floor_loss_samples":30,
      "cop_scale":1.15,"cop_samples":40,"buffer_cooling_rate":0.33,"buffer_cooling_samples":20,
      "capacity_envelope":{"-5":[6.0,9]},"vent_cusum":{"stat":1.0,"tripped":False,"evidence":[]},
      "solar_aperture":{"n":200,"mx":1.0,"my":1.0,"cov":1.0,"var":1.0,"scale":1.3},"internal_gains_profile":[0.4]*24,
      "curve_learner":{"bias":-1.5,"comfortable_days":3,"resets":0},
      "flow_bias":{"bias_k":3.0,"samples":40,"charge_space":[4.0,4.0],"charge_dhw":[5.0,5.0],"coupling":[0.5,0.5]},
      cop_law.BASELINE_STORE_KEY if hasattr(cop_law,"BASELINE_STORE_KEY") else co._COP_BASELINE_KEY:{"2":[3.5,12]}})
    from custom_components.heatpump_optimizer.defrost import DefrostDerate
    d=DefrostDerate().as_dict(); d["factors"][0][0]=0.8; d["counts"][0][0]=50
    a={"defrost":d,"learner_entities":fl.learner_entities(BASE)}
    prof=[1.0]*24; prof[7]=2.0; 
    prof=c._dhw_learner.normalize_profile(prof)
    docs={c._thermal_learning_store:t,c._accuracy_store:a,
      c._dhw_learner.profile_store:{"hourly_profile":prof,"cooling_rate":0.9,"cooling_samples":15,"tank_entity":BASE["dhw_temp_entity"]},
      c._dhw_learner.draws_store:{**c._dhw_learner.draw_stats.as_dict(),"tank_entity":BASE["dhw_temp_entity"]}}
    disk={}
    for s,doc in docs.items():
        disk[s._store_key]=(json.dumps(doc),s._major)
    return disk,fresh
def restore(disk):
    storage._reset_store_disk()
    for k,(d,v) in disk.items(): storage._DISK[k]=d; storage._VERSIONS[k]=v
async def main():
    disk,fresh=await seed()
    restore(disk); learned=view(await boot(BASE))
    moved=sorted(k for k in learned if learned[k]!=fresh[k])
    print("learned quantities that differ from a fresh install (same config):")
    for k in moved: print(f"   {k}: fresh={fresh[k][:70]} learned={learned[k][:110]}")
    cases=[("NULL nothing changed",{}),("NULL unrelated key",{"power_entity_unrelated":"sensor.v"})]+[(k,{k:"sensor.new_"+k}) for k in KEYS]+[("outdoor removed",{"outdoor_temp_entity":""})]
    for name,ch in cases:
        cfg=dict(BASE,**ch); out={}
        for arm in ("in","out"):
            fl.sensor_changed=dl.sensor_changed=REAL if arm=="in" else (lambda was,now:False)
            restore(disk); out[arm]=view(await boot(cfg))
        diff=[k for k in out["in"] if out["in"][k]!=out["out"][k]]
        print(f"== {name}: in!=out on {len(diff)} quantities")
        for k in diff: print(f"   {k}: kept(out)={out['out'][k][:90]} -> in={out['in'][k][:90]}")
asyncio.run(main())
