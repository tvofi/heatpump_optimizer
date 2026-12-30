"""Run single checks of tests/features_plan.py from the tree in cwd, without the rest of the script.
usage: plan_reds.py {run|cells|alt} [substring ...]"""
import ast, sys, os, builtins, types
sys.path[:0] = [os.path.abspath(p) for p in ("tests", "tests/hastub", "custom_components")]
SRC = open(os.environ.get("TESTFILE", "tests/features_plan.py")).read()
TOP = ast.parse(SRC).body

def stores(node):
    if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
        return {node.name}
    out = set()
    comp = {m for c in ast.walk(node) if isinstance(c, ast.comprehension) for m in ast.walk(c.target)}
    for n in ast.walk(node):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n not in comp:
            if n.id.startswith("_") and len(n.id) > 2 or n.id.isupper():
                out.add(n.id)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            out |= {(a.asname or a.name.split(".")[0]) for a in n.names}
        elif isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            out.add(n.name)
    if isinstance(node, (ast.For, ast.If, ast.With, ast.Try, ast.Expr, ast.Assign)):
        for n in ast.walk(node):
            base = None
            if isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Store):
                base = n.value
            elif isinstance(n, ast.Call) and getattr(n.func, "attr", "") in ("append", "update", "extend"):
                base = n.func.value
            if isinstance(base, ast.Name) and base.id.startswith("_"):
                out.add(base.id)
    return out

def loads(node):
    used = {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        local = {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        local |= {n.arg for n in ast.walk(node) if isinstance(n, ast.arg)}
        used -= local
    return used

def is_check(s):
    return isinstance(s, ast.Expr) and isinstance(s.value, ast.Call) and getattr(s.value.func, "attr", "") == "check"

def closure(idx, ns, names):
    want, take = set(names), set()
    for i in range(idx - 1, -1, -1):
        s = TOP[i]
        if is_check(s) or (isinstance(s, ast.Expr) and not isinstance(s.value, ast.Call)):
            continue
        if stores(s) & want:
            take.add(i)
            want |= loads(s)
    for i in sorted(take):
        if i in ns.setdefault("__done", set()):
            continue
        ns["__done"].add(i)
        exec(compile(ast.Module([TOP[i]], []), "tests/features_plan.py", "exec"), ns)

class R:
    def check(self, name, cond, detail=""):
        print(("ok   " if cond else "FAIL ") + name[:90], "[", str(detail)[:700], "]", flush=True)
    def section(self, *a): pass

def fresh():
    return {"__name__": "plan_reds", "__file__": os.path.abspath("tests/features_plan.py"), "R": R()}

def find(sub):
    return [i for i, s in enumerate(TOP) if is_check(s) and sub in (ast.get_source_segment(SRC, s) or "").replace('"\n        "', "")]

def run(subs):
    ns = fresh()
    for sub in subs:
        hits = find(sub)
        if not hits:
            print("ABSENT", sub); continue
        i = hits[0]
        closure(i, ns, loads(TOP[i]) - {"R"})
        exec(compile(ast.Module([TOP[i]], []), "tests/features_plan.py", "exec"), ns)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "run":
        run(sys.argv[2:])
