"""D7-s1-73. Metric: seam_cut_total by the UNMODIFIED seam_metrics over coordinator.py with dotted views respelt as property(lambda s: s.a.b), a spelling the rule already reads.
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D7-1/v_seam.py
Null: the undotted views respelt the same way: 0 change. Leave-one-out per dotted view. Also a hand-made count of non-core units reading a _pipeline view."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); import vlib as V
import ast, re
from concurrent.futures import ProcessPoolExecutor
import structure as S
SRC=V.src()[V.P/"coordinator.py"]; RX=re.compile(r'^(    \w+ = )_view\("([\w.]+)"\)',re.M)
def spell(pick): return RX.sub(lambda m: f"{m[1]}property(lambda s: s.{m[2]})" if pick(m[2]) else m[0],SRC)
def cut(s):
    pkg=S.Package(V.st_trees(S,{"coordinator.py":s})); r=S.CoordinatorRoles(pkg,S.ReceiverTypes(pkg)); m=S.seam_metrics(pkg.classes[(S.COORDINATOR_MODULE,S.COORDINATOR_CLASS_NAME)],helpers=r.coordinator_helpers())
    return m["seam_cut_total"],m["cross_edges"]
if __name__=="__main__":
    ns=[m[2] for m in RX.finditer(SRC)]; d=[n for n in ns if "." in n]
    jobs={"base":SRC,"undotted_respelt_null":spell(lambda n:"." not in n),"all_dotted_respelt":spell(lambda n:"." in n),**{"all_dotted_but_"+x:spell(lambda n,x=x:"." in n and n!=x) for x in d},**{"only_"+x:spell(lambda n,x=x:n==x) for x in d}}
    with ProcessPoolExecutor(4) as ex:
        for k,v in zip(jobs,ex.map(cut,jobs.values())): V.R(k.replace(".","_"),f"{v[0]} (cross_edges {v[1]})")
    seams=S.load_seam_map(); K=next(c for c in ast.parse(SRC).body if isinstance(c,ast.ClassDef) and c.name==S.COORDINATOR_CLASS_NAME)
    pv={m[1].split()[0] for m in RX.finditer(SRC) if m[2].startswith("_pipeline")}; got={}
    for f in K.body:
        if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef)):
            h={n.attr for n in ast.walk(f) if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=="self" and n.attr in pv}
            if h and seams.get(f.name)!="core": got[f.name]=(seams.get(f.name),sorted(h))
    for k,v in got.items(): print("  ",k,v)
    V.R("noncore_methods_reading_a_pipeline_view",len(got)); V.R("seams_among_them",len({v[0] for v in got.values()})); V.tail()
