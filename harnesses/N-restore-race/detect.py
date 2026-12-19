#!/usr/bin/env python3
"""N-restore-race detector (D14).

Command (from a tree root):
  PYTHONPATH=tests/hastub python3 harnesses/N-restore-race/detect.py --repo .
Property: state a background restore applies after its load await is never written, while that
  await is pending, by another writer -- i.e. every writer of a restored attribute first awaits
  the restore (store.async_wait_for_read(), a learner's async_wait_for_read(), boost.session_restored()
  or an equivalent restore gate) or runs only inside the restore itself.
Restores (AST over custom_components/heatpump_optimizer): every async function containing
  `await <x>.async_load(...)` (a Store read), plus the functions it calls on self/its module after
  that await (one level). Restored attributes: attribute names assigned (x.attr = / x.attr[k] = /
  augmented) after the load await, in the restore or that one level.
Writers: every other function in the package assigning an attribute of the same name (excluding
  __init__, which runs before the restore is spawned, and the restore's own callees).
Count's key: one seam per (restore, attribute) pair; instance = at least one writer of that
  attribute (on the same object: self in the restore's class, or a coordinator handle) that no
  restore gate precedes on every path AND that a user-action entry (services/button/switch/climate/
  datetime module functions, async_press/async_turn_*/async_set_*/handle_* methods) reaches without
  crossing a gate -- such a write can land at any moment, the load await included. Ungated writers
  reached only from the update cycle are listed in brackets as ungated-cycle, not counted: the
  first full cycle follows setup, and each such writer listed at the baseline needs a previous
  cycle's sample or the restored value itself before it writes (see result.json triage).
  guarded = every writer gated (or constructor-time, or restore-side), or the restore is sequential
  (no call chain above it spawns it: every site awaits it, so nothing runs beside its load).
  Writers whose name says they are the restore/apply side (restore/load/_apply_restored/from_dict) are
  listed as 'restore-side' and not counted.
Expected at baseline 20d2f3a9e5: see RESULT line (exact count). Stdlib only.
"""
import argparse, ast, os, re

GATES = ("async_wait_for_read", "session_restored", "wait_for_restore", "restored.wait", "_read_done")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--package", default="custom_components/heatpump_optimizer")
    ap.add_argument("-v", action="store_true")
    a = ap.parse_args()
    pkg = os.path.join(a.repo, a.package)
    trees = {}
    for fn in sorted(os.listdir(pkg)):
        if fn.endswith(".py"):
            p = os.path.join(pkg, fn)
            trees[fn[:-3]] = ast.parse(open(p, encoding="utf-8").read(), p)
    funcs = []  # (mod, cls, fn)
    byname = {}
    for mod, t in trees.items():
        def walk(node, cls):
            for ch in ast.iter_child_nodes(node):
                if isinstance(ch, ast.ClassDef):
                    walk(ch, ch.name)
                elif isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    funcs.append((mod, cls, ch))
                    byname.setdefault(ch.name, []).append((mod, cls, ch))
                    walk(ch, cls)
                else:
                    walk(ch, cls)
        walk(t, None)

    COMMON = {"set", "get", "update", "clear", "pop", "add", "append", "extend", "remove", "copy", "items",
              "keys", "values", "load", "save", "reset", "start", "stop", "close", "wait", "release", "run",
              "restore", "apply", "record", "mark", "note", "handle", "take", "put", "send", "read", "write"}
    fn_owner = {f: (m, c) for (m, c, f) in funcs}
    imports = {}  # mod -> {local name: function name}
    for mod, t in trees.items():
        im = {}
        for n in ast.walk(t):
            if isinstance(n, ast.ImportFrom) and (n.level or 0) >= 1:
                for al in n.names:
                    im[al.asname or al.name] = (n.module or "", al.name)
        imports[mod] = im

    def resolve(call_func, mod, cls):
        """Package functions a call target can name, receiver-aware."""
        if isinstance(call_func, ast.Name):
            name = call_func.id
            out = [f for (m2, c2, f) in byname.get(name, []) if m2 == mod and c2 is None]
            if not out and name in imports[mod]:
                src, real = imports[mod][name]
                out = [f for (m2, c2, f) in byname.get(real, []) if c2 is None and (not src or m2 == src.split(".")[-1])]
            return out
        if isinstance(call_func, ast.Attribute):
            name, rv = call_func.attr, call_func.value
            if isinstance(rv, ast.Name) and rv.id in ("self", "cls"):
                return [f for (m2, c2, f) in byname.get(name, []) if m2 == mod and c2 == cls] or \
                       ([f for (m2, c2, f) in byname.get(name, [])] if name not in COMMON and len(byname.get(name, [])) == 1 else [])
            if isinstance(rv, ast.Name) and rv.id in trees:  # module.func
                return [f for (m2, c2, f) in byname.get(name, []) if m2 == rv.id and c2 is None]
            if isinstance(rv, ast.Name) and rv.id in imports[mod] and imports[mod][rv.id][1] in trees:
                return [f for (m2, c2, f) in byname.get(name, []) if m2 == imports[mod][rv.id][1] and c2 is None]
            cands = byname.get(name, [])
            if name not in COMMON and len({(m2, c2) for (m2, c2, _) in cands}) == 1:
                return [f for (_, _, f) in cands]
        return []

    def own_nodes(fn):
        """Nodes of fn, not of nested defs."""
        out = []
        stack = list(ast.iter_child_nodes(fn))
        while stack:
            n = stack.pop()
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                continue
            out.append(n)
            stack.extend(ast.iter_child_nodes(n))
        return out

    def writes(fn):
        res = []
        for n in own_nodes(fn):
            tg = []
            if isinstance(n, ast.Assign):
                tg = n.targets
            elif isinstance(n, (ast.AugAssign, ast.AnnAssign)):
                tg = [n.target]
            for t in tg:
                for x in (t.elts if isinstance(t, ast.Tuple) else [t]):
                    while isinstance(x, ast.Subscript):
                        x = x.value
                    if isinstance(x, ast.Attribute):
                        res.append((x.attr, n.lineno, ast.unparse(x.value)))
        return res

    def load_line(fn):
        ls = [n.lineno for n in own_nodes(fn) if isinstance(n, ast.Await) and isinstance(n.value, ast.Call)
              and ((isinstance(n.value.func, ast.Attribute) and n.value.func.attr == "async_load")
                   or (isinstance(n.value.func, ast.Name) and n.value.func.id in ("load_mapping",)))]
        return min(ls) if ls else None

    restore_names = set()  # filled once restores are known: awaiting the restore itself waits for it (lazy load)

    def gate_line(fn):
        ls = [n.lineno for n in own_nodes(fn) if isinstance(n, ast.Await) and (
            any(g in ast.unparse(n.value) for g in GATES)
            or (isinstance(n.value, ast.Call) and (getattr(n.value.func, "attr", None) or getattr(n.value.func, "id", None)) in restore_names))]
        return min(ls) if ls else None

    restores = []
    for mod, cls, fn in funcs:
        if not isinstance(fn, ast.AsyncFunctionDef):
            continue
        ll = load_line(fn)
        if ll is None:
            continue
        attrs = {(at, ln, rv) for at, ln, rv in writes(fn) if ln > ll}
        callees = set()
        for n in own_nodes(fn):
            if isinstance(n, ast.Call) and n.lineno > ll:
                for f2 in resolve(n.func, mod, cls):
                    callees.add(f2)
                    attrs |= set(writes(f2))
        selfish = {at for at, _, rv in attrs if rv in ("self", "coord", "coordinator")}
        restores.append((mod, cls, fn, ll, {at for at, _, _ in attrs}, callees, selfish))

    restore_names.update(r[2].name for r in restores if r[2].name not in ("async_load",))
    # call sites by callee name: (enclosing fn, line, is_reference)
    parent = {}
    for mod, t in trees.items():
        for n in ast.walk(t):
            for ch in ast.iter_child_nodes(n):
                parent[ch] = n

    def enclosing(n):
        n = parent.get(n)
        while n is not None and not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            n = parent.get(n)
        return n
    sites = {}  # callee fn -> [(enclosing fn, line, is_reference)]
    for mod, t in trees.items():
        for n in ast.walk(t):
            if isinstance(n, (ast.Attribute, ast.Name)) and isinstance(getattr(n, "ctx", None), ast.Load):
                enc = enclosing(n)
                cls = fn_owner.get(enc, (mod, None))[1] if enc is not None else None
                p = parent.get(n)
                is_call = isinstance(p, ast.Call) and p.func is n
                for f in resolve(n, mod, cls):
                    sites.setdefault(f, []).append((enc, n.lineno, not is_call))
    # constructor-time functions: __init__ and what it calls on self, transitively
    ctor = set()
    todo = [f for (_, _, f) in funcs if f.name == "__init__"]
    while todo:
        f = todo.pop()
        if f in ctor:
            continue
        ctor.add(f)
        m0, c0 = fn_owner[f]
        for n in own_nodes(f):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.value.id == "self":
                todo.extend(f2 for f2 in resolve(n.func, m0, c0) if not isinstance(f2, ast.AsyncFunctionDef))

    memo = {}

    def reached_gated(fn, line, depth=0, stack=()):
        """Whether reaching `line` in fn is always preceded by a restore gate."""
        if fn is None:
            return False
        if fn in ctor:
            return True
        g = gate_line(fn) if isinstance(fn, ast.AsyncFunctionDef) else None
        if g is not None and g < line:
            return True
        if depth > 8 or fn in stack:
            return False
        key = fn
        if key in memo:
            return memo[key]
        cs = sites.get(fn, [])
        ok = bool(cs) and all((not ref) and reached_gated(cf, cl, depth + 1, stack + (fn,)) for cf, cl, ref in cs)
        memo[key] = ok
        return ok

    # user-action entries: anything a person can fire at any moment, startup included
    ENTRY_MODS = {"services", "button", "switch", "climate", "datetime", "select", "number", "text", "time"}
    ENTRY_NAME = re.compile(r"^(async_press|async_turn_on|async_turn_off|async_set_\w+|async_select_option|async_set_native_value|handle_\w+|_handle_\w+|async_handle_\w+)$")
    entries = [f for (m, c, f) in funcs if isinstance(f, ast.AsyncFunctionDef) and (m in ENTRY_MODS or ENTRY_NAME.match(f.name))]
    exposed = {}  # fn -> first-reaching entry name

    def calls_before_gate(f):
        g = gate_line(f) if isinstance(f, ast.AsyncFunctionDef) else None
        m0, c0 = fn_owner[f]
        for n in own_nodes(f):
            if isinstance(n, ast.Call) and (g is None or n.lineno < g):
                yield from resolve(n.func, m0, c0)
    for e in entries:
        stack = [e]
        while stack:
            f = stack.pop()
            if f in exposed or f in ctor:
                continue
            exposed[f] = e.name
            stack.extend(calls_before_gate(f))

    cmemo = {}

    def concurrent(f, depth=0):
        """Whether f can run beside other work: it is spawned (referenced, not awaited) somewhere up its chain."""
        if f in cmemo:
            return cmemo[f]
        if depth > 8:
            return True
        cmemo[f] = False  # cycle guard
        res = False
        for (enc, line, ref) in sites.get(f, []):
            if ref:
                res = True
                break
            # a call: awaited directly?
            node = None
            for n in ast.walk(enc) if enc is not None else []:
                if isinstance(n, ast.Call) and n.lineno == line and resolve(n.func, *fn_owner.get(enc, (None, None))) and f in resolve(n.func, *fn_owner[enc]):
                    node = n
                    break
            if node is None or not isinstance(parent.get(node), ast.Await):
                res = True
                break
            if enc is not None and concurrent(enc, depth + 1):
                res = True
                break
        cmemo[f] = res
        return res

    seams = inst = 0
    restore_side = re.compile(r"(^|_)(restore|load|from_dict|from_stored|apply_stored|hydrate)", re.I)
    def transitive(fset):
        out, todo = set(), list(fset)
        while todo:
            f = todo.pop()
            if f in out:
                continue
            out.add(f)
            m0, c0 = fn_owner[f]
            for n in own_nodes(f):
                if isinstance(n, ast.Call):
                    todo.extend(resolve(n.func, m0, c0))
        return out

    for mod, cls, fn, ll, attrs, callees, selfish in restores:
        excluded = transitive({fn} | callees)  # the restore's own work, at any depth
        for at in sorted(attrs):
            seams += 1
            bad, notes = [], []
            for (m2, c2, f2) in funcs:
                if f2 in excluded or f2 in ctor:
                    continue
                # same object: a write on self in the restore's class, or on a coordinator handle
                wl = []
                for n in own_nodes(f2):
                    tg = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, (ast.AugAssign, ast.AnnAssign)) else []
                    for t0 in tg:
                        for x in (t0.elts if isinstance(t0, ast.Tuple) else [t0]):
                            while isinstance(x, ast.Subscript):
                                x = x.value
                            if isinstance(x, ast.Attribute) and x.attr == at:
                                recv = ast.unparse(x.value)
                                coordish = recv in ("coord", "coordinator", "self.coordinator", "self._coord", "self.coord")
                                if at in selfish:
                                    same = (recv == "self" and c2 == cls) or ((cls == "HeatPumpOptimizerCoordinator" or cls is None) and coordish)
                                else:  # restored through a handle (held = held_for(coord)): the attribute, on a non-self receiver, in the same module
                                    same = recv != "self" and m2 == mod or (recv == "self" and c2 is not None and m2 == mod)
                                if same:
                                    wl.append(n.lineno)
                if not wl:
                    continue
                site = f"{a.package}/{m2}.py:{wl[0]} {c2 + '.' if c2 else ''}{f2.name}"
                if restore_side.search(f2.name):
                    notes.append(f"restore-side {site}")
                    continue
                g2 = gate_line(f2) if isinstance(f2, ast.AsyncFunctionDef) else None
                if reached_gated(f2, wl[0]) or (g2 is not None and g2 < wl[0]):
                    notes.append(f"gated {site}")
                elif f2 in exposed:
                    bad.append(f"ungated, reachable from user action {exposed[f2]} {site}")
                else:
                    notes.append(f"ungated-cycle {site}")
            if bad and not concurrent(fn):
                notes.append("sequential restore: every call chain awaits it, none spawns it")
                bad = []
            state = "instance" if bad else "guarded"
            inst += 1 if bad else 0
            head = f"{state}\t{a.package}/{mod}.py:{ll}\t{(cls + '.') if cls else ''}{fn.name}\t.{at}"
            cyc = [x for x in notes if x.startswith("ungated-cycle") or x.startswith("sequential")]
            print(head + ("\t" + "; ".join(bad) if bad else "") + (("\t[" + "; ".join(notes if a.v else cyc) + "]") if (a.v and notes) or cyc else ""))
    print(f"RESULT seams={seams} instances={inst}")


if __name__ == "__main__":
    main()
