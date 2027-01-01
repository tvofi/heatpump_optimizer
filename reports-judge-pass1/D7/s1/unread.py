#!/usr/bin/env python3
"""Metric: members a package class declares or stores that no package code ever loads, by kind.

Kinds: record fields (dataclass body annotations; a NamedTuple's are listed apart, an unpacking can read them) and instance attributes (``self.x = ``) of plain classes.
A load is an attribute load ``.x`` on ANY receiver, a string constant equal to x, or a splat of the whole record
(asdict/astuple/fields/vars/__dict__/__slots__/unpacking of the class by name in the module set): the name-only rule
over-counts loads, so what is left is unread whatever type a receiver has. In-place mutation loads the attribute.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/unread.py [--perturb] [--ratchet]
Instrumented: tests/structure.py:live_census, whose dead rows are read beside each name found.
Perturbation: --perturb appends, in memory, one load of the first unread field to const.py: the count falls by 1.
--ratchet adds ten unread fields to OptimizationResult: this count rises by 10, no dead row of the ratchet moves.
Baseline 9b111749; Linux x86_64. Expected: exact.
"""
import ast
import collections
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lib  # noqa: E402
S = lib.S
tr = lib.trees()


def census(tr):
    loads, strings, splat = collections.Counter(), collections.Counter(), set()
    for _p, t in tr:
        for n in ast.walk(t):
            if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load):
                loads[n.attr] += 1
            elif isinstance(n, ast.Constant) and isinstance(n.value, str):
                strings.update(n.value.split("."))     # a dotted path a view is built from reads each part
            elif isinstance(n, ast.MatchClass):
                strings.update(n.kwd_attrs)
    fields, attrs, tuples = {}, {}, {}
    for p, t in tr:
        for c in [x for x in ast.walk(t) if isinstance(x, ast.ClassDef)]:
            record = any("dataclass" in ast.unparse(d) for d in c.decorator_list) or any(
                ast.unparse(b).endswith(("NamedTuple", "TypedDict")) for b in c.bases)
            tup = any(ast.unparse(b).endswith("NamedTuple") for b in c.bases)
            for s in c.body:
                if record and tup and isinstance(s, ast.AnnAssign):
                    tuples[(p.stem, c.name, s.target.id)] = s.lineno
                elif record and isinstance(s, ast.AnnAssign) and "ClassVar" not in ast.unparse(s.annotation):
                    fields[(p.stem, c.name, s.target.id)] = s.lineno
            for f in c.body:
                if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.args.args:
                    me = f.args.args[0].arg
                    for n in ast.walk(f):
                        if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store) and isinstance(n.value, ast.Name) and n.value.id == me:
                            attrs.setdefault((p.stem, c.name, n.attr), n.lineno)
    dead = lambda k: not loads[k[2]] and not strings[k[2]]  # noqa: E731
    return ({k: v for k, v in fields.items() if dead(k)},
            {k: v for k, v in attrs.items() if dead(k) and k not in fields and not k[2].startswith("_attr_")}, len(fields), len(attrs),
            {k: v for k, v in tuples.items() if dead(k)})


f, a, nf, na, tup = census(tr)
splats = collections.Counter()
for p, t in tr:
    for n in ast.walk(t):
        if isinstance(n, ast.Call) and ast.unparse(n.func).split(".")[-1] in ("asdict", "astuple", "fields", "vars"):
            print("  SPLAT", p.stem, n.lineno, ast.unparse(n)[:110])
for kind, got in (("field", f), ("attribute", a)):
    for (m, c, n), line in sorted(got.items()):
        print(f"  UNREAD {kind} {m}.py:{line} {c}.{n}")
if "--perturb" in sys.argv:
    k = sorted(f)[0]
    for p, t in tr:
        if p.stem == "const":
            t.body.append(ast.parse(f"lambda r: r.{k[2]}").body[0])
    f2, _a, _n, _m, _t = census(tr)
    lib.result("unread_record_fields_perturbed", len(f2))
print("  NamedTuple fields no name loads (an index or an unpacking may read them; not counted):", sorted(".".join(k) for k in tup))
stores = collections.Counter(n.arg if isinstance(n, ast.keyword) else n.attr for _p, t in tr for n in ast.walk(t)
                             if isinstance(n, ast.keyword) or isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store))
print("  of the unread fields, never even written:", sorted(".".join(k) for k in f if not stores[k[2]]))


def dead_rows(trees):
    pkg = S.Package(trees)
    ds, dm, nk, dc, dn = S.live_census(trees, pkg, S.ReceiverTypes(pkg), ha_loaded=S.ha_loaded_modules(trees),
                                       dynamic_exempt={("custom_components/heatpump_optimizer/const.py", n) for n in ()})
    return {"symbols": len(ds), "methods": len(dm), "kept": len(nk), "constants": len(dc), "nested": len(dn)}, {(r[1], r[2]) for r in dc}


if "--ratchet" in sys.argv:
    before, seen = dead_rows(tr)
    found = {(c, n) for _m, c, n in (*f, *a)}
    lib.result("unread_members_a_ratchet_row_counts", len(found & seen))
    grown = lib.trees()
    for p, t in grown:
        for c in ast.walk(t):
            if isinstance(c, ast.ClassDef) and c.name == "OptimizationResult":
                c.body += ast.parse("\n".join(f"zz_{i}: float = 0.0" for i in range(10))).body
    after, _ = dead_rows(grown)
    print("  ratchet dead rows before", before, "after ten unread fields more", after)
    lib.result("ratchet_dead_rows_moved_by_ten_more", sum(before[k] != after[k] for k in before))
    lib.result("unread_record_fields_with_ten_more", len(census(grown)[0]))
lib.result("record_fields", nf)
lib.result("unread_record_fields", len(f))
HA = S.HA_CONVENTION_NAMES
used = collections.Counter()
for _p, t in tr:
    for n in ast.walk(t):
        if isinstance(n, (ast.Name, ast.Attribute)) and isinstance(n.ctx, ast.Load):
            used[n.id if isinstance(n, ast.Name) else n.attr] += 1
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            used[n.value] += 1
FNS = (ast.FunctionDef, ast.AsyncFunctionDef)
top = {(p.stem, x.name) for p, t in tr for x in t.body if isinstance(x, (*FNS, ast.ClassDef))} | {
    (p.stem, y.id) for p, t in tr for x in t.body if isinstance(x, (ast.Assign, ast.AnnAssign))
    for y in (x.targets if isinstance(x, ast.Assign) else [x.target]) if isinstance(y, ast.Name)}
print("  top-level names no code loads:", sorted(k for k in top if not used[k[1]] and k[1] not in HA and not k[1].startswith("__")))
print("  nested defs no code loads:", sorted((p.stem, g.name) for p, t in tr for o in ast.walk(t) if isinstance(o, FNS)
                                             for g in ast.walk(o) if isinstance(g, FNS) and g is not o and not used[g.name] and not g.decorator_list))
lib.result("instance_attributes", na)
lib.result("unread_instance_attributes", len(a))
lib.tail()
