"""What each part of a batch renamed, removed or re-signed, and who still uses the old form in the combined tree.

usage: comb.py <combined> <part>...   (run in the repository; each part is read against its merge base with origin/main,
and every reference is also looked for in the parts, so only what the combination itself breaks is listed)
"""
import ast, re, subprocess, sys
from collections import defaultdict
from functools import lru_cache
import builtins, functools
print = functools.partial(builtins.print, flush=True)
_AST = {}


def parse(s):
    k = hash(s)
    if k not in _AST:
        _AST[k] = ast.parse(s)
    return _AST[k]


PKG = "custom_components/heatpump_optimizer/"


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout


def tree(sha):
    names = [f for f in git("ls-tree", "-r", "--name-only", sha).split("\n") if f.endswith(".py") and (f.startswith(PKG) or re.match(r"(tests/[^/]+|dev/audit/harnesses/[^/]+|tools/audit/.*)\.py$", f))]
    p = subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    out, _ = p.communicate("".join(f"{sha}:{f}\n" for f in names).encode())
    res, i = {}, 0
    for f in names:
        j = out.index(b"\n", i); size = int(out[i:j].split()[2]); res[f] = out[j + 1:j + 1 + size].decode("utf-8", "replace"); i = j + 2 + size
    return res


def defs(files):
    d = {}
    for f, src in files.items():
        if not f.startswith(PKG): continue
        try: t = parse(src)
        except SyntaxError as e: print("SYNTAX", f, e); continue
        mod = f[len(PKG):-3].replace("/", ".")
        def walk(body, pre):
            for n in body:
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)): d[(mod, pre + n.name)] = ("async " if isinstance(n, ast.AsyncFunctionDef) else "") + ast.unparse(n.args) + " -> " + (ast.unparse(n.returns) if n.returns else "")
                elif isinstance(n, ast.ClassDef):
                    d[(mod, pre + n.name)] = "class"; walk(n.body, pre + n.name + ".")
                elif isinstance(n, ast.Assign):
                    for x in n.targets:
                        if isinstance(x, ast.Name): d[(mod, pre + x.id)] = "= " + ast.unparse(n.value)[:200]
                elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name): d[(mod, pre + n.target.id)] = "= " + (ast.unparse(n.value)[:200] if n.value else "") + " : " + ast.unparse(n.annotation)
                elif isinstance(n, (ast.Import, ast.ImportFrom)):
                    for a in n.names: d[(mod, pre + (a.asname or a.name).split(".")[0])] = "import"
                elif isinstance(n, (ast.If, ast.Try)): walk(n.body, pre); walk(getattr(n, "orelse", []), pre); [walk(h.body, pre) for h in getattr(n, "handlers", [])]
        walk(t.body, "")
    return d


_USES = {}


def uses(files):
    out = defaultdict(set)
    for f, s in files.items():
        k = (f, hash(s))
        if k not in _USES: _USES[k] = uses1({f: s})
        for a, b in _USES[k].items(): out[a] |= b
    return out


def uses1(files):
    """(file, alias module, attr) for every module attribute used through an import alias, imported names, and 'file.py::name' strings."""
    out = defaultdict(set)
    for f, src in files.items():
        try: t = parse(src)
        except SyntaxError: continue
        al = {}
        for n in ast.walk(t):
            if isinstance(n, ast.ImportFrom):
                m = (n.module or "")
                base = re.sub(r"^(custom_components\.)?heatpump_optimizer\.?", "", m) if "heatpump_optimizer" in m else (m if n.level and f.startswith(PKG) else None)
                if base is None: continue
                for a in n.names:
                    if base: out[(base, a.name)].add((f, n.lineno))
                    else: al[a.asname or a.name] = a.name
            elif isinstance(n, ast.Import):
                for a in n.names:
                    m = re.match(r"(custom_components\.)?heatpump_optimizer\.(\w+)$", a.name)
                    if m and a.asname: al[a.asname] = m[2]
        for n in ast.walk(t):
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in al: out[(al[n.value.id], n.attr)].add((f, n.lineno))
            elif isinstance(n, ast.Constant) and isinstance(n.value, str):
                for m in re.finditer(r"\b(\w+)\.py::([\w.]+)", n.value): out[(m[1], m[2])].add((f, n.lineno))
    return out


comb, *parts = sys.argv[1:]
C = tree(comb); CD = defs(C); CU = uses(C)
mods = {m for m, _ in CD}
pdefs, removed, resig = {}, [], []
missing = {}
def miss(D, U):
    ms = {m for m, _ in D}
    leaf = {(m, q.split(".")[-1]) for m, q in D}
    return {(k, f) for k, v in U.items() if k[0] in ms and k not in D and k not in leaf for f, _ in v}
cm = miss(CD, CU)
for p in parts:
    T = tree(p); D = defs(T); cm -= miss(D, uses(T)); pdefs[p] = D
    B = defs(tree(git("merge-base", "origin/main", p).strip()))
    for k in B:
        if k not in D: removed.append((p, k))
        elif B[k] != D[k] and D[k] != "import" and B[k] != "import": resig.append((p, k, B[k], D[k]))
print("## references that no part misses but the combination does"); [print(" ", k, f) for k, f in sorted(cm)]
print("## removed by a part, with a name still used in the combined tree")
text = {f: s for f, s in C.items()}
seen = set()
index = defaultdict(list)
for f, s in text.items():
    for i, line in enumerate(s.split("\n"), 1):
        for w in set(re.findall(r"\w+", line)): index[w].append(f"{f}:{i}")
for p, (m, q) in removed:
    n = q.split(".")[-1]
    if (m, q) in seen or (m, q) in CD:
        if (m, q) in CD and (m, q) not in seen: print("  BACK", p[:8], m, q); seen.add((m, q))
        continue
    seen.add((m, q))
    hits = index.get(n, [])
    if n.startswith("__") or not hits: continue
    print("  ", p[:8], m, q, len(hits), hits[:6])
print("## signatures, defaults and constants changed by a part")
seen = set()
for p, k, a, b in resig:
    if (k, b) in seen: continue
    seen.add((k, b)); flag = "" if CD.get(k) == b else "   COMBINED HAS " + str(CD.get(k))
    print("  ", p[:8], ".".join(k), "\n      was", a, "\n      now", b, flag)
