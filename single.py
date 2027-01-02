"""One plan of each walked house from a tank at 40 and at 20 degC, at the head: the day's planned cost and the saving claimed."""
import walk,sys; from walk import *
def one(name):
    out=[]
    for tank in (40.0,20.0):
        cfg,g,w=HS[name]; d=dict(cfg=cfg,p=dict(one_store=True,dhw_effectiveness=.85) if w.get("combi") else {},g=g,w={},s={},o={}); p=eq.params(d)
        o=om.HeatPumpOptimizer(ThermalModel(p),replace(om.OptimizationConfig(time_step_minutes=30.0),zones=zone_comforts(p.zone_groups)))
        hr,fc,_t,pr,sun=series(w,HZ); s=ThermalState(room_temperature=20.5,outdoor_temperature=float(fc[0]),buffer_tank_temperature=tank,dhw_temperature=50.0,zone_temperatures=(20.5,)*len(g),zone_slab_temperatures=(22.5,)*len(g),slab_temperature=22.5,upper_floor_temperature=20.5,lower_floor_temperature=20.5)
        r=o.optimize(inputs=solve_inputs(initial_state=s,prices=pr,outdoor_temps=fc,solar_radiation=sun,start_time=datetime(2026,1,16,tzinfo=timezone.utc))); out.append((round(float(r.predicted_cost),3),round(float(r.baseline_cost),3),round(float(r.savings_percentage),2),round(float(r.objective_value),3)))
    return name,out
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        for n,(a,b) in ex.map(one,HS): print(n,a,b,f"cost {100*(b[0]-a[0])/abs(a[0]):+.2f}%",flush=True)
