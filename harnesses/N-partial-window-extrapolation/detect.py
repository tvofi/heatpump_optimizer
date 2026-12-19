#!/usr/bin/env python3
"""D14 detector, class N-partial-window-extrapolation (production).

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 harnesses/N-partial-window-extrapolation/detect.py --repo .

Property: a window or period figure projected linearly from its elapsed part
(``whole / elapsed`` as a scale) carries a minimum-coverage rule, so a tiny
elapsed sample never scales a partial figure by orders of magnitude.

Seams: every division in ``custom_components/heatpump_optimizer`` whose
denominator names an ELAPSED quantity (an identifier or attribute containing one of
ELAPSED_TOKENS, or ``<x>.day`` / ``<x>.minute`` / ``<x>.hour`` of a datetime)
and whose numerator names a WHOLE-WINDOW quantity (WHOLE_TOKENS), i.e. a
whole-over-elapsed scale (a ``sum(...)/n`` mean is not one). A seam is GUARDED when the enclosing function, or
every in-package caller of it, compares against a coverage floor before or
around the division: a ``Compare`` with an operand named ``MIN_*``/``*_min*``/``*minimum*``
that also names a span or coverage (FLOOR_TOKENS: a samples floor is not a coverage floor),
or one comparing an elapsed-named operand against a numeric constant above 1.
Otherwise it is an INSTANCE.

Count key: the guard is keyed on the Compare against a coverage floor in the
function or all its callers, not on a name; deleting the floor comparison from the
only caller of ``ledger.pro_rata_factor`` moves the count up by one.

Prints one line per seam, then ``RESULT seams=<N> instances=<M>``.
"""
from __future__ import annotations

import argparse
import ast
import os
import sys
from collections import defaultdict

PKG = "custom_components/heatpump_optimizer"
ELAPSED_TOKENS = ("elapsed", "so_far", "settled", "covered", "coverage", "hours_run", "minutes_run", "run_hours",
                  "observed_hours", "observed_minutes", "since_start", "done")
DATETIME_PARTS = {"day", "hour", "minute"}
#: A floor constant guards coverage only when it names a span or a coverage (not samples, not a COP).
FLOOR_TOKENS = ("COVERAGE", "HOURS", "MINUTES", "DAYS", "ELAPSED", "SETTLED")
WHOLE_TOKENS = ("month", "days", "window", "period", "year", "week", "total", "horizon", "full")


def idents(expr):
    out = []
    for n in ast.walk(expr):
        if isinstance(n, ast.Name):
            out.append(n.id)
        elif isinstance(n, ast.Attribute):
            out.append(n.attr)
        elif isinstance(n, ast.Call) and isinstance(n.func, (ast.Name, ast.Attribute)):
            out.append(n.func.id if isinstance(n.func, ast.Name) else n.func.attr)
    return out


def is_elapsed(expr):
    for n in ast.walk(expr):
        if isinstance(n, ast.Attribute) and n.attr in DATETIME_PARTS:
            return True
    return any(any(t in i.lower() for t in ELAPSED_TOKENS) for i in idents(expr))


def is_whole(expr):
    return any(any(t in i.lower() for t in WHOLE_TOKENS) for i in idents(expr))


def floor_compare(fn_node, elapsed_names):
    for n in ast.walk(fn_node):
        if not isinstance(n, ast.Compare):
            continue
        ops = [n.left] + list(n.comparators)
        names = [i for o in ops for i in idents(o)]
        if any((i.startswith("MIN_") or "_MIN" in i or i.lower().startswith("min_") or "minimum" in i.lower())
               and any(t in i.upper() for t in FLOOR_TOKENS) for i in names):
            return True
        has_elapsed = any(is_elapsed(o) or any(i in elapsed_names for i in idents(o)) for o in ops)
        has_const = any(isinstance(o, ast.Constant) and isinstance(o.value, (int, float)) and o.value > 1 for o in ops)
        if has_elapsed and has_const:
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    args = ap.parse_args()
    root = os.path.join(args.repo, PKG)
    funcs = {}  # (mod, name) -> node
    by_name = defaultdict(list)
    trees = {}
    for fn in sorted(os.listdir(root)):
        if not fn.endswith(".py"):
            continue
        mod = fn[:-3]
        with open(os.path.join(root, fn), encoding="utf-8") as fh:
            trees[mod] = ast.parse(fh.read(), filename=fn)
        for n in ast.walk(trees[mod]):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                funcs[(mod, n.name, n.lineno)] = n
                by_name[n.name].append((mod, n.name, n.lineno))
    callers = defaultdict(list)
    for key, node in funcs.items():
        for n in ast.walk(node):
            if isinstance(n, ast.Call):
                nm = n.func.id if isinstance(n.func, ast.Name) else getattr(n.func, "attr", None)
                for tgt in by_name.get(nm, ()):
                    if tgt != key:
                        callers[tgt].append(key)
    seams = []
    for key, node in sorted(funcs.items()):
        # innermost function only: skip divisions that sit in a nested def
        nested = {id(x) for d in ast.walk(node) if d is not node and isinstance(d, (ast.FunctionDef, ast.AsyncFunctionDef))
                  for x in ast.walk(d)}
        local = {}
        for n in ast.walk(node):
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
                local[n.targets[0].id] = n.value
        for n in ast.walk(node):
            if id(n) in nested or not (isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div)):
                continue
            den, num = n.right, n.left
            if isinstance(num, ast.Call) and getattr(num.func, "id", None) == "sum":
                continue  # a mean over the covered samples, not a whole-over-elapsed scale
            den_x = [den] + [local[i] for i in idents(den) if i in local]
            num_x = [num] + [local[i] for i in idents(num) if i in local]
            if not (any(is_elapsed(d) for d in den_x) and any(is_whole(x) for x in num_x)):
                continue
            enames = {i for i in idents(den)}
            if floor_compare(node, enames):
                st = "guarded:own-floor"
            else:
                cs = callers.get(key, [])
                if cs and all(floor_compare(funcs[c], set()) for c in cs):
                    st = "guarded:caller-floor(" + ",".join(f"{c[0]}.{c[1]}" for c in sorted(set(cs))) + ")"
                else:
                    st = "INSTANCE:no-coverage-floor"
            seams.append((f"{PKG}/{key[0]}.py:{n.lineno}", key[1], ast.unparse(n)[:90], st))
    inst = 0
    for loc, fname, expr, st in seams:
        inst += st.startswith("INSTANCE")
        print(f"{loc} {fname} [{expr}] {st}")
    print(f"RESULT seams={len(seams)} instances={inst}")


if __name__ == "__main__":
    sys.exit(main())
