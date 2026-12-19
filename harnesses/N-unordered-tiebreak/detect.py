#!/usr/bin/env python3
"""D14 R12 detector, class N-unordered-tiebreak.

Property: no production result depends on set (hash) iteration order. A
choice or an emitted sequence derived from iterating a set-typed value must
pass through a total order (sorted, an insertion-ordered dict, an int-only
set is still flagged since the type is not visible to the AST) first.

Seam  = one AST site in custom_components/heatpump_optimizer/**/*.py where a
        set-typed expression (set literal/comprehension, set()/frozenset()
        call, a set operator or set method over one, or a local/module name
        bound only to such values or annotated set[..]/frozenset[..]) is
        consumed.
guarded  = consumed by an order-insensitive form: sorted(), len(), any(),
        all(), set()/frozenset(), a set/dict-key membership test, min()/max()
        without key= (a total order on the elements), or a for-loop whose body
        has no order-dependent effect (no return/break/yield, no list
        append/extend/insert, no str +=, no conditional rebinding of a name
        declared outside the loop).
na       = a shape-instance listed in TRIAGE with the reason its order is not
        observable (verified by reading the consumer).
instance = consumed by an order-sensitive form (and not in TRIAGE): min()/max() with key=
        (ties broken by iteration order), next(iter(S)), S.pop(), list(S),
        tuple(S), str.join(S), enumerate(S), a list/generator/dict
        comprehension over S, or a for-loop with an order-dependent body.
Count key: the AST shape of the consumer; the instance list is then
triaged by hand (element type str/enum = hash-seeded; int = stable).
Run (from a tree root):
  python3 <abs>/detect.py --repo <tree>        (PYTHONPATH irrelevant: AST only)
"""
import ast
import os
import sys

args = sys.argv[1:]
REPO = os.path.abspath(args[args.index("--repo") + 1] if "--repo" in args else ".")
BASE = os.path.join(REPO, "custom_components", "heatpump_optimizer")

SET_CALLS = {"set", "frozenset"}
SET_METHODS = {"union", "intersection", "difference", "symmetric_difference"}
SET_OPS = (ast.BitOr, ast.BitAnd, ast.Sub, ast.BitXor)
INSENSITIVE = {"sorted", "len", "any", "all", "set", "frozenset", "sum", "bool"}
SENSITIVE = {"list", "tuple", "enumerate", "iter", "reversed"}


def ann_is_set(a):
    if a is None:
        return False
    s = ast.unparse(a)
    return s.split("[")[0].split(".")[-1] in {"set", "frozenset", "Set", "FrozenSet", "AbstractSet", "MutableSet"}


class Scope:
    def __init__(self, parent=None):
        self.parent = parent
        self.setnames = {}  # name -> True (only set) / False (mixed)

    def is_set(self, n):
        s = self
        while s is not None:
            if n in s.setnames:
                return s.setnames[n]
            s = s.parent
        return False


def collect_bindings(body_nodes, scope, is_set_expr):
    """Two passes so later assignments of other types demote the name."""
    for node in body_nodes:
        for sub in ast.walk(node):
            if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)) and sub is not node:
                pass
            if isinstance(sub, ast.Assign):
                for t in sub.targets:
                    if isinstance(t, ast.Name):
                        v = is_set_expr(sub.value, scope)
                        scope.setnames[t.id] = scope.setnames.get(t.id, v) and v
            elif isinstance(sub, ast.AnnAssign) and isinstance(sub.target, ast.Name):
                v = ann_is_set(sub.annotation) or (sub.value is not None and is_set_expr(sub.value, scope))
                scope.setnames[sub.target.id] = scope.setnames.get(sub.target.id, v) and v
            elif isinstance(sub, ast.arg) and ann_is_set(sub.annotation):
                scope.setnames.setdefault(sub.arg, True)


def is_set_expr(e, scope):
    if isinstance(e, (ast.Set, ast.SetComp)):
        return True
    if isinstance(e, ast.Call):
        f = e.func
        if isinstance(f, ast.Name) and f.id in SET_CALLS:
            return True
        if isinstance(f, ast.Attribute) and f.attr in SET_METHODS and is_set_expr(f.value, scope):
            return True
        fname = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
        return fname in MODULE.get("setfuncs", ())
    if isinstance(e, ast.BinOp) and isinstance(e.op, SET_OPS):
        return is_set_operand(e.left, scope) or is_set_operand(e.right, scope)
    if isinstance(e, ast.Name):
        return scope.is_set(e.id)
    if isinstance(e, ast.Attribute) and isinstance(e.value, ast.Name) and e.value.id == "self":
        return MODULE.get("attrs", {}).get(e.attr, False)
    if isinstance(e, ast.Call):
        return False
    return False


def is_set_operand(e, scope):
    """A dict view in a set operator yields a set too."""
    if isinstance(e, ast.Call) and isinstance(e.func, ast.Attribute) and e.func.attr in ("keys", "items"):
        return True
    return is_set_expr(e, scope)


def loop_order_dependent(loop, outer_names):
    for sub in ast.walk(loop):
        if sub is loop:
            continue
        if isinstance(sub, (ast.Return, ast.Break, ast.Yield, ast.YieldFrom)):
            return "return/break/yield"
        if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) and sub.func.attr in {"append", "extend", "insert", "write", "join"}:
            return f".{sub.func.attr}()"
        if isinstance(sub, ast.AugAssign) and isinstance(sub.op, ast.Add) and isinstance(sub.value, (ast.JoinedStr, ast.Constant)) and isinstance(getattr(sub.value, "value", ""), str):
            return "str +="
        if isinstance(sub, ast.If):
            for s2 in ast.walk(sub):
                if isinstance(s2, ast.Assign):
                    for t in s2.targets:
                        if isinstance(t, ast.Name) and t.id in outer_names:
                            return f"conditional rebinding of {t.id}"
    return None


rows = []
MODULE = {}
SRC = []


def module_facts(tree):
    attrs, funcs = {}, set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and ann_is_set(n.returns):
            funcs.add(n.name)
        tgt = val = ann = None
        if isinstance(n, ast.Assign) and len(n.targets) == 1:
            tgt, val = n.targets[0], n.value
        elif isinstance(n, ast.AnnAssign):
            tgt, val, ann = n.target, n.value, n.annotation
        if isinstance(tgt, ast.Attribute) and isinstance(tgt.value, ast.Name) and tgt.value.id == "self":
            v = ann_is_set(ann) or (val is not None and isinstance(val, (ast.Set, ast.SetComp)) or
                                    (isinstance(val, ast.Call) and isinstance(val.func, ast.Name) and val.func.id in SET_CALLS))
            attrs[tgt.attr] = attrs.get(tgt.attr, v) and v
    MODULE["attrs"], MODULE["setfuncs"] = attrs, funcs


def visit_scope(nodes, scope, rel, src_lines):
    collect_bindings(nodes, scope, is_set_expr)
    assigned_outer = set(scope.setnames) | {
        t.id for n in nodes for s in ast.walk(n) if isinstance(s, ast.Assign) for t in s.targets if isinstance(t, ast.Name)}
    for node in nodes:
        for sub in walk_no_nested(node):
            if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                visit_scope(sub.body + [a for a in sub.args.args + sub.args.kwonlyargs], Scope(scope), rel, src_lines)
                continue
            if isinstance(sub, ast.ClassDef):
                visit_scope(sub.body, Scope(scope), rel, src_lines)
                continue
            check(sub, scope, rel, assigned_outer)


def walk_no_nested(node):
    stack = [node]
    while stack:
        n = stack.pop()
        yield n
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)) and not isinstance(n, ast.Lambda):
            continue  # its body is visited as its own scope
        stack.extend(reversed(list(ast.iter_child_nodes(n))))


# Shape-instances verified by hand as not order-observable, keyed on the file
# and the stripped source line (line numbers move). Each carries its reason;
# a shape-instance not listed here counts as an instance.
TRIAGE = {
    ("custom_components/heatpump_optimizer/coordinator.py",
     "pending = [t for t in self._background_tasks if not t.done()]"):
        "the list only feeds asyncio.wait, which takes a set; nothing reads its order",
    ("custom_components/heatpump_optimizer/debugger.py",
     "for key in cols.keys() | cells.keys():"):
        "appends go to per-key lists; the only order effect is cols' insertion order, "
        "and trace_encode (debugger.py:355) emits sorted(block['cols'].items())",
}


def add(rel, node, kind, verdict, why):
    if verdict == "instance":
        line = SRC[node.lineno - 1].strip()
        if (rel, line) in TRIAGE:
            verdict, why = "na", TRIAGE[(rel, line)]
    rows.append((rel, node.lineno, kind, verdict, why))


def check(sub, scope, rel, outer):
    if isinstance(sub, ast.Call):
        f = sub.func
        name = f.id if isinstance(f, ast.Name) else None
        if name in ("min", "max") and sub.args and is_set_expr(sub.args[0], scope) and len(sub.args) == 1:
            if any(k.arg == "key" for k in sub.keywords):
                add(rel, sub, f"{name}(set, key=)", "instance", "tie on key broken by set order")
            else:
                add(rel, sub, f"{name}(set)", "guarded", "total order on elements")
        elif name == "next" and sub.args and isinstance(sub.args[0], ast.Call) and isinstance(sub.args[0].func, ast.Name) \
                and sub.args[0].func.id == "iter" and sub.args[0].args and is_set_expr(sub.args[0].args[0], scope):
            add(rel, sub, "next(iter(set))", "instance", "arbitrary element")
        elif name in SENSITIVE and sub.args and is_set_expr(sub.args[0], scope):
            if name == "iter" and isinstance(getattr(sub, "_parent", None), ast.Call):
                return
            add(rel, sub, f"{name}(set)", "instance", "sequence in set order")
        elif name in INSENSITIVE and sub.args and is_set_expr(sub.args[0], scope):
            add(rel, sub, f"{name}(set)", "guarded", "order-insensitive consumer")
        elif isinstance(f, ast.Attribute) and f.attr == "join" and sub.args and is_set_expr(sub.args[0], scope):
            add(rel, sub, "str.join(set)", "instance", "text in set order")
        elif isinstance(f, ast.Attribute) and f.attr == "pop" and not sub.args and is_set_expr(f.value, scope):
            add(rel, sub, "set.pop()", "instance", "arbitrary element")
    elif isinstance(sub, (ast.ListComp, ast.GeneratorExp, ast.DictComp)):
        par = getattr(sub, "_parent", None)
        pname = par.func.id if isinstance(par, ast.Call) and isinstance(par.func, ast.Name) else None
        keyed = isinstance(par, ast.Call) and any(k.arg == "key" for k in par.keywords)
        for g in sub.generators:
            if is_set_expr(g.iter, scope):
                kind = type(sub).__name__
                if isinstance(sub, ast.GeneratorExp) and (pname in INSENSITIVE or (pname in ("min", "max") and not keyed)):
                    add(rel, g.iter, f"{kind} over set into {pname}()", "guarded", "order-insensitive consumer")
                elif isinstance(sub, ast.GeneratorExp) and pname in ("min", "max"):
                    add(rel, g.iter, f"{kind} over set into {pname}(key=)", "instance", "tie on key broken by set order")
                else:
                    add(rel, g.iter, f"{kind} over set", "instance", "sequence in set order")
    elif isinstance(sub, ast.SetComp):
        for g in sub.generators:
            if is_set_expr(g.iter, scope):
                add(rel, g.iter, "SetComp over set", "guarded", "result is a set")
    elif isinstance(sub, (ast.For, ast.AsyncFor)) and is_set_expr(sub.iter, scope):
        why = loop_order_dependent(sub, outer)
        if why:
            add(rel, sub, "for over set", "instance", why)
        else:
            add(rel, sub, "for over set", "guarded", "order-insensitive body")


def mark_parents(tree):
    for n in ast.walk(tree):
        for c in ast.iter_child_nodes(n):
            c._parent = n


def main():
    for dp, dn, fn in os.walk(BASE):
        dn[:] = sorted(d for d in dn if d not in ("www", "translations", "__pycache__"))
        for f in sorted(fn):
            if f.endswith(".py"):
                p = os.path.join(dp, f)
                rel = os.path.relpath(p, REPO)
                text = open(p, encoding="utf-8").read()
                SRC[:] = text.splitlines()
                tree = ast.parse(text)
                mark_parents(tree)
                module_facts(tree)
                visit_scope(tree.body, Scope(), rel, None)
    # next(iter(S)) also matches iter(S) via SENSITIVE: drop the inner duplicate
    seen = {}
    for r in rows:
        k = (r[0], r[1])
        if k in seen and seen[k][2] == "next(iter(set))":
            continue
        if k in seen and r[2] == "iter(set)":
            continue
        if r[2] == "iter(set)" and any(x[0] == r[0] and x[1] == r[1] and x[2] == "next(iter(set))" for x in rows):
            continue
        seen[(r[0], r[1], r[2])] = r
    out = sorted(set(seen.values()))
    for rel, ln, kind, verdict, why in out:
        print(f"{verdict:8} {rel}:{ln}  {kind}  ({why})")
    inst = sum(1 for r in out if r[3] == "instance")
    na = sum(1 for r in out if r[3] == "na")
    print(f"RESULT guarded={len(out) - inst - na} not_applicable={na}")
    print(f"RESULT seams={len(out)} instances={inst}")


if __name__ == "__main__":
    main()
