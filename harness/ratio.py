"""Estimate sweep, this reviewer's: what the block's bounds and the hour of margin catch. Run from a tree root."""
import itertools,sys; sys.path[:0]=["tests/hastub","custom_components","tests"]
from heatpump_optimizer import away
from heatpump_optimizer.dhw_charges import run_levels
from heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState,dhw_charge_kw,store_step
U={"one_store":True,"dhw_effectiveness":.85,"dhw_charge_below":.7}
def mk(l,kw,**k): return ThermalModel(ThermalParameters(dhw_enabled=True,dhw_tank_volume=l,dhw_min_temp=45.,max_electrical_power=kw,**k))
def step(m,out,kw,t0=22.):
    p=m.params;t,h=t0,0.;need=p.dhw_store.store_temp_for_tap(p.dhw_min_temp)
    while t<need and h<40: t,h=store_step(p.dhw_store,t,dhw_charge_kw(m,t,kw,out),0.,20.,.05)[0],h+.05
    return h
rows=[(n,o,m) for n,m in {"separate":mk(200.,2.),"uniform":mk(200.,2.,**U),"limited":mk(200.,2.,**U,pump_max_outlet_c=60.,charge_offset_dhw_k=8.),"tit":mk(200.,2.,one_store=True,dhw_effectiveness=.85),"long":mk(300.,2.,**U)}.items() for o in(15.,-10.)]
rat=[]
for n,o,m in rows:
    e=away.tank_recovery_hours(m,ThermalState(dhw_temperature=22.,outdoor_temperature=o)); r=step(m,o,run_levels(2.,m.params.min_electrical_power,False,None,None)[0]); rat.append(e/r); print(n,o,round(e,2),round(r,2),"ratio %.3f"%(e/r))
lo,hi=min(rat),max(rat); print("ratio %.3f..%.3f"%(lo,hi))
print("a wrong factor on nameplate f passes the rows' two bounds while 1<=ratio*0.8/f<=1.35:")
print("  f from %.3f to %.3f (35%%), from %.3f (40%%)"%(.8*hi/1.35,.8*lo,.8*hi/1.4))
