#!/usr/bin/env python3
"""Metric: dead_methods and name_kept_members recounted by a second receiver-type engine (annotations, constructors, self).

Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/members.py [--perturb]
Instrumented: tests/structure.py:live_census (its name_kept and dead_methods sets, by class and name).
Perturbation: --perturb adds one method no code names to BoostState: dead rises by 1.
Baseline 9b111749; Linux x86_64. Expected: exact.
"""
import ast
import collections
import pathlib
import re
import sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lib  # noqa: E402
import tables  # noqa: E402
S = lib.S
FN = (ast.FunctionDef, ast.AsyncFunctionDef)
blob = tables.load()
tr = lib.trees()
if "--perturb" in sys.argv:
    next(c for p, t in tr if p.stem == "boost" for c in t.body if getattr(c, "name", "") == "BoostState").body += ast.parse("def zz13(self):\n    return 1\n").body
classes, protocol, parents, members, holders = {}, set(), collections.defaultdict(set), {}, collections.defaultdict(set)
for p, t in tr:
    for c in t.body:
        if isinstance(c, ast.ClassDef):
            classes.setdefault(c.name, []).append((p.stem, c))
            if any("Protocol" in ast.unparse(b) for b in c.bases):
                protocol.add(c.name)
            for f in c.body:
                if isinstance(f, FN):
                    members[(c.name, f.name)] = f
                    holders[f.name].add(c.name)
for n, cs in classes.items():
    for _m, c in cs:
        for b in c.bases:
            last = ast.unparse(b).split("[")[0].split(".")[-1].lstrip("_")
            for k in classes:
                if k.lstrip("_") == last:
                    parents[n].add(k)


def closure(n, edges):
    out, todo = {n}, [n]
    while todo:
        for x in edges.get(todo.pop(), ()):
            if x not in out:
                out.add(x)
                todo.append(x)
    return out


children = collections.defaultdict(set)
for n, ps in parents.items():
    for q in ps:
        children[q].add(n)
family = {n: set().union(*(closure(a, children) for a in closure(n, parents))) for n in classes}


def named(ann):
    """The package classes an annotation names, a string annotation's included."""
    if ann is None:
        return set()
    words = set()
    for n in ast.walk(ann):
        words |= {n.id} if isinstance(n, ast.Name) else {n.attr} if isinstance(n, ast.Attribute) else \
            set(re.findall(r"\w+", n.value)) if isinstance(n, ast.Constant) and isinstance(n.value, str) else set()
    return words & classes.keys()


attr_types, returns = collections.defaultdict(set), collections.defaultdict(set)
for p, t in tr:
    for f in ast.walk(t):
        if isinstance(f, FN):
            returns[f.name] |= named(f.returns)
        if isinstance(f, ast.ClassDef):
            for s in f.body:
                if isinstance(s, ast.AnnAssign) and isinstance(s.target, ast.Name):
                    attr_types[s.target.id] |= named(s.annotation)


def typ(e, env):
    if isinstance(e, ast.Name):
        return env.get(e.id, {e.id} if e.id in classes else set())
    if isinstance(e, ast.Attribute):
        return returns[e.attr] if e.attr in returns and not attr_types[e.attr] else attr_types[e.attr]
    if isinstance(e, ast.Call):
        n = ast.unparse(e.func).split(".")[-1]
        return {n} if n in classes else returns.get(n, set())
    if isinstance(e, (ast.Subscript, ast.Await, ast.NamedExpr, ast.Starred)):
        return typ(e.value, env)
    if isinstance(e, ast.IfExp):
        return typ(e.body, env) | typ(e.orelse, env)
    if isinstance(e, ast.BoolOp):
        return set().union(*(typ(v, env) for v in e.values))
    return set()


loads = []   # (enclosing class or None, enclosing member, name, receiver types)


def walk(n, cls, mem, env):
    if isinstance(n, ast.ClassDef):
        for s in n.body:
            walk(s, n.name, None, {})
        return
    if isinstance(n, FN):
        env = dict(env)
        a = [*n.args.posonlyargs, *n.args.args, *n.args.kwonlyargs]
        for i, x in enumerate(a):
            env[x.arg] = named(x.annotation) or ({cls} if i == 0 and cls and mem is None and not S._is_static(n) else set())
        mem = mem or (n.name if cls else None)
        for _ in range(3):
            for s in ast.walk(n):
                if isinstance(s, ast.Assign) and len(s.targets) == 1:
                    t = s.targets[0]
                    if isinstance(t, ast.Name):
                        env[t.id] = env.get(t.id, set()) | typ(s.value, env)
                    elif isinstance(t, ast.Attribute):
                        attr_types[t.attr] |= typ(s.value, env)
                elif isinstance(s, ast.AnnAssign) and isinstance(s.target, (ast.Name, ast.Attribute)):
                    if isinstance(s.target, ast.Name):
                        env[s.target.id] = named(s.annotation)
                    else:
                        attr_types[s.target.attr] |= named(s.annotation)
                elif isinstance(s, (ast.For, ast.comprehension)) and isinstance(s.target, ast.Name):
                    env[s.target.id] = env.get(s.target.id, set()) | typ(s.iter, env)
    if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load) and n.attr in holders:
        loads.append((cls, mem, n.attr, frozenset(typ(n.value, env))))
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("getattr", "hasattr") and len(n.args) > 1 \
            and isinstance(n.args[1], ast.Constant) and n.args[1].value in holders:
        loads.append((cls, mem, n.args[1].value, frozenset(typ(n.args[0], env))))
    for c in ast.iter_child_nodes(n):
        walk(c, cls, mem, env)


for _round in range(2):          # attribute types found in one pass type the loads of the next
    loads.clear()
    for _p, t in tr:
        walk(t, None, None, {})
HA = lambda c, n: n.startswith("__") or S.is_ha_convention_method(n) or n in S.HA_CONVENTION_NAMES or n in S.HA_ENTITY_METHODS or n.startswith(("async_step_", "_async_update_data"))  # noqa: E731
live = {k for k in members if HA(*k)}
kept_typed = set(live)
grew = True
while grew:
    grew = False
    for cls, mem, name, types in loads:
        if cls and mem and (cls, mem) in members and (cls, mem) not in live:
            continue
        known = types - protocol
        for h in holders[name]:
            k = (h, name)
            hit = not types or bool(types & protocol) or any(h in family[t] for t in known)
            sure = any(h in family[t] for t in known) or len(holders[name]) == 1
            if hit and k not in live:
                live.add(k)
                grew = True
            if hit and sure and k not in kept_typed:
                kept_typed.add(k)
dead = sorted(set(members) - live)
kept = {k for k in live if k not in kept_typed}
want = {(r[1], r[2]) for r in blob["tables"]["name_kept"]}
print("  dead", dead)
print("  kept only by name, only mine", sorted(kept - want))
print("  kept only by name, only ratchet", sorted(want - kept))
proto_rows = {k for k in want if k[0] in protocol}
print("  ratchet rows on a Protocol's own declarations:", len(proto_rows), sorted({k[0] for k in proto_rows}))
lib.result("members", len(members))
lib.result("dead_methods_recount", len(dead))
lib.result("name_kept_recount", len(kept))
lib.result("name_kept_ratchet", len(want))
lib.result("name_kept_in_both", len(kept & want))
lib.result("name_kept_ratchet_protocol_declarations", len(proto_rows))
lib.tail()
