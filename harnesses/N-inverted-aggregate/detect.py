#!/usr/bin/env python3
"""D14 detector, class N-inverted-aggregate.

Property: an order-statistic aggregate must select the end of the
distribution its stated intent names (a peak / maximum / highest / top /
largest takes the high end; a minimum / lowest / cheapest / smallest the low).

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 <abs>/detect.py --repo .
Seams (AST, every function in custom_components/):
  keep  - a keep-best update: ``if ... v <op> best[k]...: best[k] = ...``
  call  - ``max(it)`` / ``min(it)`` over ONE iterable argument (two-scalar
          clamps are not aggregates), ``heapq.nlargest/nsmallest``
  slice - ``sorted(x)[...]`` / ``np.sort(x)[...]`` / ``x.sort(reverse=..)``
          followed by a ``[:k]`` slice of the same name.
Selected end: from the operator / call / slice direction (reverse= honoured).
Stated intent: the first source naming exactly one end -- for a call the
assigned target (tuple targets paired element-wise); for a slice the target,
then the function name; for a keep-best also the docstring's first sentence.
Count's key: instance = intent names an end and the code selects the other;
guarded = they agree; unstated = no intent can be read (listed, not counted).
Expected at baseline 20d2f3a9e: instances=0.
"""
import argparse, ast, os, re

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
ap.add_argument("--pkg", default="custom_components")
a = ap.parse_args()
repo = os.path.abspath(a.repo)
HIGH = re.compile(r"(?<![a-z])(peaks?|max|maximum|highest|largest|top|topk|newest|latest|busiest|hottest|warmest|costliest|dearest)(?![a-z])", re.I)
LOW = re.compile(r"(?<![a-z])(min|minimum|lowest|smallest|cheapest|coldest|least|bottom|oldest|earliest)(?![a-z])", re.I)


def words(s):
    return re.sub(r"[_\W]+", " ", s or "")


def end_of(text):
    t = words(text)
    h, l = bool(HIGH.search(t)), bool(LOW.search(t))
    return "high" if h and not l else "low" if l and not h else None


def target_name(node, parents):
    p = parents.get(node)
    while p is not None and not isinstance(p, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.Return, ast.stmt)):
        if isinstance(p, ast.keyword):
            return p.arg or ""
        p = parents.get(p)
    if isinstance(p, ast.Assign):
        if len(p.targets) == 1 and isinstance(p.targets[0], ast.Tuple) and isinstance(p.value, ast.Tuple):
            for t, v in zip(p.targets[0].elts, p.value.elts):
                if v is node or any(m is node for m in ast.walk(v)):
                    return ast.unparse(t)
        return " ".join(ast.unparse(t) for t in p.targets)
    if isinstance(p, (ast.AnnAssign, ast.AugAssign)):
        return ast.unparse(p.target)
    return ""


def intent(tname, f, kind):
    doc = (ast.get_docstring(f) or "").split(".")[0]
    srcs = (tname,) if kind == "call" else (tname, f.name) if kind == "slice" else (tname, f.name, doc)
    for src in srcs:
        e = end_of(src)
        if e:
            return e, src.strip()[:60]
    return None, ""


_SN = {}


def sorted_names(f):
    """Names sorted in place in f by ``x.sort(...)``: name -> reverse flag."""
    if f not in _SN:
        d = {}
        for m in ast.walk(f):
            if isinstance(m, ast.Expr) and isinstance(m.value, ast.Call) and isinstance(m.value.func, ast.Attribute) \
                    and m.value.func.attr == "sort" and isinstance(m.value.func.value, ast.Name):
                d[m.value.func.value.id] = any(k.arg == "reverse" and isinstance(k.value, ast.Constant) and k.value.value
                                               for k in m.value.keywords)
        _SN[f] = d
    return _SN[f]


seams = []
for root, _, files in os.walk(os.path.join(repo, a.pkg)):
    for fn in sorted(files):
        if not fn.endswith(".py"):
            continue
        p = os.path.join(root, fn)
        rel = os.path.relpath(p, repo)
        tree = ast.parse(open(p, encoding="utf-8").read())
        parents = {c: n for n in ast.walk(tree) for c in ast.iter_child_nodes(n)}

        def owner(n):
            q = parents.get(n)
            while q is not None and not isinstance(q, (ast.FunctionDef, ast.AsyncFunctionDef)):
                q = parents.get(q)
            return q

        for n in ast.walk(tree):
            f = owner(n)
            if f is None:
                continue
            sel = tname = kind = None
            if isinstance(n, ast.If):
                body_targets = {ast.unparse(t.value) for s in n.body if isinstance(s, ast.Assign)
                                for t in s.targets if isinstance(t, ast.Subscript)}
                for c in ast.walk(n.test):
                    if isinstance(c, ast.Compare) and len(c.ops) == 1 and isinstance(c.ops[0], (ast.Gt, ast.Lt, ast.GtE, ast.LtE)):
                        l, r = c.left, c.comparators[0]
                        for side, other, flip in ((r, l, False), (l, r, True)):
                            base = side
                            while isinstance(base, ast.Subscript):
                                base = base.value
                            if isinstance(side, ast.Subscript) and ast.unparse(base) in body_targets:
                                gt = isinstance(c.ops[0], (ast.Gt, ast.GtE))
                                sel = "high" if gt != flip else "low"
                                kind, tname = "keep", ast.unparse(base)
                                break
                    if sel:
                        break
            elif isinstance(n, ast.Call):
                fname = n.func.id if isinstance(n.func, ast.Name) else n.func.attr if isinstance(n.func, ast.Attribute) else ""
                if fname in ("max", "min") and len(n.args) == 1 and not isinstance(n.args[0], ast.Starred):
                    sel, kind = ("high" if fname == "max" else "low"), "call"
                elif fname in ("nlargest", "nsmallest"):
                    sel, kind = ("high" if fname == "nlargest" else "low"), "call"
                if sel:
                    tname = target_name(n, parents)
            elif isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Slice) and (
                    isinstance(n.value, ast.Call) or isinstance(n.value, ast.Name) and n.value.id in sorted_names(f)):
                if isinstance(n.value, ast.Name):
                    fname, rev = "sort", sorted_names(f)[n.value.id]
                    c = None
                else:
                    c = n.value
                    fname = c.func.id if isinstance(c.func, ast.Name) else c.func.attr if isinstance(c.func, ast.Attribute) else ""
                    rev = any(k.arg == "reverse" and isinstance(k.value, ast.Constant) and k.value.value for k in c.keywords)
                if fname in ("sorted", "sort") and (c is None or c.args):
                    lo, hi = n.slice.lower, n.slice.upper
                    neg = lambda x: isinstance(x, ast.UnaryOp) and isinstance(x.op, ast.USub)
                    if lo is None and hi is not None and not neg(hi):
                        head = True      # [:k]
                    elif lo is not None and hi is None and neg(lo):
                        head = False     # [-k:]
                    elif lo is None and hi is not None and neg(hi):
                        head = True      # [:-k] drops the top: keeps the low end
                    else:
                        head = None
                    if head is not None:
                        sel = ("low" if head else "high") if not rev else ("high" if head else "low")
                        kind, tname = "slice", target_name(n, parents)
            if sel:
                want, why = intent(tname or "", f, kind)
                status = "unstated" if want is None else ("guarded" if want == sel else "instance")
                seams.append((f"{rel}:{n.lineno}", f.name, kind, f"selects={sel}",
                              f"intent={want or '-'}({why})" if want else "intent=-", status))
for s in seams:
    print("SEAM", *s)
print(f"RESULT seams={len(seams)} instances={sum(s[-1] == 'instance' for s in seams)} "
      f"guarded={sum(s[-1] == 'guarded' for s in seams)} unstated={sum(s[-1] == 'unstated' for s in seams)}")
