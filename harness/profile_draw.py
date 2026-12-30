"""Step 3: where one draw's time goes. Run from a tree root. cProfile (shares only), then the plain cost of one step and of its parts, and the
number of distinct (parameters, dt) the stepped rollout rebuilds the step operators for."""
import sys, os, runpy, cProfile, pstats, io, time
sys.path.insert(0,os.getcwd()); M=runpy.run_path("dev/audit/rounds/round4/D7/sysid_estimator_frontier.py",run_name="fr")
import heatpump_optimizer.sysid as sy, heatpump_optimizer.zone_physics as zp, heatpump_optimizer.thermal_model as tm
p=M["_plant"]("typical_slab",100.)
pr=cProfile.Profile(); pr.enable(); M["_drive"](p,.01,M["SEED0"]); pr.disable()
for key in ("cumulative","tottime"):
    s=io.StringIO(); pstats.Stats(pr,stream=s).sort_stats(key).print_stats(32); 
    print(f"--- by {key}"); print("\n".join(l.split("/")[-1] if "/" in l and "function calls" not in l and False else __import__("re").sub(r"\s/\S*/"," ",l) for l in s.getvalue().splitlines()[4:]))
if hasattr(zp,"build_step_operators"):
    seen=set(); C=[0]; f=zp.build_step_operators
    def w(z,loss,dt):
        C[0]+=1; seen.add((loss.tobytes(),dt,z.c_air.tobytes(),z.k_slab.tobytes())); return f(z,loss,dt)
    zp.build_step_operators=w; M["_drive"](p,.01,M["SEED0"]); zp.build_step_operators=f
    print("operator builds",C[0],"distinct",len(seen))
