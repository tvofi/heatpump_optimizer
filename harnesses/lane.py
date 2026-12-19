"""D9-s3 M2 harness: what tests/cycle_lane.py (the per-cycle half of the stress gate) cannot see.
Run from the baseline root:  PYTHONPATH=tests/hastub python3 lane.py ARM [LABEL...]
ARM: clean | leak:<bytes> (retained growth injected per cycle in HeatPumpOptimizerCoordinator._build_data_dict)
     | outside2x:<module>.<func> (a per-cycle loop-side production function outside coordinator.py runs twice)
Instrumented symbols: heatpump_optimizer.coordinator.HeatPumpOptimizerCoordinator._async_update_data driven by
cycle_lane.measure_label; the lane's own limit_and_ok verdicts against tests/cycle_budgets.json are applied.
Key: retained_b_per_cycle and loop_calls exactly as cycle_lane counts them (tracemalloc current / coordinator.py
'call' events, solve excluded); plus pkg_calls = 'call' events in ANY package file, solve excluded (this harness's meter).
RESULT lines: per label readings, lane_fails (channels red), and pkg_calls / loop_calls.
Bytes and counts: contention-immune.
"""
import os, sys, json, importlib, collections
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
argv=sys.argv; arm=argv[1]; labels=argv[2:]
sys.argv=[argv[0]]
sys.path.insert(0,"tests"); sys.path.insert(0,"custom_components")
import cycle_lane as cl
sys.argv=argv
from heatpump_optimizer import coordinator as cm
PKG=os.path.dirname(os.path.abspath(cm.__file__))+os.sep
files=collections.Counter()
orig_profile=cl._profile
def prof(frame,event,arg):
    orig_profile(frame,event,arg)
    if event=="call" and not cl._C["in_solve"]:
        fn=frame.f_code.co_filename
        if fn.startswith(PKG): files[os.path.basename(fn)]+=1
cl._profile=prof
budgets=json.load(open(cl.BUDGETS))
labels=labels or cl.LABELS
saved=[]
C=cm.HeatPumpOptimizerCoordinator
if arm.startswith("leak:"):
    n=int(arm.split(":")[1]); LEAK=[]
    ob=C._build_data_dict
    def build(self,*a,**k):
        d=ob(self,*a,**k); LEAK.append(bytearray(n)); return d
    saved.append((C,"_build_data_dict",ob)); C._build_data_dict=build
elif arm.startswith("outside2x:"):
    modname,func=arm.split(":")[1].rsplit(".",1)
    mod=importlib.import_module("heatpump_optimizer."+modname)
    of=getattr(mod,func)
    def twice(*a,**k):
        of(*a,**k); return of(*a,**k)
    # rebind the name in every package module that holds this same function object
    for mn,m in list(sys.modules.items()):
        if mn.startswith("heatpump_optimizer") and m is not None and getattr(m,func,None) is of:
            saved.append((m,func,of)); setattr(m,func,twice)
fails=0
try:
    with cl.instrument("clean"):
        for lab in labels:
            files.clear()
            r=cl.measure_label(lab)
            pc=sum(files.values())
            red=[ch for ch in cl.LANE_CHANNELS if not cl.limit_and_ok(ch,r[ch],budgets[lab][ch])[1]]
            fails+=len(red)
            top=", ".join(f"{f}:{c}" for f,c in files.most_common(8))
            print(f"RESULT {lab} retained_b_per_cycle={r['retained_b_per_cycle']} (limit {cl.limit_and_ok('retained_b_per_cycle',r['retained_b_per_cycle'],budgets[lab]['retained_b_per_cycle'])[0]}) loop_calls={r['loop_calls']} payload_b={r['payload_b']} yields={r['yields']} solves={r['solves']} red={red}")
            print(f"   pkg_calls(2 passes, all files)={pc} coordinator.py={files.get('coordinator.py',0)} top: {top}")
finally:
    for o,a,v in reversed(saved): setattr(o,a,v)
print("RESULT arm", arm, "lane_fails", fails)
