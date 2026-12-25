import ast, json, pathlib, sys, io, tokenize
W = pathlib.Path("A4/wt")
def code_lines(src):
    skip = set()
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str):
            skip |= set(range(n.lineno, n.end_lineno + 1))
    return sum(1 for i, l in enumerate(src.split("\n"), 1) if i not in skip and l.strip() and not l.strip().startswith("#"))
def br(src):
    t = 0
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, (ast.If, ast.IfExp)): t += 1
        elif isinstance(n, ast.BoolOp): t += len(n.values) - 1
    return t
for p in sorted(pathlib.Path(".").glob("*.py-patch.json")):
    e = json.loads(p.read_text()); e = e if isinstance(e, list) else [e]
    fs = {}
    for x in e:
        fs.setdefault(x["file"], (W / x["file"]).read_text())
    l = b = 0
    for f, src in fs.items():
        new = src
        for x in e:
            if x["file"] == f: new = new.replace(x["old"], x["new"])
        l += code_lines(src) - code_lines(new); b += br(src) - br(new)
    print(p.name.split(".")[0], "lines", l, "branches", b)
