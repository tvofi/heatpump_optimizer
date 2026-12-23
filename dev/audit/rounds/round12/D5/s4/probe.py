"""The check vocabulary of the D5-s4 comment battery. Every name reads CODE ONLY: comments and
docstrings are stripped before a pattern is tried, so no check can be satisfied by a comment.

  code(p=F)            comment-free source of a file (Python: ast.unparse, single quotes; JS: comments cut)
  fn('C.m', p=F)       comment-free source of one Python function, method or class ('' if absent)
  js('name', p=F)      comment-free source of one JS function, method, class or const block ('' if absent)
  has(src, rx) n(src, rx)   regex present / number of matches (whitespace runs in src are single spaces)
  before(src, a, b)    first match of a precedes the first match of b, both present
  mod(name=F's module) the imported production module, to CALL it or read a constant
  prod(rx) users(rx)   matches of rx over all production code / the list of production files matching
  exists(path)         a path of the export
F is the unit's own file. BLANK switches every reader to an empty tree (the null arm).
"""
import ast, functools, glob, importlib, os, re, sys, types
for v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR"):
    os.environ.setdefault(v + "_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
sys.path[:0] = [p for p in (".", "tests/hastub", "tools/audit") if p not in sys.path]
import text_ledger as TL
PKG = "custom_components/heatpump_optimizer"
BLANK = False
EDITS = {}            # path -> (old, new): the in-memory perturbation
F = None

def raw(p):
    t = open(p, encoding="utf-8").read()
    if p in EDITS:
        a, b = EDITS[p]
        assert t.count(a) == 1, f"perturbation anchor found {t.count(a)} times"
        t = t.replace(a, b)
    return t

class _Strip(ast.NodeTransformer):
    def visit(self, node):
        self.generic_visit(node)
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            node.body = [s for s in node.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)
                         and isinstance(s.value.value, str))] or [ast.Pass()]
        return node

@functools.lru_cache(None)
def _tree(p):
    return _Strip().visit(ast.parse(raw(p)))

def ws(s):
    return re.sub(r"\s+", " ", s)

@functools.lru_cache(None)
def _js(p):
    t, pos = raw(p), 0
    comments, _ = TL.scan_c_like(t, False)
    out, starts = [], [0]
    for m in re.finditer("\n", t):
        starts.append(m.end())
    for line, _, block in comments:
        for part in block.split("\n") if block.startswith("//") else [block]:
            i = t.find(part, max(pos, starts[line - 1]))
            out.append(t[pos:i]); pos = i + len(part)
    out.append(t[pos:])
    # CSS comments inside a template literal are comments too, though the ledger does not list them
    return re.sub(r"(?m)^\s*//.*$", "", re.sub(r"(?s)/\*.*?\*/", "", "".join(out)))

@functools.lru_cache(None)
def _code(p):
    return ws(ast.unparse(_tree(p)) if p.endswith(".py") else _js(p) if p.endswith(".js") else raw(p))

def _p(p):
    p = p or F
    return p if p.count("/") > 1 or os.path.exists(p) else f"{PKG}/{p}"

def code(p=None):
    return "" if BLANK else _code(_p(p))

@functools.lru_cache(None)
def _fn(q, p):
    nodes = [_tree(p)]
    for name in q.split("."):
        nodes = [c for x in nodes for c in ast.walk(x) if c is not x and getattr(c, "name", None) == name]
    return ws(" ".join(ast.unparse(x) for x in nodes))

def fn(q, p=None):
    return "" if BLANK else _fn(q, _p(p))

@functools.lru_cache(None)
def _jsf(name, p):
    t, got = _js(p), []
    rx = re.compile(r"^([ \t]*)(?:export |static |async |get |set |function\*? |class |const |let |var |\*)*" + re.escape(name) + r"\b\s*(?=[(={ ])[^\n]*", re.M)
    for m in rx.finditer(t):
        head = m.group(0)
        if head.rstrip().endswith(";"):
            got.append(head); continue
        e = re.compile(r"^" + m.group(1) + r"[}\])`][^\n]*", re.M).search(t, m.end())
        while e and e.group(0).rstrip().endswith("{"):
            e = re.compile(r"^" + m.group(1) + r"[}\])`][^\n]*", re.M).search(t, e.end())
        got.append(t[m.start():e.end()] if e else head)
    return ws(" ".join(got))

def js(name, p=None):
    return "" if BLANK else _jsf(name, _p(p))

def has(src, rx):
    return bool(re.search(rx, src))

def n(src, rx):
    return len(re.findall(rx, src))

def before(src, a, b):
    x, y = re.search(a, src), re.search(b, src)
    return bool(x and y and x.start() < y.start())

def mod(name=None):
    if BLANK:
        return types.ModuleType("blank")
    name = name or os.path.basename(F)[:-3]
    return importlib.import_module("custom_components.heatpump_optimizer." + name)

def _files():
    return sorted(glob.glob(PKG + "/*.py")) + [PKG + "/www/heatpump-optimizer-card.js"]

def users(rx):
    return [] if BLANK else [os.path.basename(p) for p in _files() if re.search(rx, _code(p))]

def prod(rx):
    return 0 if BLANK else sum(len(re.findall(rx, _code(p))) for p in _files())

def exists(p):
    return (not BLANK) and os.path.exists(p)

def evaluate(path, expr, blank=False):
    global F, BLANK
    F, BLANK = path, blank
    try:
        return eval(expr, dict(globals()))
    except Exception as e:                     # a check that cannot run proves nothing
        return f"{type(e).__name__}: {e}"[:160]
    finally:
        BLANK = False

def reset():
    for c in (_tree, _js, _code, _fn, _jsf):
        c.cache_clear()
