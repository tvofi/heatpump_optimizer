"""Does the wrapper's key in tests/entities.py move for every kind of file the measurement reads? usage: key_inputs.py <work tree>
The wrapper's own text is run with the slow measurement replaced by a counter."""
import ast, os, sys
from pathlib import Path
W = Path(sys.argv[1]).resolve(); os.chdir(W); sys.path[:0] = [str(W/"tests")]
import ci_ratchet as _cir
src = (W/"tests/entities.py").read_text(); fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "_cir_archscore")
n = [0]
def _cir_measure(only=None): n[0] += 1; return {"n": n[0]}
_cir_vectors = {}; exec(compile(ast.Module([fn], []), "x", "exec"))
P = "custom_components/heatpump_optimizer/"; first = lambda g: str(next(p for p in sorted((W/P).rglob(g))).relative_to(W))
bad = 0; _cir_archscore()
def row(name, moved, want):
    global bad; bad += moved != want; print("ok " if moved == want else "BAD", f"{name:60} {'measured again' if moved else 'kept'}")
def probe(name, do, undo, want=True):
    a = n[0]; do(); _cir_archscore(); moved = n[0] > a; undo(); _cir_archscore(); row(name, moved, want)
def edit(f, t="\n "):
    p = W/f; b = p.read_bytes(); st = p.stat()
    probe("edit " + f, lambda: (p.write_bytes(b + t.encode()), os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))), lambda: p.write_bytes(b))
for f in (P+"coordinator.py", first("translations/*.json"), first("www/*.js"), P+"services.yaml", P+"manifest.json", "tests/structure.py", "tools/audit/archscore/vector.py", "tools/audit/archscore/counters.py", first("*.py")): edit(f)
new = W/P/"review_new.py"; probe("a new module", lambda: new.write_text("x = 1\n"), new.unlink)
old = W/P/"manifest.json"; b = old.read_bytes(); probe("a deleted file", old.unlink, lambda: old.write_bytes(b))
probe("the counters switched off", lambda: os.environ.update(ARCHSCORE_ABLATE="1"), lambda: os.environ.pop("ARCHSCORE_ABLATE"))
rm = W/"README.md"; r = rm.read_bytes(); probe("control: README.md, which it does not read", lambda: rm.write_bytes(r+b"x"), lambda: rm.write_bytes(r), False)
a = n[0]; _cir_archscore(); row("control: no change", n[0] > a, False)
a = n[0]; d = _cir_archscore(); d["n"] = -1; row("a caller that changes its copy leaves the kept one", _cir_archscore()["n"] == -1, False)
print("RESULT key_inputs:", bad, "unexpected")
