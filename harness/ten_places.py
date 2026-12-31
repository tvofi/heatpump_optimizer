"""Own harness for the once-measured tree in tests/entities.py.
usage: ten_places.py <work tree of one side> <vectors.json> [--measure]
--measure: really measure the clean tree and a tree with one planted dead function (twice each, in one process, to see
  that a second measurement in the same process is not coloured by the first) and store the two vectors.
Otherwise: run the REAL statements of tests/entities.py that reach ci_ratchet.derive (sliced by name, nothing re-typed), and just before the
i-th derive() change the package on disk. The slow measurement underneath is replaced by the stored vector of the tree's state NOW; the
wrapper, its key and every check are the script's own. A stale vector therefore shows as a missing red against the side that measures each time."""
import ast, builtins, json, os, sys, io, contextlib
from pathlib import Path
W, V = Path(sys.argv[1]).resolve(), Path(sys.argv[2]); os.chdir(W); sys.path[:0] = [str(W/"tests"), str(W/"tests/hastub"), str(W/"tools/audit"), str(W)]
COORD = W/"custom_components/heatpump_optimizer/coordinator.py"; CLEAN = COORD.read_text()
PLANT = CLEAN + "\n\ndef planted_by_review():\n    return 1\n"
import ci_ratchet as cir
if "--measure" in sys.argv:
    got = []
    try:
        for text in (CLEAN, PLANT, CLEAN, PLANT): COORD.write_text(text); got.append(cir.archscore_metrics())
    finally: COORD.write_text(CLEAN)
    V.write_text(json.dumps(got[:2])); print("repeat equal:", got[:2] == got[2:], "moved by the plant:", {k:(got[0][k],got[1][k]) for k in got[0] if got[0][k]!=got[1][k]}); sys.exit()
clean, planted = json.loads(V.read_text())
SRC = (W/"tests/entities.py").read_text(); 
if '--broken-key' in sys.argv: assert SRC.count('hashlib.sha256(p.read_bytes()).hexdigest())') == 1; SRC = SRC.replace('hashlib.sha256(p.read_bytes()).hexdigest())', '0)')   # null control: the wrapper no longer reads the files
body = ast.parse(SRC).body
def binds(n):
    if isinstance(n,(ast.FunctionDef,ast.ClassDef)): return {n.name}
    if isinstance(n,(ast.Import,ast.ImportFrom)): return {(a.asname or a.name).split(".")[0] for a in n.names}
    return {x.id for x in ast.walk(n) if isinstance(x,ast.Name) and not isinstance(x.ctx,ast.Load)} | {x.name for x in ast.walk(n) if isinstance(x,ast.ExceptHandler) and x.name}
import dis, functools
def _loads(c):
    r = {i.argval for i in dis.get_instructions(c) if i.opname in ("LOAD_GLOBAL","LOAD_NAME")}
    for k in c.co_consts:
        if hasattr(k,"co_code"): r |= _loads(k)
    return r
@functools.lru_cache(None)
def uses(n): return frozenset(_loads(compile(ast.Module([n],[]),"x","exec")) - set(dir(builtins)))   # real global reads, no function locals
i0 = next(i for i,n in enumerate(body) if isinstance(n,(ast.Import,ast.ImportFrom)) and "ci_ratchet" in ast.unparse(n))
CALL = ("_cir_main(", "_cir_window(", "_cir_planted(", "_cir_planted_scores(", "_cir.archscore_metrics")
seg = {i: ast.unparse(body[i]) for i in range(i0, min(i0+400, len(body)))}
by = {}
for i, n in enumerate(body):
    for name in binds(n): by.setdefault(name, []).append(i)
keep = {i for i, t in seg.items() if any(c in t for c in CALL)}
def close():
    todo = list(keep)
    while todo:
        j = todo.pop()
        for name in uses(body[j]):
            prev = [i for i in by.get(name, []) if i < j] or by.get(name, [])[:1]
            if prev and prev[-1] not in keep: keep.add(prev[-1]); todo.append(prev[-1])
close()
made = set().union(*(binds(body[i]) for i in keep if i >= i0))     # and every check that reads a result of those calls
keep |= {i for i, t in seg.items() if t.startswith("R.check(") and uses(body[i]) & {x for x in made if x[:4].lower() == "_cir" or x[:3] == "_RB"}}
close()
prog = [body[i] for i in sorted(keep)]
code = compile(ast.Module(prog,[]), "tests/entities.py", "exec")
real_derive, real_arch = cir.derive, cir.archscore_metrics
def run(at):
    state = {"n":0,"planted":False,"meas":0,"red":[],"all":0}
    def arch(only=None):
        state["meas"] += 1
        if str(cir.ROOT) != str(W): return real_arch(only)
        return dict(planted if state["planted"] else clean)
    def derive(*a,**k):
        state["n"] += 1
        if state["n"] == at: COORD.write_text(PLANT); state["planted"] = True
        d = real_derive(*a,**k); want = planted if state["planted"] else clean
        state.setdefault("stale",0); state["stale"] += any(d[x]!=want[x] for x in want); return d
    cir.archscore_metrics, cir.derive = arch, derive
    import harness
    orig = harness.Results.check
    def check(self,name,ok,*r,**k):
        state["all"] += 1
        if not ok: state["red"].append(name[:88])
    harness.Results.check = check
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()): exec(code, {"__name__":"entities_slice","__file__":str(W/"tests/entities.py")})
    finally: harness.Results.check = orig; COORD.write_text(CLEAN); cir.archscore_metrics, cir.derive = real_arch, real_derive
    return state
if __name__ == "__main__":
    print("statements kept", len(prog), "lines", prog[0].lineno, "to", prog[-1].end_lineno, "span lines", sum(n.end_lineno-n.lineno+1 for n in prog), flush=True)
    if "--list" in sys.argv: print([(n.lineno, ast.unparse(n)[:50]) for n in prog]); sys.exit()
    for at in ([int(x) for x in sys.argv[sys.argv.index('--at')+1].split(',')] if '--at' in sys.argv else range(0,12)):
        s = run(at); print(f"edit before derive #{at:2} : derives {s['n']} measured {s['meas']} stale {s.get('stale')} checks {s['all']} red {s['red']}", flush=True)
