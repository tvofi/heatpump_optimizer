import ast, sys, os, subprocess, tempfile, time
from pathlib import Path
root = Path(sys.argv[1]); sys.path.insert(0, str(root/"tests"))
import gate_lock, closure
src = (root/"tests/entities.py").read_text()
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "_gl_lease_hardening")
code = ast.get_source_segment(src, fn)
g = dict(_tempfile=tempfile, _gate_lock=gate_lock, Path=Path, _os=os, _subprocess=subprocess, _time=time, sys=sys, _closure=closure)
exec("from __future__ import annotations\n" + code, g)
t=time.monotonic(); ok, d = g["_gl_lease_hardening"](); print("OK" if ok else "FAIL", d, f"{time.monotonic()-t:.1f}s")
