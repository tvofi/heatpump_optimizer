"""D17-s2-01: the loop-return sensor of a lower floor heated by radiators is written to the wrong store, or to none.

Documented (strings.json config.step.user_sensors.data_description.floor_return_temp_entity): "on a lower floor heated by radiators,
in the radiator loop ... It gauges how much heat that loop is holding."
Metric: the 24 h space heating planned (kWh) and the state's upper-floor slab temperature with the lower radiator loop reading X C,
against the same house without the sensor. Keyed on the solved plan's published total_energy_kwh and the coordinator's state.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2/loop_return.py     (~30 s)
Expected (exact to 0.05): two_zone_38C_kwh=0.0 against two_zone_no_sensor_kwh=16.54; one_zone_spread_kwh=0.0
Hooked: heatpump_optimizer.emitters:read_fields via thermal_model:ThermalModel.update_slab_from_return_temp.
Perturbation: --fix makes read_fields return no upper-floor slab when the lower floor is radiators; two_zone_38C_kwh must go UP to the
no-sensor value. Null control: the mirrored house (floor heating below, radiators above) keeps the 12 K guard and its own slab.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 4 vCPU.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
if "--fix" in sys.argv: os.environ["D17_FIX"]="1"  # the pool starts fresh interpreters
FIX=os.environ.get("D17_FIX")=="1"; sys.argv=sys.argv[:1]
from flow_cells import *
from heatpump_optimizer import emitters as EM,thermal_model as TM
if FIX:
    real=EM.read_fields
    def lower_only(p):
        lower=[s for s in EM.slabs(p) if s.zone==len(EM.floor_slabs(p))-1]
        return real(p) if lower else ()
    for m in list(sys.modules.values()):
        if getattr(m,"read_fields",None) is real: m.read_fields=lower_only
def go(a):
    lo,upf,two,x=a; h=new()
    if x is not None: h.set("sensor.fr",x,**TC)
    e=setup(h,"quick",user_sensors={"floor_return_temp_entity":"sensor.fr"} if x is not None else {},quick_setup={"lower_floor_emitter":lo,"upper_floor_emitter":upf,"two_zone":two})
    c=coord(h,e); cycle(h,c); d=cycle(h,c,THU+timedelta(minutes=30)); s=c._current_state
    lows=[v for v in d["horizon"]["lower"] or [] if v is not None]
    return a,E(d),s.upper_slab_temperature,s.slab_temperature,d["reading_ok"]["slab_temperature"],(round(min(lows),2) if lows else None),round(d["battery"]["stored_energy_kwh"],1),(d["problem_inputs"],d["battery"]["measured_components"])
if __name__=="__main__":
    X=(None,21,25,30,34,38,45)
    J=[("radiators","floor",True,x) for x in X]+[("radiators","radiators",False,x) for x in X]+[("floor","radiators",True,x) for x in (None,38)]
    with Pool(4) as p: O=p.map(go,J,chunksize=1)
    for o in O: print("ARM lower=%s upper=%s two_zone=%s reading=%s | planned %.2f kWh upper_slab %s slab %.2f slab_reading_ok %s lower_min %s stored %s problems %s"%(*o[0],o[1],o[2],o[3],*o[4:]))
    g={o[0]:o for o in O}; R=("radiators","floor",True); N=("radiators","radiators",False); M=("floor","radiators",True)
    print("RESULT two_zone_no_sensor_kwh=%.2f kWh"%g[(*R,None)][1]); print("RESULT two_zone_38C_kwh=%.2f kWh"%g[(*R,38)][1]); print("RESULT two_zone_38C_upper_slab=%.2f degC"%(g[(*R,38)][2] or float("nan")))
    v=[g[(*N,x)][1] for x in X]; print("RESULT one_zone_spread_kwh=%.3f kWh"%(max(v)-min(v))); print("RESULT null_mirrored_no_sensor_kwh=%.2f kWh"%g[(*M,None)][1]); print("RESULT null_mirrored_38C_kwh=%.2f kWh"%g[(*M,38)][1]); footer()
