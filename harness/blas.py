"""BLAS threads in force at each gradient batch of one whole solve, no thread variable set: blas.py <tree> <litres> <two tanks 0|1> [pin]; pin holds the continuation to one thread, as the starts already are"""
import sys,os,collections,contextlib,io,time
tree,l,wood=sys.argv[1],float(sys.argv[2]),sys.argv[3]=="1"
os.chdir(tree); sys.path[:0]=[tree+"/tests/hastub",tree+"/custom_components",tree+"/tests"]
with contextlib.redirect_stdout(io.StringIO()):
    import golden
    from profiles import solve_inputs
    from heatpump_optimizer import optimizer as om, thermal_model as tm
h=om._blas_threads._handles; now=lambda: max(int(x.get_threads()) for x in h); start=now()
seen=collections.Counter(); real=tm.ThermalModel.simulate_trajectory_batch; inside=[0]; phase=["descent"]
def batch(*a,**k):
    if inside[0]: seen[phase[0],now()]+=1
    return real(*a,**k)
tm.ThermalModel.simulate_trajectory_batch=batch
def mark(name,label=None):
    f=getattr(om,name)
    def g(*a,**k):
        inside[0]+=1; was=phase[0]; phase[0]=label or was
        try: return f(*a,**k)
        finally: inside[0]-=1; phase[0]=was
    setattr(om,name,g)
mark("_with_continuation","continuation"); mark("_scoped_minimize")
if "pin" in sys.argv:
    f=om.side_by_side
    def held(works):
        with om._one_blas_thread(): return f(works)
    om.side_by_side=held
cfg={"mixing_valve_mode":"manual","buffer_max_temperature":70.0,"buffer_tank_volume":l}; st={"buffer_tank_temperature":32.0}
if wood: cfg|={"wood_tank_top_entity":"sensor.wood_top","wood_tank_volume":500.0}; st["wood_tank_temperature"]=55.0
b=golden.make(two_zone=True,dhw=False,config_overrides=cfg,state_overrides=st)
t=time.process_time(); b["optimizer"].optimize(inputs=solve_inputs(initial_state=b["state"],prices=b["prices"],outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=golden.START))
print(os.path.basename(tree),l,wood,"pinned" if "pin" in sys.argv else "as is","threads at rest",start,"after",now(),"batches by (phase, threads):",dict(seen),"cpu",round(time.process_time()-t,1))
