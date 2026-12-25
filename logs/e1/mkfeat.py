"""Write tests/e1_feat.py in a scratch tree: runs features.py's arbiter sections statement by statement,
executing an earlier definition only when a statement asks for its name."""
import sys, pathlib
code = r'''
import ast, sys, pathlib, traceback
HERE = pathlib.Path(__file__).resolve().parent
PATH = str(HERE / "features.py")
sys.path.insert(0, str(HERE))
top = ast.parse((HERE / "features.py").read_text()).body
heads = [n.lineno for n in top if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and ast.unparse(n.value.func) == "R.section"]
def binds(n):
    if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)): return {n.name}
    out = set()
    for x in ast.walk(n):
        if isinstance(x, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)): out.add(x.name)
        elif isinstance(x, ast.alias): out.add((x.asname or x.name).split(".")[0])
        elif isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store): out.add(x.id)
    return out
defs = [binds(n) for n in top]
ns = {"__name__": "__main__", "__file__": PATH, "__builtins__": __builtins__}
ran, errors = set(), []
def run(i, depth=0):
    ran.add(i)
    code = compile(ast.Module([top[i]], []), PATH, "exec")
    asked = set()
    while True:
        try:
            exec(code, ns); return
        except NameError as e:
            name = e.name
            js = [k for k in range(i) if name in defs[k] and k not in ran]
            if not name or name in asked or not js or depth > 40: break
            asked.add(name); run(js[-1], depth + 1)
        except SystemExit:
            return
        except BaseException as e:
            break
    errors.append((top[i].lineno, traceback.format_exc().strip().split("\n")[-1][:150]))
for i, n in enumerate(top):
    if n.lineno < heads[0]: run(i)
for s in (65582, 66533, 69782, 91481):
    end = next((h for h in heads if h > s), 10**9)
    for i, n in enumerate(top):
        if s <= n.lineno < end and i not in ran: run(i)
for line, msg in errors: print("ERR statement at", line, msg)
print("statements errored:", len(errors))
'''
t = pathlib.Path(sys.argv[1]) / "tests"
(t / "e1_feat.py").write_text(code)
(t / "e1_plan.py").write_text(code.replace('"features.py"', '"features_plan.py"').replace("(65582, 66533, 69782, 91481)", "(226,)"))
