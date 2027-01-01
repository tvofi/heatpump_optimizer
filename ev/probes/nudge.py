import os,sys; a=sys.argv[1:]; sys.argv=["x","none:none"]; sys.path.insert(0,os.path.expanduser("~"))
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from probe_phys import *
N=96; t=np.arange(N)/4
wx=dict(outdoor_temps=-12.+3*np.sin((t-9)/24*2*np.pi),wind_speeds=np.full(N,3.),precipitation=np.zeros(N),solar_radiation=np.where((t>9)&(t<15),150.,0.))
pr=np.array([1.+.8*np.sin((h-13)/24*4*np.pi) for h in t])
H={"R|F":((R,),(F,)),"G+R|F":((G,R),(F,)),"R|R":((R,),(R,)),"G+R|G+R":((G,R),(G,R)),"R|F+R":((R,),(F,R)),"F+R|R+F":((F,R),(R,F))}
p=mk(*H[a[0]]); p=replace(p,inter_zone_transfer=p.inter_zone_transfer*(1+float(a[1])))
o=om.HeatPumpOptimizer(ThermalModel(p),om.OptimizationConfig()); c=time.process_time()
r=o.optimize(inputs=solve_inputs(initial_state=st(),prices=pr,**wx)); c=time.process_time()-c
print(f"{a[0]:8s} nudge={a[1]:6s} cost={r.predicted_cost:.4f} objective={r.objective_value:.4f} base={r.baseline_cost:.4f} work={r.work_spent}/{r.work_budget} dropped={r.work_dropped} cpu={c:.1f}s",flush=True)
