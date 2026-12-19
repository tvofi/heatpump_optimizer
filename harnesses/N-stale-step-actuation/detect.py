#!/usr/bin/env python3
"""D14 detector, class N-stale-step-actuation (production).

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 harnesses/N-stale-step-actuation/detect.py --repo .

Property: an actuator command that serves the plan is re-derived at every plan
step boundary, so no channel holds or switches one interval late. Structurally:
every optimizer write path (a function that arms the off_restore release before
an actuator write, or a class's own-release writer entry, as found by the
N-unreleased-hold walk) is reachable from a STEP TICK ROOT, i.e. a callable
registered with ``async_track_time_interval`` / ``async_track_time_change`` /
``async_track_utc_time_change``, following call and reference edges plus
dataclass callable-field calls (``wiring.tail(...)`` resolves to what the
``SupplyWiring(...)`` construction passed for ``tail``).

Count key: a SEAM is one optimizer write-path function; it is GUARDED when a
step tick root reaches it, an INSTANCE when only the solve cycle (or another
non-tick root) reaches it. The count moves when a channel is added to or removed
from the step-tick reach (e.g. dropping it from ``_async_step_tail``).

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




TICK_REGISTRARS = {"async_track_time_interval", "async_track_time_change", "async_track_utc_time_change"}


def callable_fields(mods):
    """Class name -> ordered field names, and the subset annotated Callable."""
    out = {}
    for tree in mods.values():
        for n in ast.walk(tree):
            if isinstance(n, ast.ClassDef):
                fields = [b.target.id for b in n.body if isinstance(b, ast.AnnAssign) and isinstance(b.target, ast.Name)]
                calls = {b.target.id for b in n.body if isinstance(b, ast.AnnAssign) and isinstance(b.target, ast.Name)
                         and "Callable" in ast.unparse(b.annotation)}
                if calls:
                    out[n.name] = (fields, calls)
    return out


def refs_in(expr):
    """Function references inside an argument: names, attributes, partial/lambda bodies."""
    out = []
    for s in ast.walk(expr):
        if isinstance(s, ast.Name):
            out.append(("name", s.id, None))
        elif isinstance(s, ast.Attribute):
            out.append(("attr", s.attr, s.value.id if isinstance(s.value, ast.Name) else None))
    return out


def tick_reach(fns, mods, callers, resolve):
    callees = defaultdict(set)
    for k, cs in callers.items():
        for c in cs:
            callees[c].add(k)
    cf = callable_fields(mods)
    field_targets = defaultdict(set)  # field name -> function keys passed for it
    roots = set()
    for f in fns.values():
        for n in own_nodes(f.node):
            if not isinstance(n, ast.Call):
                continue
            name = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", None)
            if name in cf:
                fields, calls = cf[name]
                pairs = list(zip(fields, n.args)) + [(k.arg, k.value) for k in n.keywords]
                for fld, arg in pairs:
                    if fld in calls:
                        for r in refs_in(arg):
                            field_targets[fld].update(resolve(f, *r))
            if name in TICK_REGISTRARS:
                for a in n.args[1:2]:
                    for r in refs_in(a):
                        roots.update(resolve(f, *r))
    # constructor-injected callables: C(..., fn, ...) stored as self.attr = param, called as self.attr(...)
    inits = {}
    for mod, tree in mods.items():
        for n in ast.walk(tree):
            if isinstance(n, ast.ClassDef):
                init = next((m for m in n.body if isinstance(m, ast.FunctionDef) and m.name == "__init__"), None)
                if init is None:
                    continue
                params = [a.arg for a in init.args.args][1:] + [a.arg for a in init.args.kwonlyargs]
                p2a = {}
                for st in ast.walk(init):
                    if isinstance(st, (ast.Assign, ast.AnnAssign)) and isinstance(st.value, ast.Name) and st.value.id in params:
                        for t in (st.targets if isinstance(st, ast.Assign) else [st.target]):
                            if isinstance(t, ast.Attribute):
                                p2a[st.value.id] = t.attr
                if p2a:
                    inits[(mod, n.name)] = (params, p2a)
    attr_targets = defaultdict(set)  # (mod, class, attr) -> function keys
    for f in fns.values():
        for n in own_nodes(f.node):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
                cname = n.func.id
                tm = IMPORTS[f.mod].get(cname, (f.mod, None))[0]
                if (tm, cname) not in inits:
                    continue
                params, p2a = inits[(tm, cname)]
                pairs = list(zip(params, n.args)) + [(k.arg, k.value) for k in n.keywords]
                for prm, arg in pairs:
                    if prm in p2a:
                        for r in refs_in(arg):
                            attr_targets[(tm, cname, p2a[prm])].update(resolve(f, *r))
    for f in fns.values():
        if not f.cls:
            continue
        for kind, name, base in f.refs:
            if kind == "attr" and base == "self" and (f.mod, f.cls, name) in attr_targets:
                callees[f.key].update(attr_targets[(f.mod, f.cls, name)])
    all_calls = set().union(*(c for _, c in cf.values())) if cf else set()
    for f in fns.values():
        for kind, name, base in f.refs:
            if kind == "attr" and base not in ("self", "cls") and name in all_calls:
                callees[f.key].update(field_targets.get(name, ()))
    seen, stack = set(roots), list(roots)
    while stack:
        k = stack.pop()
        for c in callees.get(k, ()):
            if c not in seen:
                seen.add(c)
                stack.append(c)
    return roots, seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    args = ap.parse_args()
    mods = load(args.repo)
    fns, imports = collect(mods)
    callers, registered, resolve = analyse(fns, mods, imports)
    paths = set()
    for k, f in sorted(fns.items()):
        if not f.prims:
            continue
        for term, st in classify(fns, callers, registered, k).items():
            if st in ("guarded:arm", "guarded:own-release"):
                paths.add(term)
    roots, reach = tick_reach(fns, mods, callers, resolve)
    for r in sorted(roots):
        print(f"# tick root {PKG}/{r[0]}.py:{fns[r].node.lineno} {r[1]}")
    inst = 0
    for k in sorted(paths):
        st = "guarded:step-tick" if k in reach else "INSTANCE:cycle-only"
        inst += st.startswith("INSTANCE")
        print(f"{PKG}/{k[0]}.py:{fns[k].node.lineno} {k[1]} {st}")
    print(f"RESULT seams={len(paths)} instances={inst}")


if __name__ == "__main__":
    sys.exit(main())
