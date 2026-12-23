"""For each survivor: the arm of its own finding, driven through live_census/private_reach (what measure() prints)."""
import sys, ast, pathlib
sys.argv=[sys.argv[0],sys.argv[1]]
exec(open(pathlib.Path(__file__).with_name("mut.py")).read().split('if __name__')[0])
def lc(m,srcs,loaded):
    t=[(m.PACKAGE_DIR/f"{k}.py",ast.parse(v)) for k,v in srcs.items()]; p=m.Package(t)
    r=m.live_census(t,p,m.ReceiverTypes(p),ha_loaded=frozenset(loaded)); return dict(sym=[x[2] for x in r[0]],meth=[x[2] for x in r[1]],kept=[x[2] for x in r[2]])
CO="class HeatPumpOptimizerCoordinator:\n    def __init__(self): self._p=1\n"
def reach(m,body):
    p=m.Package([(m.PACKAGE_DIR/"coordinator.py",ast.parse(CO)),(m.PACKAGE_DIR/"u.py",ast.parse("from .coordinator import HeatPumpOptimizerCoordinator\ndef _r(c): return c._p\n"+body))]); return len(m.private_reach_sites(m.CoordinatorRoles(p)))
A={
"R19":("D7-k1-1 dead async_setup_entry in a module HA never loads",lambda m:lc(m,{"helper":"def async_setup_entry(): pass\n"},["sensor"])),
"R25":("D7-k1-2 dead function kept by a parameter of its name",lambda m:lc(m,{"sensor":"def used(): pass\ndef async_setup_entry(used): return used\n"},["sensor"])),
"R21":("D7-k1-7 dead method kept by np.clip",lambda m:lc(m,{"sensor":"import numpy as np\nclass T:\n def clip(self): pass\ndef async_setup_entry(): T(); return np.clip(1)\n"},["sensor"])),
"R10":("D7-k1-7 builtin-named method, untyped receiver",lambda m:lc(m,{"sensor":"class T:\n def get(self): pass\ndef async_setup_entry(x): T(); return x.get()\n"},["sensor"])),
"R2":("D7-k1-5 partial only",lambda m:reach(m,"def v(c: HeatPumpOptimizerCoordinator): return partial(_r, c)\n")),
"R3":("D7-k1-5 executor job only",lambda m:reach(m,"def v(h, c: HeatPumpOptimizerCoordinator): return h.async_add_executor_job(_r, c)\n")),
}
for k,(n,f) in A.items():
    t=next(x for x in M if x[0].split()[0]==k)
    print(k,"|",n,"| head:",f(load(SRC)),"| mutant:",f(load(SRC.replace(t[1],t[2],1))))
