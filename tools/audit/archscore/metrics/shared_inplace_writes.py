"""shared_inplace_writes: in-place writes into long-lived objects the
coordinator holds, made where another task can observe them half-done.

Definition. A LONG-LIVED object is anything reached from the coordinator by
at least one attribute hop -- ``coord.A`` (a dict, list, dataclass, owned
collaborator) or deeper (``coord.A.B``, ``coord.A[k]``) -- excluding the
three hubs, which hub_solve_writes prices. An IN-PLACE write mutates that
object instead of rebinding the coordinator's slot: attribute store,
augmented assignment, ``del``, ``setattr``, item store, or a container
mutator (``update``/``append``/``pop``/``setdefault``/...), through any
spelling or alias the role engine resolves, including a parameter the object
was passed into (``overlay(coord._current_action, ...)``).

It counts when it runs where the object is SHARED:
  (a) in an ``async def`` method of the coordinator (the body may suspend at
      an ``await`` with the object half-written, and ``coordinator.data``
      hands the same objects to every entity), or
  (b) in any function of a collaborator module (not coordinator.py) --
      a mutation of coordinator-held state from outside its owner;
and not in the construction phase: ``__init__``, ``_init_*`` and every
method ``__init__`` references directly (the spawned loaders, the boost
session restore), which run before the first refresh publishes anything. A
collaborator mutating ITS OWN fields through its own ``self`` is ordinary
encapsulation and does not count. Nor does a module function only that
object's own methods call, each with its own ``self`` (counter C29,
``own_helpers``): it is a method spelled outside the class.

Plus the S2 shape, BORROW/RESTORE: in an ``async`` function, a coordinator
slot ``A`` saved into a local (``snap = (self.A, self.B)``) and written back
from that local (``self.A, self.B = snap``) with an ``await`` in the body --
one site per (function, slot). It is a rebinding, not an in-place write, but
it is the same hazard: the slot is borrowed state for the width of an await.

Headline: in-place sites + borrow/restore sites.
"""
from __future__ import annotations

import ast
import time
from pathlib import Path

from . import common as C


def construction_phase(eng: C.Engine) -> set[str]:
    pkg = eng.pkg
    out = set()
    ck = pkg.coord_key
    if ck not in pkg.classes:
        return out
    for name, q in pkg.classes[ck].methods.items():
        if name == "__init__" or name.startswith("_init_"):
            out.add(q)
    init = pkg.funcs.get(pkg.classes[ck].methods.get("__init__"))
    if init is not None:
        env = eng._local_env(init.node, eng.seed_env(init), init.cls, init.mod)
        for n in ast.walk(init.node):
            if isinstance(n, ast.Call):
                out.update(q for q, _s, _o in eng.callees(init, n, env))
            if isinstance(n, (ast.Attribute, ast.Name)):
                out.update(q for q, _s in eng.references(init, n, env))
    return out


def borrow_restore(eng: C.Engine, fn: C.Fn, env: dict) -> list[tuple[int, str]]:
    if not fn.is_async or not any(isinstance(n, ast.Await) for n in ast.walk(fn.node)):
        return []
    full = eng._local_env(fn.node, env, fn.cls, fn.mod)

    def coord_attrs(e) -> set[str]:
        out = set()
        elts = e.elts if isinstance(e, (ast.Tuple, ast.List)) else [e]
        for x in elts:
            if isinstance(x, ast.Attribute) and C.COORD in eng.ev(x.value, full, fn.mod, fn.cls):
                out.add(x.attr)
        return out

    saved: dict[str, set[str]] = {}
    for n in ast.walk(fn.node):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            a = coord_attrs(n.value)
            if a:
                saved.setdefault(n.targets[0].id, set()).update(a)
    out = []
    for n in ast.walk(fn.node):
        if isinstance(n, ast.Assign) and len(n.targets) == 1:
            v = n.value
            src = v.value if isinstance(v, ast.Subscript) else v
            if not (isinstance(src, ast.Name) and src.id in saved):
                continue
            for a in coord_attrs(n.targets[0]) & saved[src.id]:
                out.append((n.lineno, a))
    return out


HELPERS_AS_METHODS = True  # False: a helper's writes are a collaborator's, for ``vector.ablated`` (counter C29 off)


def own_helpers(pkg: C.Pkg) -> dict[str, frozenset]:
    """C29: qual -> its first parameter, for each module-level function whose EVERY mention in the package is the
    call ``f(self, ..)`` in a method of a class of its own module, one class for all, the coordinator's excepted.
    Mentions are read by name, so an import, a callback or a table of functions rules a function out."""
    methods = {id(fn.node): fn for fn in pkg.funcs.values() if fn.kind == "method" and fn.cls != pkg.coord_key}
    owned: dict[tuple[str, str], int] = {}  # (module, function) -> its calls by a method on its own receiver
    owners: dict[tuple[str, str], set] = {}
    mentions: dict[str, int] = {}
    for m in pkg.mods.values():
        for n in ast.walk(m.tree):
            name = n.id if isinstance(n, ast.Name) else n.attr if isinstance(n, ast.Attribute) else \
                n.name.split(".")[-1] if isinstance(n, ast.alias) else n.value if isinstance(n, ast.Constant) else None
            if isinstance(name, str):
                mentions[name] = mentions.get(name, 0) + 1
            fn = methods.get(id(n))
            for c in ast.walk(n) if fn is not None and fn.params else ():
                if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.args \
                        and isinstance(c.args[0], ast.Name) and c.args[0].id == fn.params[0]:
                    key = (fn.mod, c.func.id)
                    owned[key] = owned.get(key, 0) + 1
                    owners.setdefault(key, set()).add(fn.cls)
    return {q: frozenset(fn.params[:1]) for q, fn in pkg.funcs.items()
            if fn.cls is None and (k := (fn.mod, fn.node.name)) in owned
            and owned[k] == mentions[fn.node.name] and len(owners[k]) == 1}


def measure(root: Path) -> dict:
    t0 = time.perf_counter()
    pkg = C.load(str(root))
    eng = C.engine(pkg)
    penv, reached = eng.propagate(None)
    ctor = construction_phase(eng)
    helpers = own_helpers(pkg) if HELPERS_AS_METHODS else {}
    sites = set()
    borrow = set()
    for q in sorted(reached):
        fn = pkg.funcs[q]
        if q in ctor:
            continue
        in_coord_async = fn.cls == pkg.coord_key and fn.is_async
        collab = fn.mod != C.COORD_MODULE
        fname = pkg.mods[fn.mod].rel.rsplit("/", 1)[-1]
        if in_coord_async or collab:
            for s in eng.write_sites(fn, penv[q], helpers.get(q, frozenset())):
                if s["kind"] == "rebind" or s["own"] or s["path"][0] in C.HUBS:
                    continue
                where = "coord-async" if in_coord_async else "collaborator"
                obj = ".".join(s["path"])
                sites.add((fname, s["line"], obj, s["field"], s["kind"], where, fn.qual))
        for line, a in borrow_restore(eng, fn, penv[q]):
            borrow.add((fname, line, a, fn.qual))
    uniq = sorted({x[:4] for x in sites})
    borrow_keys = sorted({(x[3], x[2]) for x in borrow})
    per_obj: dict[str, int] = {}
    for x in uniq:
        root_attr = x[2].split(".")[0]
        per_obj[root_attr] = per_obj.get(root_attr, 0) + 1
    return {
        "metric": "shared_inplace_writes",
        "value": len(uniq) + len(borrow_keys),
        "details": {
            "inplace_sites": len(uniq),
            "borrow_restore_sites": len(borrow_keys),
            "coord_async_sites": len({x[:4] for x in sites if x[5] == "coord-async"}),
            "collaborator_sites": len({x[:4] for x in sites if x[5] == "collaborator"}),
            "per_object": dict(sorted(per_obj.items(), key=lambda kv: (-kv[1], kv[0]))),
            "sites": [f"{f}:{ln} {o} .{fl}" for f, ln, o, fl in uniq],
            "borrow_restore": [f"{q} restores {a}" for q, a in borrow_keys],
            "construction_phase_excluded": len(ctor),
        },
        "runtime_s": round(time.perf_counter() - t0, 3),
    }

