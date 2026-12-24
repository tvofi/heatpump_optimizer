import os,sys
os.environ["OMP_NUM_THREADS"]=os.environ["OPENBLAS_NUM_THREADS"]="1"
root=sys.argv[1]; os.chdir(root); sys.path[:0]=[root+"/tests/hastub",root+"/tests",root]
import golden,inspect,dataclasses,importlib,numpy as np
O=sys.modules[golden.HeatPumpOptimizer.__module__]; pk=O.__name__.rsplit('.',1)[0]
A=importlib.import_module(pk+'.approach'); 
if len(sys.argv)<3:
    print([n for n in dir(A) if not n.startswith('_')]); print(open(A.__file__).read()[:200])
    print(inspect.signature(O.runs.received)); print(inspect.getsource(O.runs.received)[:1800]); sys.exit()
SP=dict(golden.SCENARIOS['shoulder'],dhw=False); R=O.runs; print(inspect.signature(R.Approach))
b=golden.make(**SP); o=b["optimizer"]
ap=R.Approach(**{k:v for k,v in dict(entry=np.full(8,3.0),ramp=np.zeros(0),age_h=0.0,bin_h=0.25).items() if k in inspect.signature(R.Approach).parameters})
inp=golden.solve_inputs(initial_state=b["state"],prices=b["prices"],outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=golden.START)
got={}
real=O.HeatPumpOptimizer._replay_end_state
for how in("shipped","received"):
    def rp(self,s,p,w,dt,valve_targets=None): return real(self,s,p if how=="shipped" else O._shipped_and_received(self,p,None,None)[2],w,dt,valve_targets=valve_targets)
    O.HeatPumpOptimizer._replay_end_state=rp
    for a in(None,ap):
        r=golden.make(**SP)["optimizer"].optimize(inputs=dataclasses.replace(inp,approach=a))
        print(how,"approach" if a else "null",'deferred',r.deferred_energy_cost,'savings',r.predicted_savings,'power',sum(r.power_schedule))
