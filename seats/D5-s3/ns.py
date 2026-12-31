"""Namespace the unit checks are evaluated in: code only, never comment text."""
import ast, functools, importlib, os, pathlib, re, sys
ROOT = pathlib.Path(os.environ.get("D5_ROOT", pathlib.Path(__file__).resolve().parents[6]))
for p in (ROOT, ROOT / "tests" / "hastub"):
    sys.path.insert(0, str(p))
PKG = "custom_components.heatpump_optimizer"

def _path(f):
    if "/" in f:
        return ROOT / f
    return ROOT / "custom_components/heatpump_optimizer" / (f if f.endswith(".py") else f + ".py")

def _strip(tree):
    for n in ast.walk(tree):
        b = getattr(n, "body", None)
        if isinstance(b, list) and b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str):
            n.body = b[1:] or [ast.Pass()]
    return tree

@functools.lru_cache(None)
def tree(f):
    """AST of a file with docstrings removed (comments never enter an AST)."""
    return _strip(ast.parse(_path(f).read_text()))

@functools.lru_cache(None)
def code(f, sym=None):
    """Normalised source (ast.unparse) of a file, or of 'func' / 'Class' / 'Class.method' / 'NAME'."""
    node = tree(f)
    if sym:
        for part in sym.split("."):
            for n in ast.walk(node):
                if n is node: continue
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == part: break
                if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == part for t in n.targets): break
                if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.target.id == part: break
            else:
                raise LookupError(f"{f}:{sym}")
            node = n
    return ast.unparse(node)

def has(f, sym, *pats):
    """True when every regex matches the code of f:sym (sym None = whole file)."""
    return all(re.search(p, code(f, sym), re.S) for p in pats)

def hasnt(f, sym, *pats):
    return not any(re.search(p, code(f, sym), re.S) for p in pats)

def order(f, sym, *pats):
    """True when the regexes match in this order in the code."""
    s, at = code(f, sym), 0
    for p in pats:
        m = re.compile(p, re.S).search(s, at)
        if not m: return False
        at = m.end()
    return True

def mod(f):
    return importlib.import_module(PKG if f in ("", "__init__") else f"{PKG}.{f}")

def C(name, f="const"):
    return getattr(mod(f), name)

@functools.lru_cache(None)
def _files():
    return [p for p in (ROOT / "custom_components/heatpump_optimizer").glob("[!.]*.py")]

def users(pat):
    """Sorted production modules whose code matches the regex."""
    return sorted(p.stem for p in _files() if re.search(pat, code(p.name)))

def exists(rel):
    return (ROOT / rel).exists()
