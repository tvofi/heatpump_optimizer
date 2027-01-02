"""Writes the two room-law sections of tests/features_plan.py with only the earlier top-level statements they read. argv: repo."""
import ast, sys, pathlib
t=pathlib.Path(sys.argv[1])/"tests"; src=(t/"features_plan.py").read_text(); body=ast.parse(src).body
sec=[i for i,s in enumerate(body) if isinstance(s,ast.Expr) and isinstance(s.value,ast.Call) and ast.unparse(s.value.func)=="R.section"]
mine=[i for i in sec if "R13-NZONE-ROOM-LAW" in ast.unparse(body[i])]; a=mine[0]; b=next(i for i in sec if i>mine[-1])
def binds(s):
    if isinstance(s,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)): return {s.name}
    return {n.id for n in ast.walk(s) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store)}|{(x.asname or x.name).split(".")[0] for n in ast.walk(s) if isinstance(n,(ast.Import,ast.ImportFrom)) for x in n.names}
def reads(s):
    got={n.id for n in ast.walk(s) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
    local={n.id for n in ast.walk(s) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store)}|{n.arg for n in ast.walk(s) if isinstance(n,ast.arg)}
    return got-local
B=[binds(s) for s in body]; keep=set(range(a,b))|set(range(sec[0])); todo=[(n,i) for i in range(a,b) for n in reads(body[i])]; seen=set()
while todo:
    n,i=todo.pop(); at=next((j for j in range(i-1,-1,-1) if n in B[j]),None)
    if at is None: at=next((j for j in range(i+1,a) if n in B[j]),None)
    if at is None or at in seen: continue
    seen.add(at)
    if at not in keep: keep.add(at); todo+=[(m,at) for m in reads(body[at])]
(t/"_room_sections.py").write_text("\n".join(ast.unparse(body[i]) for i in sorted(keep))+"\nprint('CHECKS',R.checks,'FAILED',R.failures)\n")
