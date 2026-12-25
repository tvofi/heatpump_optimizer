"""cost.py <root holding null/ and the arms>: lines and branches of the package each arm saves."""
import ast, pathlib, sys
R = pathlib.Path(sys.argv[1])
def m(t):
    n = b = 0
    for p in (R / t / "custom_components/heatpump_optimizer").rglob("*.py"):
        s = p.read_text(); n += s.count("\n")
        b += sum(isinstance(x, (ast.If, ast.IfExp, ast.While, ast.For, ast.comprehension, ast.ExceptHandler)) + (len(x.values) - 1 if isinstance(x, ast.BoolOp) else 0) for x in ast.walk(ast.parse(s)))
    return n, b
z = m("null"); print("arm\tlines_saved\tbranches_saved")
for a in sorted(p.name for p in R.iterdir() if p.name not in ("null", "fall03")):
    x = m(a); print(a, z[0] - x[0], z[1] - x[1], sep="\t")
