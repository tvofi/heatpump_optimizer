"""hidden_copies.py SCORER_WITH_COUNTER SCORER_TODAY TREE: the clone classes only the annotation counter joins, with the shared statements."""
import sys, subprocess, json, ast
from pathlib import Path
CODE = '''
import sys, json; from pathlib import Path
sys.path.insert(0, sys.argv[1] + "/tools/audit"); from archscore import vector as V, counters as K
S = V.load_structure(Path(sys.argv[2]).resolve()); S.seam_metrics = V._stub_seams
print(json.dumps([[[Path(m[0]).name, m[1], m[2]] for m in g] for g in K.gapped_clones(S, S.module_trees())]))'''
g = lambda sc: json.loads(subprocess.run([sys.executable, "-c", CODE, sc, sys.argv[3]], capture_output=True, text=True, check=True).stdout)
new, old = g(sys.argv[1]), g(sys.argv[2]); key = lambda c: {tuple(m) for m in c}
print("copies today", sum(len(c)-1 for c in old), "with the counter", sum(len(c)-1 for c in new))
class N(ast.NodeTransformer):
    def visit_AnnAssign(self, n): return ast.copy_location(ast.Assign(targets=[n.target], value=n.value), n) if n.value and isinstance(n.target, ast.Name) else n
for c in new:
    if any(key(c) == key(o) for o in old): continue
    print("CLASS", [f"{m}::{f}:{l}" for m, f, l in c]); body = []
    for m, f, l in c[:2]:
        t = ast.parse((Path(sys.argv[3]) / "custom_components/heatpump_optimizer" / m).read_text())
        fn = next(x for x in ast.walk(t) if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) and x.name == f and x.lineno == l)
        body.append({ast.unparse(N().visit(ast.parse(ast.unparse(s)).body[0])).split("\\n")[0][:110]: isinstance(s, ast.AnnAssign) for s in ast.walk(fn) if isinstance(s, ast.stmt) and s is not fn})
    for s in body[0]:
        if s in body[1]: print("    same:", s, "| annotated in", ["neither", "one", "one", "both"][body[0][s] + 2*body[1][s]])
