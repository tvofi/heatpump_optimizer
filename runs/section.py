"""Run one section of tests/features_plan.py alone: its statements plus, transitively, the earlier top-level statements that bind the names they read.
Run: PYTHONPATH=<repo>/tests/hastub python3 section.py REPO"""
import ast, sys, os, logging, symtable
REPO = sys.argv[1]; os.chdir(REPO); sys.path[:0] = [f"{REPO}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)
src = open("tests/features_plan.py").read(); body = ast.parse(src).body
at = [i for i, n in enumerate(body) if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and getattr(n.value.func, "attr", "") == "section"]
first = next(i for i in at if "R13-CAPS-AND-FLOORS" in ast.unparse(body[i])); last = next((i for i in at if i > first), len(body))
def scopes(t):
    yield t
    for c in t.get_children(): yield from scopes(c)
def reads(n):  # the module-level names ``n`` reads, a comprehension's or a function's own left out
    top = symtable.symtable(ast.unparse(n), "n", "exec")
    return {y.get_name() for t in scopes(top) for y in t.get_symbols() if y.is_referenced() and (t is top or y.is_global())}
def binds(n):
    return {y.get_name() for y in symtable.symtable(ast.unparse(n), "n", "exec").get_symbols() if y.is_assigned() or y.is_imported() or y.is_namespace()}
need = set().union(*map(reads, body[first:last])) | {"R"}; keep = set()
simple = (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Assign, ast.AnnAssign)
for i in range(first - 1, -1, -1):
    n = body[i]
    path = isinstance(n, ast.Expr) and "sys.path" in ast.unparse(n)
    if path or (isinstance(n, simple) and binds(n) & need) or isinstance(n, ast.ImportFrom) and n.module == "__future__": keep.add(i); need |= reads(n)
def hoist(nodes):  # imports that stand inside a try or an if before the section
    for n in nodes:
        if isinstance(n, (ast.Import, ast.ImportFrom)): yield n
        elif isinstance(n, (ast.Try, ast.If, ast.With, ast.For)): yield from hoist(list(ast.iter_child_nodes(n)))
paths = [body[i] for i in sorted(keep) if "sys.path" in ast.unparse(body[i]) or getattr(body[i], "module", "") == "__future__"]
early = [n for n in hoist(body[:first]) if getattr(n, "module", "") != "__future__" and binds(n) & need]
g = {"__name__": "section", "__file__": f"{REPO}/tests/features_plan.py"}
run = lambda nodes: exec(compile(ast.Module(nodes, []), "features_plan.py", "exec"), g)
for n in paths + early + [body[i] for i in sorted(keep) if body[i] not in paths]:
    try: run([n])
    except Exception: pass  # a name the section then misses fails there, loudly
run(body[first:last])
R = g["R"]; print({k: (len(v) if hasattr(v, "__len__") and not isinstance(v, str) else v) for k, v in vars(R).items()} if hasattr(R, "__dict__") else R)
