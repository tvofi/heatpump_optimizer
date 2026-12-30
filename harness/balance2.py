"""Heat balance of the WHOLE plant (zones, slabs, valve, buffer, hot-water tank) through the joint walk, one step per call
so every booked flow is read. cwd = tree. residual = d(stored) - (pump heat + gains + sun - losses - tap - refused + injected), kWh."""
import sys
sys.path[:0]=['tests/hastub','tests','custom_components']
import numpy as np
from dataclasses import replace
from heatpump_optimizer import thermal_model as tm
from heatpump_optimizer.valve_store import buffer_capacity, buffer_loss_kw
B={'house_thermal_mass':8.0,'heat_loss_coefficient':0.15,'dhw_enabled':True,'mixing_valve_mode':'smart_write','buffer_tank_volume':250.0,
 'dhw_tank_volume':250.0,'max_electrical_power':5.0,'dhw_setpoint':50.0,'dhw_min_temp':42.0}
HEAT=[]
_real=tm.ThermalModel._step_pump_heat
def _spy(self,*x,**k):
    q=_real(self,*x,**k); HEAT.append(q); return q
tm.ThermalModel._step_pump_heat=_spy
LEAK=float(__import__('os').environ.get('LEAK','0'))  # null of the probe: a planted kW that the books must show
def store(p,s):
    z=p.zones; from heatpump_optimizer.zone_groups import zone_temperatures
    air,slab=zone_temperatures(p,s)
    e=sum(g.thermal_mass_kwh_per_k*float(a) for g,a in zip(z,air))
    e+=sum((g.slab_mass_kwh_per_k or 0.)*float(t) for g,t in zip(z,slab) if g.emitter_kind=='slab')
    d=p.dhw_store
    return e, buffer_capacity(p)*s.buffer_tank_temperature, d.capacity_kwh_per_c*s.dhw_temperature, (p.wood_tank_thermal_mass*s.wood_tank_temperature if s.wood_tank_temperature is not None else 0.), air
def run(name,cfg,sp,dw,n=48,dt=.5,draw=True,buf=38.,out=-2.):
    p=tm.ThermalParameters.from_config({**B,**cfg}); m=tm.ThermalModel(p)
    s=tm.ThermalState(room_temperature=21.,slab_temperature=24.,upper_floor_temperature=21.,lower_floor_temperature=21.5,buffer_tank_temperature=buf,dhw_temperature=46.)
    f={k:0. for k in('space','top','below','gain','house','bufloss','dhwloss','tap','refused')}; worst=0.; first=store(p,s); E0=sum(first[:4])
    assert name.find('two floors')<0 or len(p.zones)>1,'one zone'; ua=np.array(p.zone_heat_losses[:len(p.zones)],float) if len(p.zones)>1 else np.array([p.heat_loss_coefficient]); inv=0.
    for i in range(n):
        h=(i*dt)%24; dr=m.dhw_draw_rates(np.array([h])) if draw else np.zeros(1)
        cs=m.marginal_cop(out,'space',s.buffer_tank_temperature); lev=sp+dw
        w=tm.WeatherSeries(outdoor_temps=np.array([out]),wind_speeds=np.zeros(1),precipitation=np.zeros(1),solar_radiation=np.zeros(1))
        before=store(p,s); m._step_buffer_refused=0; m._step_store_below_refused=0
        end=[]; got={}; od,oss=m.simulate_dhw_step,m.simulate_step
        def ds(*a,**k): 
            got['q']=a[1] if len(a)>1 else k['dhw_power_thermal']; return od(*a,**k)
        m.simulate_dhw_step=ds; hold=p.dhw_charge_below
        m.simulate_trajectory_with_dhw(s,np.array([sp]),np.array([dw]),w,dt_hours=dt,dhw_draw_rates=dr,step_hours=np.array([h]),end_state=end,trail=(t:=tm.WalkTrail()))
        m.simulate_dhw_step=od; e=end[0] if end else t.states[-1]
        # the joint walk reports no refusal of the uncoupled path: take it from the scalar step, which must land on the same floats
        HEAT.clear(); r=m.simulate_step(s,sp,out,0.,0.,0.,dt,level_kw=lev); srcref=m._step_buffer_refused
        q=got['q']; below=q*hold/(1-hold); bref=m._step_store_below_refused if hold else 0.
        if not hold: assert abs(r.buffer_tank_temperature-e.buffer_tank_temperature)<1e-9, (r.buffer_tank_temperature,e.buffer_tank_temperature)
        after=store(p,e); d=p.dhw_store; g=p.internal_gains
        assert HEAT, 'probe not reached'; qs=float(np.mean(HEAT))+LEAK
        # implicit house loss uses the end air; buffer loss the start tank of each substep (reported, bounded by the null row)
        loss=float((ua*(np.asarray(after[4])-out)).sum()); bl=float(buffer_loss_kw(p,s.buffer_tank_temperature)); dl=d.ua_kw_per_c*(s.dhw_temperature-d.ambient_c)
        ref=srcref+m._step_dhw_refused+bref-m._step_dhw_floor_injected
        net=qs+q+below+g-loss-bl-dl-m._step_dhw_draw_kw-ref
        res=sum(after[:4])-sum(before[:4])-net*dt; worst=max(worst,abs(res)); 
        for k,v in zip(f,(qs,q,below,g,loss,bl,dl,m._step_dhw_draw_kw,ref)): f[k]+=v*dt
        inv=max(inv,e.buffer_tank_temperature-e.dhw_temperature); s=e
    tot=sum(store(p,s)[:4])-E0-(f['space']+f['top']+f['below']+f['gain']-f['house']-f['bufloss']-f['dhwloss']-f['tap']-f['refused'])
    print(f"{name:36s} worst step {worst:8.4f} day {tot:8.4f} kWh | "+' '.join(f'{k} {v:.1f}' for k,v in f.items())+f" | end buf {s.buffer_tank_temperature:.1f} dhw {s.dhw_temperature:.1f} room {s.room_temperature:.2f} lower over top by {inv:.1f} K")
if __name__=='__main__':
    TWO={'two_zone_enabled':True,'two_zone_mode':'on','lower_floor_temp_entity':'sensor.x'}; DIR={**TWO,'topology_layout':'valve_upper_direct_slab','upper_floor_emitter':'radiators','lower_floor_emitter':'floor'}
    L={'combi_store':'layered'}; U={'combi_store':'uniform','combi_charge_below':.7}
    p=tm.ThermalParameters.from_config({**B}); print('gains',p.internal_gains,'UA',p.heat_loss_coefficient,'zones',[(z.thermal_mass_kwh_per_k,z.slab_mass_kwh_per_k,z.ua_share) for z in p.zones])
    run('null: separate, idle, no draw',{},0,0,draw=False); run('separate, all at once',{},1.2,.6)
    run('layered, idle, no draw',L,0,0,draw=False); run('layered, all at once',L,1.2,.6)
    run('uniform .7, all at once',U,1.2,.6); run('uniform .7, outlet 50',{**U,'heat_pump_max_outlet_temp':50.},1.2,.9)
    run('uniform .7, lower part full',{**U,'buffer_max_temperature':52.},2.0,.9,buf=51.)
    run('layered, 15 min steps',L,1.2,.6,n=96,dt=.25); run('uniform, 15 min steps',U,1.2,.6,n=96,dt=.25)
    run('layered, space only',L,2.5,0.); run('layered two floors',{**L,**TWO},1.2,.6); run('uniform two floors',{**U,**TWO},1.2,.6)
    run('separate two floors, direct slab',DIR,1.2,.6); run('layered two floors, direct slab',{**L,**DIR},1.2,.6); run('layered two floors, direct slab, -15',{**L,**DIR},2.5,.6,out=-15.); run('uniform two floors, direct slab',{**U,**DIR},1.2,.6)
