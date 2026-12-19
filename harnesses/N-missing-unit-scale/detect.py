#!/usr/bin/env python3
"""D14 detector, class N-missing-unit-scale.

Property: wherever the integration recognises a declared unit (a lookup in, or
a positive membership test against, a unit table: a module-level name matching
UNIT / MINOR_UNITS / _TO_<unit>), the scale that unit implies must be applied
to the value before it leaves the function.

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 <abs>/detect.py --repo .
Seams: every (function, table-read) site in custom_components/ (AST).
Classification:
  guarded  - the looked-up factor reaches arithmetic or is returned (delegated),
             or a minor-unit branch carries its /100 (or *0.01) scale;
  delegated- the table is handed to a helper whose own lookup is a seam;
  gate     - the read only routes/validates (`not in`, a comparison, a branch
             that applies no arithmetic to the value) -- not applicable;
  instance - a positive recognition whose branch returns arithmetic on the value
             without the factor (a minor-unit branch with no 100 scale, or a
             factor-table branch that never reads the factor).
Count's key, part 2 (dynamic, production value): every converter
``inputs.normalize_*(value, unit)`` is driven with every key of its table (and
``normalize_price_per_kwh`` with every minor/major money unit over every energy
unit); a delivered value != value * declared factor is an instance.
Expected at baseline 20d2f3a9e: instances=0.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, ast, re, sys

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
ap.add_argument("--pkg", default="custom_components")
ap.add_argument("--no-probe", action="store_true")
a = ap.parse_args()
repo = os.path.abspath(a.repo)
TABLE = re.compile(r"(UNIT|_TO_(KWH|KW|C|KG_S|MM|MS)$)")
MINOR = re.compile(r"MINOR")


def is_table(n):
    if isinstance(n, ast.Name) and n.id.startswith("CONF_"):
        return False
    return isinstance(n, ast.Name) and TABLE.search(n.id) and n.id.isupper() or (
        isinstance(n, ast.Name) and n.id.startswith("_") and TABLE.search(n.id) and n.id[1:].isupper())


def has_scale(node):
    for m in ast.walk(node):
        if isinstance(m, ast.Constant) and isinstance(m.value, (int, float)) and m.value in (100, 100.0, 0.01):
            return True
    return False


def arith_on(node):
    return any(isinstance(m, ast.BinOp) for m in ast.walk(node))


seams = []
for root, _, files in os.walk(os.path.join(repo, a.pkg)):
    for fn in sorted(files):
        if not fn.endswith(".py"):
            continue
        p = os.path.join(root, fn)
        rel = os.path.relpath(p, repo)
        tree = ast.parse(open(p, encoding="utf-8").read())
        parents = {}
        for n in ast.walk(tree):
            for c in ast.iter_child_nodes(n):
                parents[c] = n
        funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        for f in funcs:
            for n in ast.walk(f):
                # skip nested functions' nodes counted by their own def
                up, owner = n, None
                while up in parents:
                    up = parents[up]
                    if isinstance(up, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        owner = up
                        break
                if owner is not f:
                    continue
                kind = None
                if isinstance(n, ast.Compare) and len(n.ops) == 1 and is_table(n.comparators[0]) \
                        and isinstance(n.ops[0], (ast.In, ast.NotIn)):
                    t = n.comparators[0].id
                    if isinstance(n.ops[0], ast.NotIn):
                        kind = "gate"
                    else:
                        par = parents.get(n)
                        while par is not None and not isinstance(par, (ast.If, ast.IfExp, ast.stmt)):
                            par = parents.get(par)
                        if isinstance(par, (ast.If, ast.IfExp)):
                            body = par.body if isinstance(par, ast.If) else [par.body]
                            reads_factor = any(isinstance(m, ast.Subscript) and is_table(m.value)
                                               for b in body for m in ast.walk(b))
                            arith = any(arith_on(b) for b in body)
                            if MINOR.search(t):
                                kind = "guarded" if any(has_scale(b) for b in body) else "instance"
                            elif reads_factor:
                                kind = "guarded"
                            elif arith:
                                kind = "instance"
                            else:
                                kind = "gate"
                        else:
                            kind = "gate"
                elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" \
                        and is_table(n.func.value) or isinstance(n, ast.Subscript) and is_table(n.value) \
                        and isinstance(n.ctx, ast.Load):
                    t = (n.func.value if isinstance(n, ast.Call) else n.value).id
                    par = parents.get(n)
                    while isinstance(par, (ast.BoolOp, ast.Subscript, ast.Call, ast.IfExp)) and not isinstance(par, ast.stmt):
                        if isinstance(par, ast.Call) and getattr(par.func, "id", "") != "float":
                            break
                        par = parents.get(par)
                    if isinstance(par, ast.Compare):
                        kind = "gate"
                    elif isinstance(par, (ast.BinOp, ast.Return, ast.Tuple)):
                        kind = "guarded"
                    elif isinstance(par, ast.Assign):
                        names = {m.id for tg in par.targets for m in ast.walk(tg) if isinstance(m, ast.Name)}
                        used = [m for m in ast.walk(f) if isinstance(m, ast.Name) and m.id in names
                                and isinstance(m.ctx, ast.Load)]
                        ok = False
                        for u in used:
                            q = parents.get(u)
                            while isinstance(q, (ast.Tuple, ast.Call)) and getattr(getattr(q, "func", None), "id", "float") == "float":
                                q = parents.get(q)
                            if isinstance(q, (ast.BinOp, ast.Return)):
                                ok = True
                        # an unpacked spec (offset, factor) feeds arithmetic by its parts
                        if not ok:
                            for st in ast.walk(f):
                                if isinstance(st, ast.Assign) and isinstance(st.value, ast.Name) and st.value.id in names:
                                    nn = {m.id for tg in st.targets for m in ast.walk(tg) if isinstance(m, ast.Name)}
                                    ok = any(isinstance(parents.get(m), ast.BinOp) for m in ast.walk(f)
                                             if isinstance(m, ast.Name) and m.id in nn and isinstance(m.ctx, ast.Load))
                        kind = "guarded" if ok else "instance"
                    else:
                        kind = "guarded" if arith_on(par) else "gate"
                elif isinstance(n, ast.Call) and any(is_table(x) for x in n.args):
                    t = next(x for x in n.args if is_table(x)).id
                    kind = "delegated"
                if kind:
                    seams.append((f"{rel}:{n.lineno}", f.name, t, kind))

probe_inst = 0
probes = []
if not a.no_probe:
    sys.path[:0] = [os.path.join(repo, "tests", "hastub"), os.path.join(repo, a.pkg)]
    try:
        from heatpump_optimizer import inputs as I, const as C
        cases = []
        for k, fac in C.POWER_UNIT_TO_KW.items():
            cases.append(("normalize_power_kw", k, fac))
        for k, fac in C.FLOW_UNIT_TO_KG_S.items():
            cases.append(("normalize_flow_kg_s", k, fac))
        for k, fac in C.ENERGY_UNIT_TO_KWH.items():
            cases.append(("normalize_energy_kwh", k, fac))
        for k, (off, fac) in C.TEMPERATURE_UNIT_TO_C.items():
            cases.append(("normalize_temperature_c", k, ("t", off, fac)))
        for e, ef in C.PRICE_ENERGY_TO_KWH.items():
            for m in sorted(C.PRICE_MINOR_UNITS):
                cases.append(("normalize_price_per_kwh", f"{m}/{e}", ef / 100.0))
            for m in sorted(C.PRICE_MAJOR_SYMBOLS) + ["SEK"]:
                cases.append(("normalize_price_per_kwh", f"{m}/{e}", ef))
        v = 7.0
        for fname, unit, fac in cases:
            got = getattr(I, fname)(v, unit)
            want = (v + fac[1]) * fac[2] if isinstance(fac, tuple) else v * fac
            bad = got is None or abs(got - want) > 1e-9 * max(1.0, abs(want))
            probe_inst += bad
            if bad:
                probes.append(f"PROBE inputs.{fname}({v}, {unit!r}) = {got} want {want} instance")
        print(f"PROBE cases={len(cases)} mismatches={probe_inst}")
    except Exception as e:  # a tree without these symbols (the fixture) probes nothing
        print(f"PROBE skipped: {type(e).__name__}: {e}")

for s in seams:
    print("SEAM", *s)
for p in probes:
    print(p)
inst = sum(1 for s in seams if s[3] == "instance") + probe_inst
print(f"RESULT seams={len(seams)} instances={inst}")
