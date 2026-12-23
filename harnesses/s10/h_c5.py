# usage: h_c5.py <tree>  -- own extraction (tokenize for py, line comments/blocks for js) and own splitter.
import ast, io, os, re, sys, tokenize
root = sys.argv[1]
FILES = [".claude/workflows/web-fix-wave.js", "tests/gate_lock.py", "tests/golden.py", "tests/guard_pins.py",
         "tools/plan/replan.py", "tools/policy/check-wave-script.mjs", "tools/policy/policy_lint.mjs", "tools/pr/ci_predict.py"]
def blocks(f):
    s = open(os.path.join(root, f)).read(); out = []
    if f.endswith(".py"):
        for n in ast.walk(ast.parse(s)):
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and ast.get_docstring(n, clean=True):
                out.append((n.body[0].lineno, ast.get_docstring(n, clean=True)))
        cm = [(t.start[0], t.string.lstrip("#:").rstrip()) for t in tokenize.generate_tokens(io.StringIO(s).readline)
              if t.type == tokenize.COMMENT and t.line.strip().startswith("#")]
    else:
        cm = []; inblock = False
        for i, l in enumerate(s.splitlines(), 1):
            x = l.strip()
            if inblock or x.startswith("/*"):
                inblock = "*/" not in x; cm.append((i, x.lstrip("/*").replace("*/", "")))
            elif x.startswith("//"): cm.append((i, x[2:]))
    cur = []
    for i, t in cm:
        if cur and i != cur[-1][0] + 1: out.append((cur[0][0], "\n".join(t for _, t in cur))); cur = []
        cur.append((i, t))
    if cur: out.append((cur[0][0], "\n".join(t for _, t in cur)))
    return out
def sentences(text):
    paras = [[]]
    for l in text.split("\n"):
        x = l.strip()
        if not x: paras.append([]); continue
        if re.match(r"([-*+]\s|\d+[.)]\s|\.\.\.\s|node\s|python3\s)", x) or re.search(r"\S\s{3,}\S", x): paras.append([])
        paras[-1].append(x)
    for p in paras:
        for q in re.split(r"(?<=[.!?])[)\"'`]*\s+(?=[A-Z`(\"'\[0-9#_-])", " ".join(p)):
            n = sum(1 for w in q.split() if re.search(r"[A-Za-z0-9]", w))
            if n: yield n, q
tot = units = 0; mx = (0, "", 0); per = {}
for f in FILES:
    for line, t in blocks(f):
        L = [n for n, q in sentences(t) if n > 40]
        if L:
            units += 1; tot += len(L); per[f] = per.get(f, 0) + 1
            if max(L) > mx[0]: mx = (max(L), f, line)
print("own blocks with a >40-word sentence", units, "sentences", tot, "longest", mx)
print(per)
