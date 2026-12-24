"""The booked reference of grouped houses over a day at constant weather: energy, and stored heat it gains."""
import sys; sys.path.insert(0,".."); from groups import *
from heatpump_optimizer.thermal_model import WeatherSeries
n=96
def two(eq=True,warm=21.0,cool=21.0,share=(0.6,0.4)):
    return [G("a","a",thermal_mass_kwh_per_k=4.0,adjacency=(("b",0.2),),comfort_day_c=warm,comfort_night_c=warm,emitter_share=share[0]),
            G("b","b",thermal_mass_kwh_per_k=4.0,comfort_day_c=cool,comfort_night_c=cool,emitter_share=share[1],emitter_kind="slab",slab_mass_kwh_per_k=8.0,slab_transfer_kw_per_k=0.8)]
def ref(tag,gs,mode,out,cap=None,two_zone=False):
    st={**house(dhw=False,two_zone=two_zone,**({} if mode=="none" else {"mixing_valve_mode":mode,"buffer_tank_volume":500.0}))}
    if gs: st["zone_groups"]=serialize_zone_groups(gs)
    p=ThermalParameters.from_config(st); p.dhw_enabled=False
    if cap: p.pump_max_outlet_c=cap
    o=O.HeatPumpOptimizer(ThermalModel(p),O.OptimizationConfig.from_mapping(st))
    w=WeatherSeries(outdoor_temps=np.full(n,out),wind_speeds=np.full(n,2.0),precipitation=np.zeros(n),solar_radiation=np.zeros(n))
    s=ThermalState(outdoor_temperature=out)
    t0=o.target if gs else 21.0
    row=[]
    for f in (O._level_held_state,O._thermostat_held_state):
        h=f(o.model,s,w,t0)
        b,e=o._compute_baseline_power(w,s,0.25,None,start=h)
        row.append(f"{b.sum()/4:.2f} kWh drift {o._stored_thermal_energy(e)-o._stored_thermal_energy(h):+.2f}")
    air=[round(x,2) for x in (h.zone_temperatures or (h.upper_floor_temperature,h.lower_floor_temperature))]
    print(f"{tag} {mode} {out} cap {cap}: level {row[0]} | settled {row[1]} air {air}",flush=True)
for mode in ("none","smart_write"):
    for out in (-18.0,-5.0,7.0):
        ref("two floors",None,mode,out,two_zone=True)
        ref("2 groups",two(),mode,out); ref("2 groups 22/18",two(warm=22.0,cool=18.0),mode,out)
        ref("4 groups",groups(4),mode,out)
    ref("one group",groups(1),mode,-5.0); ref("one without emitter",two(share=(1.0,0.0)),mode,-5.0)
    ref("2 groups, outlet 40",two(),mode,-18.0,40.0)
