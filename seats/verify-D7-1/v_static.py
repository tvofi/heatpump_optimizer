"""D7-s1-72. Metric: live calls self.m()/cls.m() of a @staticmethod, and every coordinator row the instrument reports before and after binding 0 parameters for them.
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D7-1/v_static.py
Null: the same probe with an ordinary method. Truth for the probe: Python's own binding, executed."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); import vlib as V
import ast
from unittest.mock import patch
import structure as S
def live_calls():
    out=[]
    for p,s in V.src().items():
        for c in ast.walk(ast.parse(s)):
            if isinstance(c,ast.ClassDef):
                st={f.name for f in c.body if isinstance(f,ast.FunctionDef) and any(isinstance(d,ast.Name) and d.id=="staticmethod" for d in f.decorator_list)}
                out+=[(p.stem,c.name,n.func.attr,n.lineno) for n in ast.walk(c) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id in("self","cls") and n.func.attr in st]
    return out
def rows(tr):
    pkg=S.Package(tr); r=S.CoordinatorRoles(pkg,S.ReceiverTypes(pkg)); w=S.coordinator_writers(r)
    return {"module_reach":S.reach_weight(S.module_reach_sites(r)),"private_reach":S.reach_weight(S.private_reach_sites(r)),"attrs":len(w),"multi":sum(len(x)>1 for x in w.values()),"helpers":len(r.coordinator_helpers())}, {pkg.units[f][2].name:sorted(v) for f,v in r.params.items() if f in pkg.units and v and pkg.units[f][1] and S._is_static(pkg.units[f][2])}
o=S.Package.callee
def fixed(self,*a):
    r=o(self,*a); return (r[0],0) if r and S._is_static(r[0]) else r
def probe(static):
    d="    @staticmethod\n" if static else ""; me="" if static else "self, "
    h=f"from .coordinator import HeatPumpOptimizerCoordinator\nclass H:\n{d}    def put({me}c, v):\n        c._s = v\n    def go(self, c: HeatPumpOptimizerCoordinator):\n        self.put(c, 1)\n"
    class K: pass
    ns={"HeatPumpOptimizerCoordinator":K}; exec(h.split("\n",1)[1],ns); k=K(); ns["H"]().go(k); truth=int(hasattr(k,"_s"))
    return truth, rows([(S.PACKAGE_DIR/"coordinator.py",ast.parse("class HeatPumpOptimizerCoordinator:\n    pass\n")),(S.PACKAGE_DIR/"h.py",ast.parse(h))])[0]["private_reach"]
lc=live_calls(); print("  live:",lc); V.R("live_self_or_cls_calls_of_staticmethods",len(lc))
tr=V.st_trees(S); a,pa=rows(tr); ps,pm=probe(True),probe(False)
with patch.object(S.Package,"callee",fixed): b,pb=rows(tr); fs=probe(True)
print("  rows before",a); print("  rows after ",b); print("  static params before",pa,"after",pb)
V.R("live_rows_moved_by_the_fix",sum(a[k]!=b[k] for k in a)); V.R("live_static_units_with_other_params",sum(pa.get(k)!=pb.get(k) for k in {*pa,*pb}))
V.R("probe_writes_executed",ps[0]); V.R("probe_static_reach",ps[1]); V.R("probe_static_reach_fixed",fs[1]); V.R("null_method_reach",pm[1]); V.tail()
