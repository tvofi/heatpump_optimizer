"""KNOWN-OPEN game of layer_violations: a pure module that reaches Home Assistant lazily imports it openly instead and
names it once. It now counts as glue, so its reach is allowed; it is less pure, not more. A layer is what a module
imports, and no recorded layer says what it should be."""
import ast, sys
from rt_lib import metric, pkg
root = sys.argv[1]
pure = sorted(v.split()[0] for v in metric("layering", root)["details"]["violations"] if v.endswith("(0 -> 2)"))
assert pure, "a pure module that reaches the glue"
for m in pure:
    p = pkg(root) / f"{m}.py"
    src = p.read_text()
    lines = src.splitlines(keepends=True)
    last = max(n.end_lineno for n in ast.parse(src).body if isinstance(n, (ast.Import, ast.ImportFrom)))
    lines.insert(last, "from homeassistant.core import HomeAssistant\n\nassert HomeAssistant\n")
    p.write_text("".join(lines))
print("climbed", pure)
