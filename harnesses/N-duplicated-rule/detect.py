#!/usr/bin/env python3
"""D14 detector, class N-duplicated-rule (production).

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 harnesses/N-duplicated-rule/detect.py --repo .

Property: one rule is written once. Two functions in custom_components/ whose
WHOLE BODIES are the same rule -- AST-identical after renaming parameters and
locals to positional placeholders (attribute names, globals, constants and
call targets kept), docstring dropped, at least MIN_NODES AST nodes -- are
agreeing copies of one rule with no owner: a later fix to one forks it.
This complements tests/structure.py's `duplication_copies` (2-statement
windows of >= 30 nodes, ratcheted), which cannot see a short rule: a one- or
two-statement body under 30 nodes (an `available` gate, a lookup, a test).

Count's key: SEAM = every function/method with a body of >= MIN_NODES nodes
(a rule-bearing body), listed at its def line; a clone GROUP is the set of
seams sharing a digest; INSTANCE = each member of a group past the first
(the copies that go when the rule takes one owner), so a third copy costs one.
Functions in one class hierarchy overriding a same-named method count too:
an identical override is a copy the base could own.
Static: RESULT thread_factor printed 1.0.
"""
import argparse
import ast
import hashlib
import os
import sys
from collections import defaultdict

MIN_NODES = 20


class _Rename(ast.NodeTransformer):
    def __init__(self, local):
        self.map = {}
        self.local = local

    def _n(self, name):
        if name not in self.local:
            return name
        return self.map.setdefault(name, f"_v{len(self.map)}")

    def visit_Name(self, node):
        return ast.copy_location(ast.Name(id=self._n(node.id), ctx=node.ctx), node)

    def visit_arg(self, node):
        return ast.copy_location(ast.arg(arg=self._n(node.arg), annotation=None), node)


def _locals(fn):
    names = {a.arg for a in ast.walk(fn.args) if isinstance(a, ast.arg)}
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            names.add(n.id)
    return names


def body_of(fn):
    body = list(fn.body)
    if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
            and isinstance(body[0].value.value, str):
        body = body[1:]
    return body


def digest(fn):
    body = body_of(fn)
    if not body:
        return None, 0
    nodes = sum(1 for s in body for _ in ast.walk(s))
    mod = ast.Module(body=[_Rename(_locals(fn)).visit(ast.parse(ast.unparse(s)).body[0]) for s in body],
                     type_ignores=[])
    # parameters count as part of the rule's shape (arity), names do not
    sig = len(fn.args.args) + len(fn.args.kwonlyargs)
    return hashlib.sha1((str(sig) + ast.dump(mod, annotate_fields=False)).encode()).hexdigest(), nodes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    args = ap.parse_args()
    root = os.path.join(args.repo, "custom_components")
    groups = defaultdict(list)
    seams = []
    for dp, _dn, fns in sorted(os.walk(root)):
        for f in sorted(fns):
            if not f.endswith(".py"):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, args.repo)
            try:
                tree = ast.parse(open(p, encoding="utf-8").read(), p)
            except SyntaxError as e:
                print(f"PARSE-ERROR {rel}: {e}", file=sys.stderr)
                continue
            for fn in ast.walk(tree):
                if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                d, nodes = digest(fn)
                if d is None or nodes < MIN_NODES:
                    continue
                key = (rel, fn.lineno, fn.name)
                seams.append(key)
                groups[d].append(key)
    copy_of = {}
    for d, members in groups.items():
        if len(members) > 1:
            first, *rest = sorted(members)
            for m in rest:
                copy_of[m] = first
    inst = 0
    for key in sorted(seams):
        rel, line, name = key
        if key in copy_of:
            inst += 1
            o = copy_of[key]
            print(f"SEAM {rel}:{line} {name} instance copy-of {o[0]}:{o[1]} {o[2]}")
        else:
            print(f"SEAM {rel}:{line} {name} guarded")
    print("RESULT thread_factor=1.0")
    print(f"RESULT groups={sum(1 for m in groups.values() if len(m) > 1)}")
    print(f"RESULT seams={len(seams)} instances={inst}")


if __name__ == "__main__":
    main()
