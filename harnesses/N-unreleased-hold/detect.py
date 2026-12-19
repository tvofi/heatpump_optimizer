#!/usr/bin/env python3
"""D14 detector, class N-unreleased-hold (production).

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 harnesses/N-unreleased-hold/detect.py --repo .

Property: every actuator write the optimizer issues must have a release owner,
so that on Off, unload, removal or a stale plan the device does not keep the
optimizer's last write. Structurally: every call path from a root of the
package down to an actuator write primitive passes a function that arms the
off_restore release (``off_restore.async_arm``) before writing, or is itself a
release/restore path (registered with ``off_restore.register_consumer`` /
``register_release`` / ``Restorer(...)``, defined in ``off_restore.py`` or named
``release*`` / ``*restore*``), or belongs to a class that owns its own release
writer (a ``release*`` method calling the same leaf writer).

Count key: a SEAM is one (leaf write site, terminal function) pair: the walk
up the name-resolved call+reference graph from each actuator write primitive
stops at the first function that arms, releases, is user-confirmed (a Repairs /
Config / Options flow, not a hold) or is listed in DECLARED_BASELINE (a write
whose value is the install's declared baseline), and otherwise at a root with
no callers. A seam ending at an unarmed root is an INSTANCE. The count moves when an
``async_arm`` call is removed from (or added to) a write path, not when an entity
attribute is relabelled.

Primitive writes: ``<x>.services.async_call(domain, service, ...)`` whose
service literal is not a read service (``get_forecasts`` etc.), and calls of a
class attribute that a constructor received ``hass.services.async_call`` into.

Prints one line per seam, then ``RESULT seams=<N> instances=<M>``.
"""
from __future__ import annotations

import argparse
import ast
import os
import sys
from collections import defaultdict

PKG = "custom_components/heatpump_optimizer"
READ_SERVICES = {"get_forecasts", "process", "generate_data", "get_events", "reload", "create", "dismiss"}
USER_FLOW_BASES = {"RepairsFlow", "ConfirmRepairFlow", "ConfigFlow", "OptionsFlow", "OptionsFlowWithReload"}
#: Writes whose value is the install's declared baseline, not an optimizer hold.
#: supply_hold.return_heating writes the heating counterpart of a cooling mode on an
#: install declared to have no cooling circuit: the device's own baseline (n/a).
DECLARED_BASELINE = {("supply_hold", "return_heating")}
ARM_NAMES = {"async_arm"}
REGISTER_NAMES = {"register_consumer", "register_release", "Restorer"}


IMPORTS = {}
NON_ACTUATOR_DOMAINS = {"ai_task", "conversation", "weather", "persistent_notification", "notify", "system_log", "logbook"}


class Fn:
    def __init__(self, mod, qual, node, cls, cls_bases, parent):
        self.mod, self.qual, self.node, self.cls, self.cls_bases, self.parent = mod, qual, node, cls, cls_bases, parent
        self.name = node.name
        self.refs = []          # (kind, name, base) references made in own body (not nested defs)
        self.prims = []         # lineno of primitive write calls
        self.arms = False

    @property
    def key(self):
        return (self.mod, self.qual)


def own_nodes(fn_node):
    """Walk a function body without descending into nested defs/classes (lambdas included)."""
    stack = list(ast.iter_child_nodes(fn_node))
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        yield n
        stack.extend(ast.iter_child_nodes(n))


def is_services_async_call(expr):
    return isinstance(expr, ast.Attribute) and expr.attr == "async_call" and isinstance(expr.value, ast.Attribute) \
        and expr.value.attr == "services"


def load(repo):
    root = os.path.join(repo, PKG)
    mods = {}
    for fname in sorted(os.listdir(root)):
        if fname.endswith(".py"):
            with open(os.path.join(root, fname), encoding="utf-8") as fh:
                mods[fname[:-3]] = ast.parse(fh.read(), filename=fname)
    return mods


def collect(mods):
    fns = {}
    imports = {}  # mod -> {local name: (target mod, target name or None for module)}
    for mod, tree in mods.items():
        imp = {}
        for n in tree.body:
            if isinstance(n, ast.ImportFrom) and n.level >= 1:
                for a in n.names:
                    if n.module is None:
                        imp[a.asname or a.name] = (a.name, None)
                    else:
                        imp[a.asname or a.name] = (n.module.split(".")[-1], a.name)
        imports[mod] = imp

        def visit(body, prefix, cls, bases, parent):
            for n in body:
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    f = Fn(mod, prefix + n.name, n, cls, bases, parent)
                    fns[f.key] = f
                    visit(n.body, prefix + n.name + ".", cls, bases, f.key)
                elif isinstance(n, ast.ClassDef):
                    b = {getattr(x, "id", getattr(x, "attr", "")) for x in n.bases}
                    visit(n.body, prefix + n.name + ".", n.name, b, parent)
                elif isinstance(n, (ast.If, ast.Try, ast.With, ast.AsyncWith)):
                    visit(getattr(n, "body", []) + getattr(n, "orelse", []) + getattr(n, "finalbody", []), prefix, cls, bases, parent)
        visit(tree.body, "", None, set(), None)
    return fns, imports


def injected_service_attrs(mods, fns):
    """Class name -> attribute names holding ``hass.services.async_call``."""
    out = defaultdict(set)
    classes = defaultdict(dict)
    for mod, tree in mods.items():
        for n in ast.walk(tree):
            if isinstance(n, ast.ClassDef):
                classes[n.name][mod] = n
    for cmod, tree in mods.items():
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in classes:
                for i, a in enumerate(n.args):
                    if is_services_async_call(a):
                        tm = IMPORTS[cmod].get(n.func.id, (cmod, None))[0]
                        cdef = classes[n.func.id].get(tm)
                        if cdef is None:
                            continue
                        init = next((m for m in cdef.body if isinstance(m, ast.FunctionDef) and m.name == "__init__"), None)
                        if init is None:
                            continue
                        params = [p.arg for p in init.args.args][1:]
                        if i < len(params):
                            p = params[i]
                            for s in ast.walk(init):
                                if isinstance(s, ast.Assign) and isinstance(s.value, ast.Name) and s.value.id == p:
                                    for t in s.targets:
                                        if isinstance(t, ast.Attribute):
                                            out[n.func.id].add(t.attr)
    return out


def analyse(fns, mods, imports):
    IMPORTS.update(imports)
    inj = injected_service_attrs(mods, fns)
    registered = set()
    for tree in mods.values():
        for n in ast.walk(tree):
            if isinstance(n, ast.Call):
                fname = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", None)
                if fname in REGISTER_NAMES:
                    for a in list(n.args) + [k.value for k in n.keywords]:
                        for s in ast.walk(a):
                            if isinstance(s, ast.Name):
                                registered.add(s.id)
                            elif isinstance(s, ast.Attribute):
                                registered.add(s.attr)
    for f in fns.values():
        for n in own_nodes(f.node):
            if isinstance(n, ast.Call):
                fn = n.func
                if is_services_async_call(fn):
                    svc = n.args[1] if len(n.args) > 1 else None
                    dom = n.args[0] if n.args else None
                    if isinstance(dom, ast.Name) and dom.id.endswith("_DOMAIN"):
                        dom = ast.Constant(dom.id[: -len("_DOMAIN")].lower())
                    if not (isinstance(svc, ast.Constant) and svc.value in READ_SERVICES) and not (
                            isinstance(dom, ast.Constant) and dom.value in NON_ACTUATOR_DOMAINS):
                        f.prims.append(n.lineno)
                elif isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name) and fn.value.id == "self" \
                        and f.cls in inj and fn.attr in inj[f.cls]:
                    f.prims.append(n.lineno)
                name = fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, "id", None)
                if name in ARM_NAMES:
                    f.arms = True
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                f.refs.append(("name", n.id, None))
            elif isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load):
                base = n.value.id if isinstance(n.value, ast.Name) else None
                f.refs.append(("attr", n.attr, base))
    by_name = defaultdict(list)
    for f in fns.values():
        by_name[f.name].append(f.key)

    def resolve(f, kind, name, base):
        if kind == "name":
            # nested def of this function or an enclosing one
            p = f.key
            while p is not None:
                k = (f.mod, p[1] + "." + name)
                if k in fns:
                    return [k]
                p = fns[p].parent if p in fns else None
            if (f.mod, name) in fns:
                return [(f.mod, name)]
            if name in imports[f.mod]:
                tm, tn = imports[f.mod][name]
                if tn and (tm, tn) in fns:
                    return [(tm, tn)]
            return []
        if base in ("self", "cls") and f.cls:
            k = (f.mod, f.qual.split(f.cls + ".")[0] + f.cls + "." + name)
            if k in fns:
                return [k]
            cands = [c for c in by_name[name] if c[0] == f.mod]
            return cands
        if base and base in imports[f.mod] and imports[f.mod][base][1] is None:
            tm = imports[f.mod][base][0]
            return [(tm, name)] if (tm, name) in fns else []
        cands = by_name.get(name, [])
        if len({c[0] for c in cands}) == 1 and len(cands) <= 2:
            return cands
        # ambiguous method name: keep the candidates in this module or a module it imports from
        near = {f.mod} | {tm for tm, _ in imports[f.mod].values()}
        cands = [c for c in cands if c[0] in near and "." in c[1]]
        return cands if len(cands) == 1 else []

    callers = defaultdict(set)
    for f in fns.values():
        for kind, name, base in f.refs:
            for k in resolve(f, kind, name, base):
                if k != f.key:
                    callers[k].add(f.key)
    # a function "arms" also when it calls a same-module helper that arms directly
    # writes: every function from which a write primitive is reachable (callees closure)
    writes = {k for k, f in fns.items() if f.prims}
    changed = True
    while changed:
        changed = False
        for k in list(writes):
            for c in callers.get(k, ()):
                if c not in writes:
                    writes.add(c)
                    changed = True
    # an arm helper arms directly and writes nothing itself (a gate such as pump_arbiter._held_back)
    direct = {k for k, f in fns.items() if f.arms and k not in writes}
    for f in fns.values():
        if not f.arms:
            for kind, name, base in f.refs:
                if any(k in direct and k[0] == f.mod for k in resolve(f, kind, name, base)):
                    f.arms = True
                    break
    return callers, registered, resolve


def classify(fns, callers, registered, leaf_key):
    """Yield (terminal key, status) for every path up from ``leaf_key``."""
    leaf = fns[leaf_key]
    out = {}

    def status_of(f):
        if (f.mod, f.qual) in DECLARED_BASELINE:
            return "declared-baseline"
        if f.arms:
            return "guarded:arm"
        if f.key != leaf_key and (f.mod == "off_restore" or f.name.lstrip("_").startswith("release") or "restor" in f.name):
            return "guarded:release-path"
        if f.cls_bases & USER_FLOW_BASES:
            return "n/a:user-flow"
        if leaf.cls and f.cls == leaf.cls and f.mod == leaf.mod and any(
                g.cls == leaf.cls and g.mod == leaf.mod and g.name.lstrip("_").startswith("release") and f.key in callers_of_down(g)
                for g in fns.values()):
            return "guarded:own-release"
        return None

    def callers_of_down(g):
        # functions g reaches by name in its class (one level), used for own-release
        return {k for k, cs in callers.items() if g.key in cs}

    stack = [(leaf_key, frozenset())]
    while stack:
        k, seen = stack.pop()
        f = fns[k]
        st = status_of(f)
        if not st and f.name in registered:
            # a writer registered with off_restore is a release path AND a write path: record, keep walking
            out[k] = "guarded:registered-writer"
            st = None
            ups = [c for c in callers.get(k, ()) if c not in seen]
            for c in ups:
                stack.append((c, seen | {k}))
            continue
        if st:
            out[k] = st
            continue
        ups = [c for c in callers.get(k, ()) if c not in seen]
        if not ups:
            out[k] = "INSTANCE:unarmed-root" if not callers.get(k) else "INSTANCE:cycle"
            continue
        for c in ups:
            stack.append((c, seen | {k}))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    args = ap.parse_args()
    mods = load(args.repo)
    fns, imports = collect(mods)
    callers, registered, _ = analyse(fns, mods, imports)
    seams = {}
    for k, f in sorted(fns.items()):
        if not f.prims:
            continue
        for term, st in classify(fns, callers, registered, k).items():
            seams[(k, term)] = (st, f.prims[0])
    inst = 0
    for (leaf, term), (st, line) in sorted(seams.items()):
        tf = fns[term]
        if st.startswith("INSTANCE"):
            inst += 1
        print(f"{PKG}/{leaf[0]}.py:{line} {leaf[1]} <- {PKG}/{term[0]}.py:{tf.node.lineno} {term[1]} {st}")
    print(f"RESULT seams={len(seams)} instances={inst}")


if __name__ == "__main__":
    sys.exit(main())
