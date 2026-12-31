"""D2-s4-03/74. Metric: learned corrections still in force after the real async_load with one sensor key re-pointed; and how
many samples each needs to forget half of a wrong value. Exact."""
from vcommon import *
import math
from heatpump_optimizer import const as k, thermal_learning as tl, emitter_learning as el, fabric_learning as fl
KEYS=["INDOOR_TEMP","OUTDOOR_TEMP","BUFFER_TANK_TEMP","VALVE_OUTLET_TEMP","HOUSE_SUPPLY_TEMP","HEAT_PUMP_SUPPLY_TEMP","HEAT_PUMP_RETURN_TEMP","FLOW_METER","HOUSE_FLOW_METER","POWER","THERMAL_POWER","SOLAR_RADIATION"]
CFG={getattr(k,f"CONF_{x}_ENTITY"):f"sensor.{x.lower()}" for x in KEYS}; CFG.update({"mixing_valve_mode":"manual","buffer_tank_volume":500.0,"dhw_enabled":False,k.CONF_SOLAR_APERTURE_LEARNING_ENABLED:True})
c=coord(**CFG); L=c._learned; p=c._thermal_params
n=len(el.zone_specs(p)); lr=L.emitter_learner
h=0.; tank=50.; specs=el.zone_specs(p); slab=[23.]*n
for i in range(40*48):                 # own plant: probe honest, emitters truly 1.5x nameplate
    out=39+3*math.sin(2*math.pi*h/24); kw=0
    for j,s in enumerate(specs):
        u=el._zone_unit_draw(s,out,21.,slab[j] if s.has_slab else None,1.5); kw+=u[0]
        if s.has_slab: slab[j]+=(u[1]-s.slab_transfer_kw_per_k*(slab[j]-21))*.5/s.slab_mass_kwh_per_k
    q=7. if (i%6<3 and tank<56) or tank<44 else 0.
    m=el.make_sample(p,h,tank_c=tank,outlet_c=out,rooms_c=(21.,)*n,outdoor_c=0.,pump_heat_kw=q,pump_on=q>0,has_heat_meter=True,has_outlet=True,room_frozen=True)
    lr.observe(p,m); tank+=(q-kw-m.tank_loss_kw)*.5/m.tank_capacity_kwh_per_k; h+=.5
result("taught.emitter",round(float(lr.scales[0]),3),f"count={lr.count}")
L.cop_scale,L.cop_samples=1.3,300; L.capacity_envelope[0]=[6.,9]; L.flow_bias.bias_k,L.flow_bias.samples=2.,50
L.solar_aperture.update(n=80.,scale=1.6,mx=1.,my=.1,var=.3); L.house_heat_loss_scale,L.house_heat_loss_samples=1.4,300
pay=L.payload()
def after(cfg):
    d=coord(**cfg); M=d._learned
    async def load(): return pay
    async def no(*a,**kw): return None
    M.store.async_load=load; M.async_save=no; asyncio.run(M.async_load()); q=d._thermal_params
    return {"house":abs(M.house_heat_loss_scale-1.4)<1e-6,"cop_scale":abs(M.cop_scale-1.3)<1e-6,"capacity":bool(M.capacity_envelope),"flow_bias":M.flow_bias.samples>0,"aperture":abs(M.solar_aperture["scale"]-1.6)<1e-6,"emitter":bool(q.emitter_output) and abs(q.emitter_output[0][1]-1)>.05}
READ={"INDOOR_TEMP":["house","aperture","emitter"],"OUTDOOR_TEMP":["house","cop_scale","capacity","flow_bias","aperture","emitter"],"BUFFER_TANK_TEMP":["emitter"],"VALVE_OUTLET_TEMP":["emitter"],"HOUSE_SUPPLY_TEMP":[],
"HEAT_PUMP_SUPPLY_TEMP":["cop_scale","capacity","flow_bias"],"HEAT_PUMP_RETURN_TEMP":["cop_scale","capacity"],"FLOW_METER":["cop_scale","capacity"],"HOUSE_FLOW_METER":[],"POWER":["cop_scale","capacity"],"THERMAL_POWER":["cop_scale","capacity","emitter"],"SOLAR_RADIATION":["aperture"]}
result("control.unchanged",[a for a,v in after(CFG).items() if v]); tot=0
for x in KEYS:
    v=after({**CFG,getattr(k,f"CONF_{x}_ENTITY"):"sensor.other"}); kept=[a for a in READ[x] if v[a]]; tot+=len(kept)
    result(f"swap.{x}",kept,f"kept of {READ[x]}")
result("swap.stale_total",tot,f"of {sum(map(len,READ.values()))} learner-by-sensor pairs")
result("half_forget.cop_scale",round(math.log(.5)/math.log(1-tl.COP_LEARNING_ALPHA)),"samples"); result("half_forget.emitter",el.HALF_LIFE_H/24,"days")
from heatpump_optimizer import coordinator as co
print("  table omits emitter:",not any("emitter_output" in v for v in fl.SENSOR_LEARNERS.values()))
close()
