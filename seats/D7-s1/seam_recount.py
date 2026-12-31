#!/usr/bin/env python3
"""Metric: seam_cut_total recounted by a second flow engine (abstract facts per unit), and its single-relabel sweep.

The engine is this file's own: each unit is read as facts {ROOT} | attribute names per local, joined to a fixpoint;
a unit's exits (returned, raised, left in an argument) are what its caller is charged for; an edge to a unit that only
hands state on is free. The cut is distinct (seam, attribute) and (seam, callee) pairs, as the ratchet states it.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/seam_recount.py
Instrumented: tests/structure.py:seam_metrics (its rows, per seam, and --check K relabels re-run through it).
Perturbation: relabel one unit in the seam map in memory (the sweep below); the total moves for the units listed.
Baseline 9b111749; Linux x86_64. Expected: exact.
"""
import ast
import collections
import json
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lib  # noqa: E402
import tables  # noqa: E402
S = lib.S
ROOT, FN = "<self>", (ast.FunctionDef, ast.AsyncFunctionDef)
blob = tables.load()
tree = next(t for p, t in lib.trees() if p.stem == "coordinator")
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == S.COORDINATOR_CLASS_NAME)
label = json.loads(pathlib.Path("tests/seam_map.json").read_text())["seams"]
units, prop = {}, set()
for f in cls.body:
    if isinstance(f, FN):
        units.setdefault(f.name, []).append(f)
methods = set(units)
helper = {k.split(".", 1)[1]: k for k in label if k.startswith("coordinator.")}
for f in tree.body:
    if isinstance(f, FN) and f.name in helper:
        units[helper[f.name]] = [f]
hands = {}   # unit -> parameters that hold the coordinator
for u, fs in units.items():
    static = any(isinstance(d, ast.Name) and d.id == "staticmethod" for d in fs[0].decorator_list)
    a = [x for x in (*fs[0].args.posonlyargs, *fs[0].args.args)]
    hands[u] = {a[0].arg} if u in methods and a and not static else set() if u in methods else {
        x.arg for x in (*a, *fs[0].args.kwonlyargs) if x.annotation is not None and S.COORDINATOR_CLASS_NAME in ast.unparse(x.annotation)}
exits = collections.defaultdict(set)
free = set()


class Unit:
    """One pass over one unit's defs under the current exits."""

    def __init__(self, u):
        self.u, self.env = u, collections.defaultdict(set)
        self.reads, self.stores, self.calls, self.out = set(), set(), set(), set()
        fs = units[u]
        for p in hands[u]:
            self.env[p] = {ROOT}
        self.outer = {x.arg for f in fs for x in (*f.args.posonlyargs, *f.args.args, *f.args.kwonlyargs)} - hands[u]
        while True:
            before = {k: set(v) for k, v in self.env.items()}
            for f in fs:
                for s in f.body:
                    self.visit(s)
            if before == dict(self.env):
                break

    def bind(self, t, facts):
        if isinstance(t, ast.Name):
            self.env[t.id] |= facts
        elif isinstance(t, (ast.Tuple, ast.List)):
            for e in t.elts:
                self.bind(e, facts)
        elif isinstance(t, ast.Starred):
            self.bind(t.value, facts)
        elif isinstance(t, ast.Attribute) and ROOT in self.val(t.value):
            if t.attr != "_ctx":
                self.reads.add(t.attr)
                self.stores.add(t.attr)
        elif isinstance(t, (ast.Subscript, ast.Attribute)):
            self.val(t.value)
            if isinstance(t, ast.Subscript):
                self.val(t.slice)
            base = t
            while isinstance(base, (ast.Subscript, ast.Attribute)):
                base = base.value
            if isinstance(base, ast.Name) and ROOT not in self.env[base.id]:
                self.env[base.id] |= facts - {ROOT}
                if base.id in self.outer:
                    self.out |= facts - {ROOT}

    def visit(self, s):
        if isinstance(s, ast.Assign):
            v = self.val(s.value)
            for t in s.targets:
                self.bind(t, v)
        elif isinstance(s, (ast.AnnAssign, ast.AugAssign)):
            if s.value is not None:
                self.bind(s.target, self.val(s.value))
        elif isinstance(s, (ast.For, ast.AsyncFor)):
            self.bind(s.target, self.val(s.iter) - {ROOT})
            for x in (*s.body, *s.orelse):
                self.visit(x)
        elif isinstance(s, (ast.With, ast.AsyncWith)):
            for i in s.items:
                v = self.val(i.context_expr)
                if i.optional_vars is not None:
                    self.bind(i.optional_vars, v)
            for x in s.body:
                self.visit(x)
        elif isinstance(s, ast.Return):
            if s.value is not None:
                self.out |= self.val(s.value)
        elif isinstance(s, ast.Raise):
            self.out |= self.val(s.exc) if s.exc is not None else set()
        elif isinstance(s, FN):
            for x in s.body:
                self.nested(x)
        else:
            for c in ast.iter_child_nodes(s):
                if isinstance(c, ast.stmt):
                    self.visit(c)
                elif isinstance(c, ast.expr):
                    self.val(c)
                elif isinstance(c, (ast.ExceptHandler, ast.match_case)):
                    for x in c.body:
                        self.visit(x)
                    if getattr(c, "guard", None) is not None:
                        self.val(c.guard)

    def nested(self, s):
        """A closure's statements read the unit's names; its return is not the unit's."""
        keep = set(self.out)
        self.visit(s)
        self.out = keep

    def edge(self, unit):
        self.calls.add(unit)
        return set(exits[unit])

    def val(self, e):
        if e is None:
            return set()
        if isinstance(e, ast.Name):
            if e.id in helper and isinstance(e.ctx, ast.Load):
                return self.edge(helper[e.id])
            return set(self.env[e.id]) if e.id in self.env else {ROOT} if e.id == cls.name else set()
        if isinstance(e, ast.Attribute):
            b = self.val(e.value)
            if ROOT in b:
                if e.attr == "_ctx":
                    return {ROOT}
                if e.attr in methods:
                    return self.edge(e.attr)
                if not e.attr.startswith("__"):
                    self.reads.add(e.attr)
                    return {e.attr}
                return set()
            return b
        if isinstance(e, ast.Call):
            fname = e.func.id if isinstance(e.func, ast.Name) else None
            args = [a.value if isinstance(a, ast.Starred) else a for a in e.args] + [k.value for k in e.keywords]
            if fname in ("getattr", "setattr", "hasattr") and len(e.args) >= 2 and ROOT in self.val(e.args[0]) \
                    and isinstance(e.args[1], ast.Constant):
                fake = ast.Attribute(e.args[0], e.args[1].value, ast.Load())
                if fname == "setattr":
                    self.bind(fake, set())
                    return self.val(e.args[2]) - {ROOT}
                return self.val(fake) | (self.val(e.args[2]) if len(e.args) > 2 else set())
            given = [self.val(a) for a in args]
            if fname in helper:
                if any(ROOT in g for g in given):
                    self.hand(helper[fname], e, given)
                    return self.edge(helper[fname]) | set().union(*given) - {ROOT}
                return set().union(*given) - {ROOT}
            f = self.val(e.func)
            if isinstance(e.func, ast.Attribute) and e.func.attr in methods and ROOT in self.val(e.func.value):
                self.hand(e.func.attr, e, given)
                return f | set().union(*given) - {ROOT}
            both = f.union(*given) - {ROOT}
            if isinstance(e.func, ast.Attribute):          # xs.append(state): what is given stays in the receiver
                self.bind_receiver(e.func.value, set().union(*given) - {ROOT} if given else set())
            return both
        if isinstance(e, (ast.Compare, ast.JoinedStr)) or isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.Not):
            for c in ast.walk(e):
                if c is not e and isinstance(c, (ast.Attribute, ast.Call, ast.Name)):
                    self.val(c)
            return set()
        if isinstance(e, ast.Constant):
            return set()
        if isinstance(e, ast.IfExp):
            self.val(e.test)
            return self.val(e.body) | self.val(e.orelse)
        if isinstance(e, ast.Subscript):
            self.val(e.slice)
            return self.val(e.value) - {ROOT}
        if isinstance(e, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
            for g in e.generators:
                self.bind(g.target, self.val(g.iter) - {ROOT})
                for i in g.ifs:
                    self.val(i)
            return self.val(e.elt) if not isinstance(e, ast.DictComp) else self.val(e.key) | self.val(e.value)
        if isinstance(e, ast.Lambda):
            return self.val(e.body)
        if isinstance(e, ast.NamedExpr):
            v = self.val(e.value)
            self.bind(e.target, v)
            return v
        if isinstance(e, (ast.Yield, ast.YieldFrom)):
            self.out |= self.val(e.value)
            return set()
        got = set()
        for c in ast.iter_child_nodes(e):
            if isinstance(c, ast.expr):
                got |= self.val(c)
        return got

    def bind_receiver(self, r, facts):
        while isinstance(r, (ast.Subscript, ast.Attribute)):
            r = r.value
        if isinstance(r, ast.Name) and ROOT not in self.env.get(r.id, ()) and facts:
            self.env[r.id] |= facts
            if r.id in self.outer:
                self.out |= facts

    def hand(self, unit, call, given):
        a = [x.arg for x in (*units[unit][0].args.posonlyargs, *units[unit][0].args.args)][int(unit in methods):]
        for name, g in [*zip(a, given), *((k.arg, self.val(k.value)) for k in call.keywords)]:
            if ROOT in g and name and name not in hands[unit]:
                hands[unit].add(name)
                self.grew = True


while True:
    seen = {}
    grew = False
    for u in units:
        got = seen[u] = Unit(u)
        grew |= getattr(got, "grew", False)
        if got.out - exits[u]:
            exits[u] |= got.out
            grew = True
    if not grew:
        break
free = {u for u, g in seen.items() if exits[u] and g.reads <= exits[u] and not g.stores}
while bad := {u for u in free if not seen[u].calls <= free}:
    free -= bad

refs, owners, pairs = {}, {}, {}
for u, g in seen.items():
    refs[u] = set(g.reads) | {a for c in g.calls for a in exits[c] - {ROOT}}
    owners[u], pairs[u] = g.stores, g.calls - free


def cut(lab):
    ref, own, call = collections.defaultdict(set), collections.defaultdict(set), set()
    for u in units:
        for a in refs[u]:
            ref[a].add(lab[u])
        for a in owners[u]:
            own[a].add(lab[u])
        call |= {(lab[u], c) for c in pairs[u]}
    rows = {}
    for s in S.SEAM_LABELS:
        at = sum(len(r - {s}) if s in own[a] else int(s in r) for a, r in ref.items())
        rows[s] = (sum(1 for a in own if s in own[a]), at, sum((c == s) != (lab[k] == s) for c, k in call))
    return sum(v[1] + v[2] for v in rows.values()), rows


total, rows = cut(label)
theirs = {r[0]: tuple(r[2:5]) for r in blob["seam"]["seam_rows"]}
for s in rows:
    print(f"  seam {s}: (owned, attr pairs, call pairs) mine {rows[s]} ratchet {theirs[s]}")
print("  free only mine", sorted(free - set(blob["seam"]["transparent"])), "only ratchet", sorted(set(blob["seam"]["transparent"]) - free))
esc = {u: set(v) for u, v in blob["seam"]["returned_state"].items()} if blob["seam"]["returned_state"] else {}
for u in units:
    m, t = exits[u] - {ROOT}, {a for a in esc.get(u, set()) | set(blob["seam"]["left_state"].get(u, [])) if a not in ("", S.STATE_ESCAPE) and not a.startswith(S.UNIT_REF)}
    if m != t and "-v" in sys.argv:
        print("   exits", u, "+", sorted(m - t), "-", sorted(t - m))
# where the two engines part: my reads and edges, with the ratchet's exits in place of mine
keep, wide = dict(refs), {}
clean = lambda v: {a for a in v if a != S.STATE_ESCAPE and not a.startswith(S.UNIT_REF)}  # noqa: E731
theirs_exit = {u: clean(blob["seam"]["returned_state"].get(u, [])) | clean(blob["seam"]["left_state"].get(u, [])) for u in units}
for u, g in seen.items():
    wide[u] = set(g.reads) | {a for c in g.calls for a in theirs_exit[c]}
by = lambda r: {(label[u], a) for u in units for a in r[u]}  # noqa: E731
for lab, a in sorted(by(wide) - by(refs)):
    via = sorted((u, c) for u, g in seen.items() if label[u] == lab for c in g.calls if a in theirs_exit[c])
    print(f"  PAIR only through the ratchet's wider exits: seam {lab} attr {a} via {via}")
refs = wide
for u, fs in units.items():          # a direct ``self.x`` my statement walk did not visit
    plain = {n.attr for f in fs for n in ast.walk(f) if isinstance(n, ast.Attribute) and (
        isinstance(n.value, ast.Name) and n.value.id in hands[u] or ast.unparse(n.value) in {h + "._ctx" for h in hands[u]})
        and n.attr not in methods and n.attr != "_ctx" and not n.attr.startswith("__")}
    if plain - seen[u].reads:
        print("  UNVISITED direct reads", u, sorted(plain - seen[u].reads))
    wide[u] |= plain
refs = wide
lib.result("seam_cut_recount_with_ratchet_exits", cut(label)[0])
if "--pairs" in sys.argv:          # the ratchet's own pair tables, read out of its function unchanged but for its return
    import inspect
    src = inspect.getsource(S.seam_metrics).replace('"method_count": len(methods),', '"attr_refs": attr_refs, "attr_owners": attr_owners, "method_count": 0,', 1)
    space = dict(vars(S))
    exec(src, space)
    pkg = S.Package(lib.trees())
    roles = S.CoordinatorRoles(pkg, S.ReceiverTypes(pkg))
    got = space["seam_metrics"](pkg.classes[("coordinator", S.COORDINATOR_CLASS_NAME)], None, roles.coordinator_helpers())
    print("  ratchet total through the patched copy", got["seam_cut_total"])
    r = {(b, a) for a, bs in got["attr_refs"].items() for b in bs}
    o = {(b, a) for a, bs in got["attr_owners"].items() for b in bs}
    print("  refs only ratchet", sorted(r - by(wide)), "only mine", sorted(by(wide) - r))
    print("  owners only ratchet", sorted(o - by(owners)), "only mine", sorted(by(owners) - o))
    for lab, a in sorted(r - by(wide)):
        print("   ", a, "is spelt in", [(u, n.lineno, ast.unparse(n)) for u, fs in units.items() if label[u] == lab for f in fs for n in ast.walk(f)
                                        if isinstance(n, ast.Attribute) and n.attr == a or isinstance(n, ast.Constant) and n.value == a][:6])
refs = keep
flat, moved, sweep = [], 0, {}
for u in units:
    totals = {s: cut({**label, u: s})[0] for s in (*S.SEAM_LABELS, "core") if s != label[u]}
    sweep[u] = totals
    if all(v == total for v in totals.values()):
        flat.append(u)
    moved += any(v != total for v in totals.values())
print("  units no relabel moves:", flat)
gone = "_dhw_confidence_band"
print("  round-12 unit", gone, "is" if gone in label else "is not", "a unit of this baseline")
for u in flat:
    others = collections.Counter(a for v in units if v != u and label[v] == label[u] for a in refs[v])
    lone = [a for a in refs[u] if not others[a]]
    print(f"   flat {u}: seam {label[u]}, reads {sorted(refs[u])}, of which no seam-mate reads {lone}")
lib.result("seam_cut_recount", total)
lib.result("seam_cut_ratchet", blob["metrics"]["seam_cut_total"])
lib.result("units", len(units))
lib.result("units_some_relabel_moves", moved)
lib.result("relabels_unmoved", sum(v == total for t in sweep.values() for v in t.values()))
lib.result("relabels", sum(map(len, sweep.values())))
if "--check" in sys.argv:
    pkg = S.Package(lib.trees())
    roles = S.CoordinatorRoles(pkg, S.ReceiverTypes(pkg))
    h = roles.coordinator_helpers()
    cl = pkg.classes[("coordinator", S.COORDINATOR_CLASS_NAME)]
    sample = [(flat[0], "grid"), (flat[-1], "views")] + [(u, "grid") for u in sweep if label[u] != "grid" and sweep[u]["grid"] != total][:3]
    for u, s in sample:
        lib.result(f"ratchet_relabel_{u}_{s}", S.seam_metrics(cl, {**label, u: s}, h)["seam_cut_total"])
        print("   mine", cut({**label, u: s})[0])
lib.tail()
