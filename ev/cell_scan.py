"""both ceiling prices on 1a9285d3; monkeypatch only. prints objective, hot-water breach cost, peak room, min tank"""
import sys,time
sys.path[:0]=["tests","tests/hastub","custom_components"]
import numpy as np
from datetime import datetime
import importlib.util as iu, pathlib
_t=pathlib.Path('tests/plant_cells_1a92.py').resolve()
_src=open('ev/cell_plants.py').read()
_m=type(sys)('pc92'); _m.__file__=str(_t); exec(compile(_src,str(_t),'exec'),_m.__dict__)
cell_plant,cell_state=_m.cell_plant,_m.cell_state
from profiles import solve_inputs
from heatpump_optimizer import thermal_model as tm, optimizer as O
from heatpump_optimizer.batchmath import row_sums
real=O.HeatPumpOptimizer._comfort_terms_batch
def firm(self,rt,ut,lt,tgt,lo,hi,band):
    p,c=real(self,rt,ut,lt,tgt,lo,hi,band)
    assert not self.model.params.two_zone_enabled
    over=np.maximum(0,rt[:,1:]-hi)
    return p+self.config.comfort_weight*(row_sums(over**2)*5.0+row_sums(over)*O._COMFORT_FLOOR_L1),c
def solve(price,mx,hl,vol,outlet,cheap,dear,out):
    O.HeatPumpOptimizer._comfort_terms_batch=price
    p=cell_plant("pump outlet 55 C, combi",buffer_tank_volume=vol,buffer_max_temp=70.0,pump_max_outlet_c=outlet,heat_loss_coefficient=hl)
    n=48
    o=O.HeatPumpOptimizer(tm.ThermalModel(p),O.OptimizationConfig(horizon_hours=12,time_step_minutes=15,target_temp=21.0,min_temp=min(20.7,20.0 if mx>=22 else 20.7),max_temp=mx))
    r=o.optimize(inputs=solve_inputs(initial_state=cell_state(50.0,None),prices=np.where(np.arange(n)<16,cheap,dear),outdoor_temps=np.full(n,out),wind_speeds=np.zeros(n),precipitation=np.zeros(n),solar_radiation=np.zeros(n),start_time=datetime(2026,1,15)))
    return r
cells=[(mx,.2,300.,None,.1,6.,0.) for mx in (21.1,21.2,21.3,21.4,21.5)]
cells+=[(mx,.2,300.,55.,.1,6.,0.) for mx in (21.1,21.3,21.5)]
cells+=[(21.3,.2,300.,None,.5,1.5,0.),(21.5,.2,300.,None,.5,1.5,0.),(23.,.2,300.,None,.5,1.5,0.),(23.,.2,300.,None,.1,6.,0.)]
for c in cells:
    for nm,f in (("own",real),):
        t=time.time(); r=solve(f,*c)
        room=np.asarray(r.room_temp_trajectory); bt=np.asarray(r.buffer_temp_trajectory)
        print(c,nm,"obj %.3f breach %.3f room %.3f tank %.2f..%.2f %.1fs"%(r.objective_value,r.dhw_breach_cost,room.max(),bt.min(),bt.max(),time.time()-t),flush=True)
