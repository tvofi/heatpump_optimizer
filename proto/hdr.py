"""Give thermal_learning.py the import lines of coordinator.py it reads; drop from coordinator.py what nothing there reads now."""
import ast, sys, re, subprocess
P=sys.argv[1]+"/custom_components/heatpump_optimizer/"
t=open(P+"thermal_learning.py").read(); c=open(P+"coordinator.py").read()
def used(s):
    r={n.id for n in ast.walk(ast.parse(s)) if isinstance(n,ast.Name)}
    r|={w for n in ast.walk(ast.parse(s)) if isinstance(n,ast.Constant) and isinstance(n.value,str) and len(n.value)<60 for w in re.findall(r"\w+",n.value) if "|" in n.value}
    return r
u=used(t); defined={n.name for n in ast.parse(t).body if hasattr(n,"name")}
tree=ast.parse(c); out=[]
for n in tree.body:
    if isinstance(n,(ast.Import,ast.ImportFrom)):
        k=[a for a in n.names if (a.asname or a.name.split(".")[0]) in u-defined and (a.name not in ("annotations", "admitted"))]
        if k: out.append(ast.unparse(ast.ImportFrom(n.module,k,n.level) if isinstance(n,ast.ImportFrom) else ast.Import(k)))
extra=['_LOGGER = logging.getLogger(__name__)']
CONST=["_COP_STORE_KEY","_COP_BASELINE_KEY","_COP_HEALTH_CUSUM_KEY","_HEAT_LOSS_ANCHOR_KEYS","THERMAL_LEARNING_STORE_VERSION","HOUSE_LOSS_MAX_SAMPLE_HOURS","HOUSE_LOSS_MIN_SAMPLE_HOURS","COP_LEARNING_ALPHA","COP_LEARNING_MAX_STEP"]
have=set(re.findall(r"\w+"," ".join(out)))
for n in tree.body:
    nm=n.targets[0].id if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) else n.target.id if isinstance(n,ast.AnnAssign) else None
    if nm and nm in u and nm not in have and nm!="_LOGGER": extra.append(ast.get_source_segment(c,n)); have.add(nm); print("const",nm)
extra.append("#: The hot-water share of an interval under which it is judged as space heat.\nCOP_CURVE_SHARE = 0.15")
t=t.replace("from __future__ import annotations\n","from __future__ import annotations\n\n"+"\n".join(out)+"\n\n"+"\n".join(extra)+"\n\n",1)
open(P+"thermal_learning.py","w").write(t)
