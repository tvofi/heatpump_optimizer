"""Shared part of the per-file harnesses. argv[1] = tree root. Each harness lists rows
(finding line, quoted sentence, check) where check() -> (contradicted: bool, observed: str).
Writes out/res_<file>_<tag>.json with tag = basename of the tree root."""
import ast, importlib, json, logging, os, re, sys, warnings
warnings.simplefilter("ignore"); logging.disable(logging.CRITICAL)
OUT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
TAG = os.path.basename(ROOT)
os.chdir(ROOT)
sys.path[:0] = [ROOT, os.path.join(ROOT, "tests/hastub")]
PKG = "custom_components/heatpump_optimizer"

def path(f):
    return f if "/" in f and not f.startswith("www/") else f"{PKG}/{f}"

def text(f):
    return open(path(f), encoding="utf-8").read()

def mod(name):
    return importlib.import_module("custom_components.heatpump_optimizer." + name)

def norm(s):
    s = re.sub(r"(?m)^\s*(?:#:?|//+|/\*+|\*/|\*(?=\s|$))\s?", " ", s)
    s = re.sub(r":(?:class|func|meth|mod|data|attr):", "", s).replace("`", "").replace('"""', " ").replace("*/", " ")
    s = re.sub(r"(?<!\S)(?:#:?|//)(?!\S)", " ", s)
    return " ".join(s.split())

_N = {}
def present(f, quote):
    if f not in _N:
        _N[f] = norm(text(f))
    return norm(quote) in _N[f]

def _strip(tree):
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            n.body = [s for s in n.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)
                      and isinstance(s.value.value, str))] or [ast.Pass()]
    return tree

def tree(f):
    return _strip(ast.parse(text(f)))

def node(f, qual):
    cur = tree(f)
    for part in qual.split("."):
        cur = next(n for n in ast.walk(cur) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == part)
    return cur

def src(f, qual=None):
    return ast.unparse(tree(f) if qual is None else node(f, qual))

def prodfiles():
    return sorted(f for f in os.listdir(PKG) if f.endswith(".py"))

def calls(name, files=None):
    """(file, enclosing function, lineno) of every call whose callee's last name is `name`."""
    got = []
    for f in files or prodfiles():
        t = ast.parse(text(f))
        def walk(n, fn):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                fn = n.name
            if isinstance(n, ast.Call):
                c = n.func
                last = c.attr if isinstance(c, ast.Attribute) else getattr(c, "id", None)
                if last == name:
                    got.append((f, fn, n.lineno))
            for ch in ast.iter_child_nodes(n):
                walk(ch, fn)
        walk(t, "<module>")
    return got

def run(fid, f, rows):
    out = []
    for row in rows:
        line, quote, check = row[:3]
        kind = row[3] if len(row) > 3 else "text"
        note = row[4] if len(row) > 4 else ""
        r = dict(finding_id=fid, file=os.path.basename(f), line=line, quote=quote, kind=kind, note=note,
                 check=" ".join((check.__doc__ or "").split()))
        if not present(f, quote):
            r.update(present=False, verdict="gone", observed="quote absent")
        else:
            try:
                bad, obs = check()
                r.update(present=True, verdict="false" if bad else "holds", observed=str(obs)[:300])
            except Exception as e:
                r.update(present=True, verdict="unclear", observed=f"harness error {type(e).__name__}: {e}"[:300])
        out.append(r)
    json.dump(out, open(f"{OUT}/res_{os.path.basename(f)}_{TAG}.json", "w"), indent=0)
    c = {}
    for r in out:
        c[r["verdict"]] = c.get(r["verdict"], 0) + 1
    print(fid, os.path.basename(f), TAG, c)
    for r in out:
        if r["verdict"] != "false" or "-v" in sys.argv:
            print("  ", r["line"], r["verdict"], r["observed"][:200])
