"""Per-function 'call' counts outside the solve during cycle_lane cycles (all package files). Run from baseline root:
PYTHONPATH=tests/hastub python3 loopfuncs.py LABEL"""
import os, sys, json, collections
argv=sys.argv; sys.argv=[argv[0]]
sys.path.insert(0,"tests"); sys.path.insert(0,"custom_components")
import cycle_lane as cl
from heatpump_optimizer import coordinator as cm
PKG=os.path.dirname(os.path.abspath(cm.__file__))+os.sep
funcs=collections.Counter(); files=collections.Counter()
op=cl._profile
def prof(frame,event,arg):
    op(frame,event,arg)
    if event=="call" and not cl._C["in_solve"] and frame.f_code.co_filename.startswith(PKG):
        f=os.path.basename(frame.f_code.co_filename); funcs[(f,frame.f_code.co_qualname)]+=1; files[f]+=1
cl._profile=prof
labels=argv[1:] or cl.LABELS
with cl.instrument("clean"):
    for lab in labels:
        cl._C["record"], cl._C["replay"] = [], None
        cl.measure(lab, False)   # counting pass only: 5 cycles
tot=sum(files.values())
print("total_pkg_calls_outside_solve", tot, "coordinator.py", files["coordinator.py"], "share %.3f"%(files["coordinator.py"]/tot))
for f,c in files.most_common(): print(f"F {c:8d} {f}")
for (f,q),c in funcs.most_common(40): print(f"Q {c:8d} {f}:{q}")
json.dump({"files":files,"labels":labels},open("/home/user/d9/loopfiles.json","w"),indent=1)
