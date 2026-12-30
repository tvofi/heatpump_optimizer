"""What a wrongly learned strength does to the plan: plan with <learned>, judge in the plant at the true strength."""
import sys; R=sys.argv[1]; sys.argv=[sys.argv[0],R,"1",sys.argv[2]]
src=open(__file__.replace("solve_learned","solve_shift")).read().split("curve=ThermalModel")[0]; exec(src)
from custom_components.heatpump_optimizer import emitters as E
cfg.update(lower_floor_emitter="floor_heating"); 
for true,learned in ((.3,.3),(.3,.1),(1.,1.),(1.,.1)):
    q=replace(p,emitter_output=(("house",learned),)); t=replace(p,emitter_output=(("house",true),))
    r=solve(q); pw=np.asarray(r.power_schedule); cold,buf=judge(t,pw)
    print(f"outdoor {OUT} true {true} learned {learned}: {pw.sum()/4:5.1f} kWh, house coldest {cold.min():.2f}, h under 20 {(cold<19.95).sum()/4:.2f}, max {cold.max():.2f}",flush=True)
