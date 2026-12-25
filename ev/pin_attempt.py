"""pin_attempt2.py BASE CUT: inside away.py only. Each function that writes the hub is renamed, and its old name becomes a
``def`` with the same parameters that calls it as ``functools.partial(_call, f)(...)``. Callers are untouched."""
import ast
import shutil
import sys
from pathlib import Path

base, cut = Path(sys.argv[1]), Path(sys.argv[2])
shutil.rmtree(cut, ignore_errors=True)
shutil.copytree(base, cut)
p = cut / "custom_components/heatpump_optimizer/away.py"
src = p.read_text()
tail = "\n\ndef _call(fn, *args, **kw):\n    return fn(*args, **kw)\n"
for f in ast.parse(src).body:
    if isinstance(f, ast.FunctionDef) and f.name in ("apply_setback", "lower_floor", "restore_setback"):
        a = f.args
        assert not a.vararg and not a.kwarg and not a.posonlyargs
        given = [x.arg for x in a.args] + [f"{x.arg}={x.arg}" for x in a.kwonlyargs]
        ret = f" -> {ast.unparse(f.returns)}" if f.returns else ""
        tail += f"\n\ndef {f.name}({ast.unparse(a)}){ret}:\n    return functools.partial(_call, _{f.name})({', '.join(given)})\n"
        src = src.replace(f"def {f.name}(", f"def _{f.name}(", 1)
if "import functools" not in src:
    src = src.replace("from __future__ import annotations\n", "from __future__ import annotations\n\nimport functools", 1)
p.write_text(src + tail)
compile(p.read_text(), "away.py", "exec")
print(tail)
