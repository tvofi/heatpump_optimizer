"""The two other table rows that reach a solve, at both ends (cwd = tree)."""
import os,sys; os.environ["NN"]="48"; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eq; from eq import *; eq.H.clear()
band=dict(comfort_temp_night=20.0,comfort_temp_night_weekend=19.5,comfort_temp_day=21.0,min_temp=19.5); own=dict(comfort_min_c=20.0,comfort_night_c=20.0)
for v,vc in(("read",VAL),("nv",{})):
    h(f"own min {v}",vc,g=G("direct","direct",**own),o=band); h(f"own min slab {v}",vc,g=G("slab","direct",**own),o=band)
    h(f"law: two floors weekend 20.0 {v}",{**vc,**em(R,R)},o={**band,"comfort_temp_night_weekend":None}); h(f"law: two floors weekend 19.5 {v}",{**vc,**em(R,R)},o=band)
for loss in(.2,.3):
    for out in(("z0",1.0),("z1",1.0)),():
        h(f"written flow loss {loss} {'learned' if out else 'nameplate'}",{**MAN,"lower_floor_emitter":R},g=G("direct","direct"),p=dict(valve_flow_written=True,emitter_output=out,heat_loss_coefficient=loss,max_electrical_power=8.0),w=dict(warm=-16.0))
def job(n):
    d=eq.H[n]; o,r=solve(d); t=np.array(list(r.zone_temps.values())) if r.zone_temps else np.array([r.upper_temp_trajectory]); 
    return f"{n} | kWh {sum(r.power_schedule)*DT:.2f} cost {r.predicted_cost:.2f} objective {r.objective_value:.2f} starts {r.compressor_starts} coldest {t.min():.2f} mean {t.mean():.2f} night {t[:,2:16].mean():.2f} flow max {max([x for x in (r.valve_target_schedule or [0]) if x is not None]):.1f}"
if __name__=="__main__":
    # prices on the clock the solve runs by: it starts at 22:00 UTC, so turn the day by two hours
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as ex:
        for l in ex.map(job,list(eq.H)): print(l,flush=True)
