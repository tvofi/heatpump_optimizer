"""D2-s4-01. Metric: cop_scale after 21 days of 30 min cycles, true scale 1.0, at a gain g or zero-mean meter noise,
for a draw that answers the scale by share lam (1 heat-led, 0 power-led). Expect lam=1 -> 1/g; lam=0 -> clamp. Exact (seeded)."""
from vcommon import *
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from datetime import datetime,timedelta,timezone
def arm(a):
    lam,g,sig,extra=a
    from homeassistant.util import dt as du
    from heatpump_optimizer import coordinator as cm, thermal_model as tm, draw_range as dr
    async def inline(h,f,*x): return f(*x)
    cm._await_off_loop=inline
    c=coord(indoor_temp_entity="sensor.in",outdoor_temp_entity="sensor.out",dhw_enabled=False,heat_pump_power_entity="sensor.m",**extra)
    L=c._learned; p=c._thermal_params; r=np.random.default_rng(11); t=datetime(2026,1,5,tzinfo=timezone.utc); hit=None
    for i in range(21*48):
        out=8+3*np.sin(2*np.pi*i/48); ask=float(r.uniform(1.0,.9*p.max_electrical_power)); n=1+(r.normal(0,sig) if sig else 0)
        draw=ask*g*n*L.cop_scale**lam     # truth 1.0: heat ask = ask*scale, a heat-led pump draws ask*scale
        c._pipeline.hub.run_action({"power":ask,"dhw_power":0.0}); t+=timedelta(minutes=30); du.freeze(t)
        c._current_state=tm.ThermalState(room_temperature=21.,slab_temperature=24.,outdoor_temperature=float(out)); c._measured_power=draw
        dr.fold(c._accuracy.draw,draw,(ask,0.0),p,frozen=False,distorted=False,defrost=False); L._learn_cop(c._accuracy.draw)
        if hit is None and not .8<L.cop_scale<1.25: hit=round((i+1)/48,1)
    return a,round(L.cop_scale,3),L.cop_samples,hit,dr.ask_evidence(c._accuracy.draw),tm.probe_install(c._cfg if hasattr(c,"_cfg") else L._ports.config()).plan_writes_power()
A=[(1,.98,0,{}),(1,1.05,0,{}),(0,1.0,0,{}),(0,.98,0,{}),(0,.99,0,{}),(0,1.02,0,{}),(0,1.05,0,{}),(.5,.95,0,{}),(.9,.95,0,{}),(0,1.0,.05,{}),(1,1.0,.05,{}),
 (0,.98,0,{"compressor_freq_entity":"number.hz","freq_control_mode":"control"})]
if __name__=="__main__":
    with ProcessPoolExecutor(3) as ex:
        for a,s,n,h,e,w in ex.map(arm,A): result(f"lam{a[0]}.gain{a[1]}.noise{a[2]}{'.freq' if a[3] else ''}",s,f"cop_scale samples={n} days_to_25pct={h} evidence={e} plan_writes_power={w}")
    close()
