#!/usr/bin/env python3
"""N-order-coupling detector (D14, R12 slice 1).

Command (from a tree root):
  PYTHONPATH=tests/hastub python3 harnesses/N-order-coupling/detect.py --repo .

Property: an interval/baseline field consumed destructively (read, then advanced or cleared) by one updater
must have exactly one consumer per cycle; a sibling updater invoked by the same caller that reads the same
field couples correctness to call order (the pre-#2249 fabric learners: the house learner advanced
``_last_house_sample`` near its top, so the lower-floor learner was correct only when called first).
Units, per file: every method of every class (owner variable ``self``) and every module-level function whose
first parameter is self|coord|coordinator|owner (the decomposed coordinator's helpers: owner = that param).
A unit's reads/consumes of field F are its accesses ``<owner>.F``, plus those of the units it calls on the same
owner (``<owner>.m(...)`` or ``f(<owner>, ...)``) down to DEPTH=2 levels. Two callees in different arms of one
``if``/``try`` in the caller are exclusive paths, never siblings.
Seam  = every (caller unit, consumer callee, field F) where the caller invokes the callee and the callee
        consumes F destructively -- reads ``<owner>.F`` and assigns it in its own body -- with F an interval/
        baseline field by name (last|prev|previous|since|baseline|anchor|start|started|pending|window, or
        ending _at/_time).
Count key: instance = another callee of the SAME caller reads F (transitively) -- a sibling consumer of the
        one interval; tagged ``broken`` when the destructive consumer is invoked first in source order,
        ``order-held`` when the sibling reads first. guarded = no sibling reads F (one consumer, or the
        interval is closed once and passed on as a value). Tolerance 0 (a count).
"""
import argparse
import ast
import re
from collections import defaultdict
from pathlib import Path

BASE = re.compile(r"(^|_)(last|prev|previous|since|baseline|anchor|start|started|pending|window)(_|$)|_(at|time)$")
OWNERS = {"self", "coord", "coordinator", "owner"}
#: how many call levels below a callee its reads/consumes are taken from (the fabric close sits two below the
#: caller: _async_learn_interval -> _closed_carrying_lower_zone -> coord._close_fabric_interval)
DEPTH = 2


def units_of(tree):
    out = {}
    for cls in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
        for f in cls.body:
            if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.args.args and f.args.args[0].arg == "self":
                out.setdefault(f.name, (f, "self"))
    for f in tree.body:
        if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.args.args and f.args.args[0].arg in OWNERS:
            out.setdefault(f.name, (f, f.args.args[0].arg))
    return out


def own(n, owner, ctx):
    return isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == owner \
        and isinstance(n.ctx, ctx)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    a = ap.parse_args()
    pdir = Path(a.repo).resolve() / "custom_components" / "heatpump_optimizer"
    seams = inst = 0
    for p in sorted(pdir.glob("*.py")):
        tree = ast.parse(p.read_text(), str(p))
        units = units_of(tree)
        reads, consumes, calls = defaultdict(set), defaultdict(set), {}
        paths = {}
        for name, (f, owner) in units.items():
            first_read, last_write, order = {}, {}, {}
            bp = {}

            def mark(node, path):
                bp[id(node)] = path
                for field, val in ast.iter_fields(node):
                    kids = val if isinstance(val, list) else [val]
                    for k in kids:
                        if isinstance(k, ast.AST):
                            sub = path
                            if isinstance(node, (ast.If, ast.IfExp, ast.Try)) and field in ("body", "orelse", "handlers"):
                                arm = val if isinstance(val, list) else [val]
                                # an arm ending in return/raise ends the caller: what follows the statement
                                # never runs after it (key carries the statement's end line)
                                term = node.end_lineno if arm and isinstance(arm[-1], (ast.Return, ast.Raise)) else 0
                                sub = path + ((id(node), field, term),)
                            mark(k, sub)
            mark(f, ())
            for n in ast.walk(f):
                if own(n, owner, ast.Load):
                    first_read[n.attr] = min(first_read.get(n.attr, 10 ** 9), n.lineno)
                elif own(n, owner, ast.Store):
                    last_write[n.attr] = max(last_write.get(n.attr, 0), n.lineno)
                if isinstance(n, ast.Call):
                    callee = None
                    if own(n.func, owner, ast.Load) and n.func.attr in units:
                        callee = n.func.attr
                    elif isinstance(n.func, ast.Name) and n.func.id in units and n.args \
                            and isinstance(n.args[0], ast.Name) and n.args[0].id == owner:
                        callee = n.func.id
                    if callee and callee != name and callee not in order:
                        order[callee] = (n.lineno, n.col_offset)
                        paths[(name, callee)] = bp.get(id(n), ())
            reads[name] = set(first_read)
            consumes[name] = {x for x, ln in last_write.items() if x in first_read and first_read[x] <= ln
                              and BASE.search(x)}
            calls[name] = order
        # transitive reads over the call graph
        treads = {}

        def closure(u, depth=DEPTH):
            acc = set(reads[u])
            if depth:
                for c in calls.get(u, {}):
                    acc |= closure(c, depth - 1)
            return acc

        tcons = {}

        def cclosure(u, depth=DEPTH):
            acc = set(consumes[u])
            if depth:
                for c in calls.get(u, {}):
                    acc |= cclosure(c, depth - 1)
            return acc

        def exclusive(a, b):
            pa = {k: (fld, t) for k, fld, t in paths[(cname, a)]}
            pb = {k: (fld, t) for k, fld, t in paths[(cname, b)]}
            if any(k in pb and pb[k][0] != v[0] for k, v in pa.items()):
                return True  # different arms of one if/try
            for x, px, y in ((a, pa, pb), (b, pb, pa)):
                other = b if x == a else a
                for k, (fld, t) in px.items():
                    if t and k not in y and order[other][0] > t:
                        return True  # x sits in an arm that returns; other runs only after that statement
            return False

        for cname in units:
            order = calls[cname]
            for m1 in sorted(order, key=order.get):
                for F in sorted(cclosure(m1)):
                    seams += 1
                    sibs = sorted((m2 for m2 in order if m2 != m1 and F in closure(m2) and not exclusive(m1, m2)),
                                  key=order.get)
                    rel = f"custom_components/heatpump_optimizer/{p.name}:{order[m1][0]}"
                    if sibs:
                        inst += 1
                        first = min([m1] + sibs, key=order.get)
                        tag = "broken" if first == m1 else "order-held"
                        print(f"instance {rel} {cname}: {m1} consumes .{F}; sibling(s) {', '.join(sibs)} read it [{tag}]")
                    else:
                        print(f"guarded  {rel} {cname}: {m1} consumes .{F}; no sibling reads it")
    print(f"RESULT seams={seams} instances={inst}")


if __name__ == "__main__":
    main()
