"""Flat-price readings behind ADR-R12-052, on a checkout of #4871 (da424242e6).

    PYTHONPATH= python3 tank_pricing.py <checkout> grid   18 fixed tank charges, priced three ways
    PYTHONPATH= python3 tank_pricing.py <checkout> two    the two-floor house, shipped and steady held state
"""
import sys, os, numpy as np
from unittest import mock
R=os.path.abspath(sys.argv[1]); sys.path[:0]=[R+'/tests/hastub',R+'/tests',R+'/custom_components']
import physics_metamorphic as pm
tm, om = pm.tm_mod, pm.opt_mod
def grid():
    print("outdoor steps  tank            paid   net at flat price: cap      end      span   (settlement)")
    for out_c in (-10.,0.,7.):
        for k in (1,2,4):
            for frac in (.6,1.):
                opt,inp=pm._flat_case(False,"smart_read",out_c,1.5,carnot=True)
                m,p,st=opt.model,opt.model.params,inp.state; pr,out=inp.forecast.prices,inp.forecast.outdoor_temps
                n,dt=len(pr),opt.config.dt_hours
                hold=np.full(n,(p.heat_loss_coefficient*(21-out_c)-p.internal_gains)/m.compute_cop(out_c))
                ch=hold.copy(); ch[-k:]=np.maximum(hold[-k:],frac*p.max_electrical_power)
                rs=[m.simulate_trajectory(st,x,tm.WeatherSeries(outdoor_temps=out),dt_hours=dt) for x in (hold,ch)]
                en=[tm.ThermalState(room_temperature=r[0][-1],slab_temperature=r[1][-1],outdoor_temperature=out_c,buffer_tank_temperature=r[4][-1]) for r in rs]
                paid=1.5*float(np.sum(ch-hold))*dt; a,b=(e.buffer_tank_temperature for e in en)
                caps=opt._settlement_caps(out)
                f=lambda: -paid-opt._deferred_energy_cost(en[0],en[1],pr,out,caps=caps)
                real=m.marginal_cop; t=a+(np.arange(64)+.5)*(b-a)/64
                sp=1/np.mean([1/real(out_c,"buffer",store_temp=float(x)) for x in t]); ec=real(out_c,"buffer",store_temp=b)
                r=[f()]
                for c in (ec,sp):
                    with mock.patch.object(m,"marginal_cop",return_value=c): r.append(f())
                print("%6.0f %4d %3.1f %6.2f->%5.2f %7.3f %25.3f %8.3f %8.3f"%(out_c,k,frac,a,b,paid,*r))
def two():
    real=om._thermostat_held_state
    base=pm._flat_solve(True,"none",0.0,1.5)
    opt,inp=pm._flat_case(True,"none",0.0,1.5); s0=inp.state
    def held(model,state,weather,target,**k): 
        from dataclasses import replace
        return replace(s0)
    with mock.patch.object(om,"_thermostat_held_state",held): r=pm._flat_solve(True,"none",0.0,1.5)
    for n,x in (("as shipped",base),("held state = the plant's own steady state",r)):
        print("%-45s sav %.4f base %.4f plan %.4f def %.4f"%(n,x.predicted_savings,x.baseline_cost,x.predicted_cost,x.deferred_energy_cost))
grid() if sys.argv[2]=="grid" else two()
