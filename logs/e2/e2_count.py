import ast, subprocess, sys
from pathlib import Path
S = Path(sys.argv[1])
def br(src):
    n = 0
    for x in ast.walk(ast.parse(src)):
        if isinstance(x, (ast.If, ast.IfExp, ast.For, ast.While, ast.ExceptHandler)): n += 1
        elif isinstance(x, ast.BoolOp): n += len(x.values) - 1
        elif isinstance(x, ast.comprehension): n += 1 + len(x.ifs)
    return n
for t in "b1 b2 b3 b4 b5 b6 b7 b8 b9 b10 m1 m2 m3".split():
    add = rem = b = 0
    for f in (S/t/"custom_components/heatpump_optimizer").glob("*.py"):
        base = S/"base"/f.relative_to(S/t)
        if base.read_text() == f.read_text(): continue
        out = subprocess.run(["git","diff","--no-index","--numstat",str(base),str(f)],capture_output=True,text=True).stdout.split()
        add += int(out[0]); rem += int(out[1]); b += br(base.read_text()) - br(f.read_text())
    print(t, f"+{add} -{rem} net_removed={rem-add} branches_removed={b}")
