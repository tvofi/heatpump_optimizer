#!/usr/bin/env python3
"""D7 M1 probe (non-finding evidence): structure.py's cyclomatic_complexity and span_loc across spellings.

Metric: tests/structure.py:cyclomatic_complexity(fn) and span_loc(fn) on paired synthetic functions that spell
the same decisions differently. A pair that differs is printed DIFF; the harness also reads the tree's own
nested-def double count (a function over cc 15 only because of a nested def it holds).
Run (WT root): PYTHONPATH=tests/hastub python3 harnesses/m1_cc_span_probe.py
Expected at 20d2f3a9e5: RESULT cc_pairs_equal=9/10 (the one DIFF is `case A | B` 1 vs `== or ==` 2, equal to
the `in (A, B)` spelling), span: decorator lines excluded, docstring included; nested_double=1 (plan_slots).
"""
import os
for _p in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_p, "1")
import ast, importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("s", Path("tests/structure.py"))
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)


def cc(src):
    return S.cyclomatic_complexity(ast.parse(src).body[0])


PAIRS = [
    ("if/elif chain vs match",
     "def f(x):\n    if x == 1:\n        return 1\n    elif x == 2:\n        return 2\n    elif x == 3:\n        return 3\n",
     "def f(x):\n    match x:\n        case 1:\n            return 1\n        case 2:\n            return 2\n        case 3:\n            return 3\n"),
    ("loop+if vs comprehension-if",
     "def f(y):\n    out = []\n    for i in y:\n        if i:\n            out.append(i)\n    return out\n",
     "def f(y):\n    return [i for i in y if i]\n"),
    ("and-chain vs nested ifs",
     "def f(a, b, c):\n    if a and b and c:\n        return 1\n",
     "def f(a, b, c):\n    if a:\n        if b:\n            if c:\n                return 1\n"),
    ("inline if vs nested def holding it",
     "def f(a):\n    if a:\n        return 1\n    return 0\n",
     "def f(a):\n    def g():\n        if a:\n            return 1\n        return 0\n    return g()\n"),
    ("ternary vs lambda ternary",
     "def f(a):\n    return 1 if a else 0\n",
     "def f(a):\n    return (lambda: 1 if a else 0)()\n"),
    ("if vs match guard",
     "def f(a, x):\n    if a:\n        return x\n",
     "def f(a, x):\n    match x:\n        case _ if a:\n            return x\n"),
    ("try two handlers vs if/elif",
     "def f(g):\n    try:\n        g()\n    except KeyError:\n        return 1\n    except ValueError:\n        return 2\n",
     "def f(g):\n    r = g()\n    if r == 1:\n        return 1\n    elif r == 2:\n        return 2\n"),
    ("or-default vs ternary",
     "def f(a, b):\n    return a or b\n",
     "def f(a, b):\n    return a if a else b\n"),
    ("assert vs if-raise",
     "def f(a):\n    assert a\n",
     "def f(a):\n    if not a:\n        raise AssertionError\n"),
    ("case A | B vs == or ==",
     "def f(x):\n    match x:\n        case 1 | 2:\n            return 1\n",
     "def f(x):\n    if x == 1 or x == 2:\n        return 1\n"),
]
eq = 0
for name, a, b in PAIRS:
    ca, cb = cc(a), cc(b)
    eq += ca == cb
    print(f"{'same' if ca == cb else 'DIFF'} {name}: {ca} vs {cb}")
print("in-tuple spelling of the last:", cc("def f(x):\n    if x in (1, 2):\n        return 1\n"))
deco = ast.parse("@functools.lru_cache(\n    maxsize=8,\n)\ndef f():\n    '''doc\n\n    more'''\n    return 1\n").body[0]
print(f"span_loc decorated 3-line-decorator fn with 3-line docstring: {S.span_loc(deco)} (def..end; decorator lines excluded)")
nested = 0
for p, t in S.module_trees():
    for f in S.all_functions(t):
        inner = [g for g in ast.walk(f) if g is not f and isinstance(g, (ast.FunctionDef, ast.AsyncFunctionDef))]
        c = S.cyclomatic_complexity(f)
        if c > 15 and any(S.cyclomatic_complexity(g) > 15 for g in inner):
            nested += 1
            print("nested double:", p.name, f.name, c, [(g.name, S.cyclomatic_complexity(g)) for g in inner if S.cyclomatic_complexity(g) > 15])
print(f"RESULT cc_pairs_equal={eq}/{len(PAIRS)} nested_double={nested}")
