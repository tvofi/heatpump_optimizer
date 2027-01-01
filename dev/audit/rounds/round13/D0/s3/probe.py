import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k,"1")
import sys,time,inspect
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import d0s3_lib as L
print(inspect.signature(L.ORIG_MS), inspect.signature(L.ORIG_COMMIT))
for n in sys.argv[1:]:
    b=L.build(n); t=time.time()
    r,calls,cpu,bd=L.solve(b)
    print(n,r.status,'solve',round(time.time()-t,2),'calls',[(len(c.candidates),len(c.bounds),c.commit is not None) for c in calls],'cost',r.predicted_cost,r.dhw_heating_cost,sum(r.power_schedule)*.25,flush=True)
    for c in calls[-1:]:
        t=time.time(); rc=L.race_call(c,binding=bool(bd)); print('  race',round(time.time()-t,2),rc.prod,{k:round(v[0],4) for k,v in rc.arms.items()},flush=True)
