"""Twenty of the reviewer's own asks, unbroken: status, sure, lost, plan digest."""
import os,sys,logging,hashlib
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
logging.disable(50); sys.path[:0]=["tests/hastub","custom_components","tests","dev/audit/harnesses"]
import numpy as np, r13_quick_solve as q
from dataclasses import replace
from heatpump_optimizer import plan_in_hand as ph, work
KINDS=["one zone, leaky","two zones, a start costs","one zone, tank 250 l, stops","two zones, tank 200 l","one zone, a day and a half"]
for k in KINDS:
    o,i=q.asked(k,"same"); hand=ph.PlanInHand.of(o.optimize(inputs=i),o.model.params)
    for a in ("same","night cooler","strict","wish"):
        o,i=q.asked(k,a); r=o.optimize(inputs=replace(i,plan=hand,quick=True,asked=a!="same"))
        h=hashlib.sha256(np.round(np.r_[r.power_schedule,r.dhw_power_schedule or [0]],9).tobytes()).hexdigest()[:12]
        print(k,"|",a,"|",r.status,r.sure,dict(r.work_dropped),h,flush=True)
