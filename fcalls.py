"""fcalls.py <tree> <out> <label>: production calls per function (PY_START entries plus CALL sites) for one cold solve."""
import json, os, sys
root, out, label = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]
os.chdir(root)
for p in ("custom_components","tests/hastub","tests"): sys.path.insert(0, os.path.join(root,p))
import stress
from heatpump_optimizer import optimizer as om
pre=os.path.dirname(os.path.abspath(om.__file__))+os.sep
combo=next(dict(c) for c in stress.sweep_combinations() if c["label"]==label); combo.pop("label")
m=sys.monitoring; E={}
def hit(i):
    def f(code,*_):
        if not code.co_filename.startswith(pre): return m.DISABLE
        E.setdefault(code.co_filename[len(pre):]+":"+code.co_qualname,[0,0])[i]+=1
    return f
m.use_tool_id(4,"f"); m.register_callback(4,m.events.PY_START,hit(0)); m.register_callback(4,m.events.CALL,hit(1))
m.set_events(4,m.events.PY_START|m.events.CALL); stress.build_case(**combo); m.set_events(4,0)
json.dump(E,open(out,"w"))
