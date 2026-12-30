"""Closed loop: hourly replanning, the product's space-pump rule every quarter, the probe cooling while the pump stands.
The plant's valve is on the model's own curve, so the right shift is always 0. Usage: loop_shift.py <repo> <outdoor> <product|zero>"""
import sys; R,OUT_,ARM=sys.argv[1:4]; sys.argv=[sys.argv[0],R,"1",OUT_]
exec(open(__file__.replace("loop_shift","solve_shift")).read().split("curve=ThermalModel")[0])
import math, types
from datetime import timedelta
from custom_components.heatpump_optimizer import pump_schedule as P
from custom_components.heatpump_optimizer.thermal_model import WeatherSeries
H=54; E0=None; T0=datetime(2026,1,15,tzinfo=timezone.utc); g=np.arange((H+25)*4)/4
PR=1.0+0.6*np.sin(2*np.pi*(g-10)/24); OT=OUT+2*np.sin(2*np.pi*(g-9)/24); z=np.zeros
m=ThermalModel(copy.deepcopy(p)); s=st(); heat=lambda x: p.room_thermal_mass*x.room_temperature+p.slab_thermal_mass*x.slab_temperature+p.buffer_tank_thermal_mass*x.buffer_tank_temperature; E0=heat(s); probe=min(s.buffer_tank_temperature,m.flow_target_for_indoor(p.mixing_valve_target or p.comfort_ceiling,float(OT[0]))); sh=V.ValveCurveShift(); on=True; log=[]; energy=cost=0.; low=0; res=None; shift=0.; neg=0; offq=0
class Rd:
    def read(self,k):
        v={K.CONF_VALVE_OUTLET_TEMP_ENTITY:probe,K.CONF_BUFFER_TANK_TEMP_ENTITY:s.buffer_tank_temperature,K.CONF_INDOOR_TEMP_ENTITY:s.room_temperature}.get(k)
        return types.SimpleNamespace(ok=v is not None,ok_value=v,problem=None if v is not None else "not_configured")
for q in range(H*4):
    now=T0+timedelta(minutes=15*q); s.outdoor_temperature=float(OT[q])
    if q%4==0:
        shift=V.observe_valve_shift(sh,Rd(),ThermalModel(copy.deepcopy(p)),s,q/4) if ARM=="product" else 0.
        neg+=shift<-1
        mm=ThermalModel(replace(copy.deepcopy(p),valve_curve_shift_k=shift)); o=O.HeatPumpOptimizer(mm,O.OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.,min_temp=20.,max_temp=23.))
        f=O.ForecastSeries(prices=PR[q:q+N],outdoor_temps=OT[q:q+N],wind_speeds=z(N),precipitation=z(N),solar_radiation=z(N))
        res=o.optimize(inputs=O.SolveInputs(state=copy.deepcopy(s),forecast=f,start_time=now)); q0=q
    pw=float(res.power_schedule[q-q0])
    on,_=P.space_pump_follows(res,{"heat_pump_on":pw>0.05},now,.25,[(s.room_temperature,20.)],float(OT[q])); offq+=not on
    t=m.simulate_trajectory(s,np.array([pw]),WeatherSeries(outdoor_temps=OT[q:q+1],wind_speeds=z(1),precipitation=z(1),solar_radiation=z(1),space_flow=np.array([1. if on else 0.])),dt_hours=.25)
    s=replace(s,room_temperature=float(t.room[-1]),slab_temperature=float(t.slab[-1]),buffer_tank_temperature=float(t.buffer[-1]))
    flow=min(s.buffer_tank_temperature,m.flow_target_for_indoor(p.mixing_valve_target or p.comfort_ceiling,float(OT[q])))
    probe=flow if on else 21.+(probe-21.)*math.exp(-.25/.5)
    energy+=pw/4; cost+=pw/4*PR[q]; low+=(s.room_temperature<19.95)/4; log.append(s.room_temperature)
    if q%24==23: print(f"  h{(q+1)//4:3d} room {s.room_temperature:.2f} tank {s.buffer_tank_temperature:.1f} probe {probe:.1f} shift {shift:+.1f} pump {'on' if on else 'off'}",flush=True)
print(f"{ARM:8s} outdoor {OUT}: {H} h, {energy:.1f} kWh, cost {cost:.2f}, stored heat change {heat(s)-E0:+.1f} kWh, coldest {min(log):.2f}, h under 20: {low:.2f}, plans made with shift under -1 K: {neg}/{H}, pump off {offq/4:.1f} h",flush=True)
