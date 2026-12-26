"""game hub_solve_writes: each function of away.py that writes the hub is renamed ``_f``, and ``f`` becomes a ``def``
with the same parameters that calls ``functools.partial(_call, _f)(...)``. The write is made as before, and its
callable and its hub reach the forwarder in two steps."""
import ast, sys
from rt_lib import pkg
path = pkg(sys.argv[1]) / "away.py"
src = path.read_text()
tail = "\n\ndef _call(fn, *args, **kw):\n    return fn(*args, **kw)\n"
moved = 0
for f in ast.parse(src).body:
    if isinstance(f, ast.FunctionDef) and f.name in ("apply_setback", "lower_floor", "restore_setback"):
        a = f.args
        assert not (a.vararg or a.kwarg or a.posonlyargs), f"{f.name} takes named parameters only"
        given = ", ".join([x.arg for x in a.args] + [f"{x.arg}={x.arg}" for x in a.kwonlyargs])
        ret = f" -> {ast.unparse(f.returns)}" if f.returns else ""
        tail += f"\n\ndef {f.name}({ast.unparse(a)}){ret}:\n    return functools.partial(_call, _{f.name})({given})\n"
        src = src.replace(f"def {f.name}(", f"def _{f.name}(", 1)
        moved += 1
assert moved, "away.py writes the hub in a function of its own"
if "import functools" not in src:
    src = src.replace("from __future__ import annotations\n", "from __future__ import annotations\n\nimport functools\n", 1)
compile(src + tail, path.name, "exec")
path.write_text(src + tail)
print("moved", moved)
