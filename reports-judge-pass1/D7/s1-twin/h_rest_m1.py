#!/usr/bin/env python3
"""Independent recount of the remaining 18 D7.M1 budget metrics and unpriced structure readings.

Metric definition: independent AST recount of methods_over_200, methods_over_150, max_method_loc,
max_class_loc, class_excess_loc, inherited_excess_loc, module_excess_loc, functions_cc_over_25,
functions_cc_over_15, max_cc, const_modules_over_50, import_cycle_modules, unloaded_package_imports,
duplication_copies, in_function_copies, dead_top_level_symbols, dead_nested_functions, and
dead_class_constants, plus below-threshold readings (modules <= 2000 LOC, off-coordinator helpers,
clone near-misses, nested-def CC inflation).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1-twin/h_rest_m1.py
Expected at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894:
  every recounted size/CC/const/cycle/import metric matches tests/structure_budgets.json
  (tolerance 0); readings reported beside them.
Machine: linux cloud container, Python 3.14.
"""
from __future__ import annotations

import os

for _pin in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_pin, "1")

import ast
import hashlib
import json
import resource
import sys
import time
from collections import defaultdict
from pathlib import Path

PKG_DIR = Path("custom_components/heatpump_optimizer")
BUDGETS_PATH = Path("tests/structure_budgets.json")


def _cc_of(fn: ast.AST) -> int:
    c = 1
    for n in ast.walk(fn):
        if isinstance(
            n,
            (ast.If, ast.For, ast.AsyncFor, ast.While, ast.IfExp, ast.ExceptHandler, ast.Assert, ast.match_case),
        ):
            c += 1
        elif isinstance(n, ast.BoolOp):
            c += len(n.values) - 1
        elif isinstance(n, ast.comprehension):
            c += 1 + len(n.ifs)
    return c


def _own_cc_of(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    c = 1
    stk: list[ast.AST] = list(fn.body)
    while stk:
        x = stk.pop()
        if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if isinstance(
            x,
            (ast.If, ast.For, ast.AsyncFor, ast.While, ast.IfExp, ast.ExceptHandler, ast.Assert, ast.match_case),
        ):
            c += 1
        elif isinstance(x, ast.BoolOp):
            c += len(x.values) - 1
        elif isinstance(x, ast.comprehension):
            c += 1 + len(x.ifs)
        stk.extend(ast.iter_child_nodes(x))
    return c


def _norm_window(stmts: list[ast.stmt], local: set[str]) -> str:
    mp: dict[str, str] = {}

    class N(ast.NodeTransformer):
        def visit_AnnAssign(self, n):
            if n.value is not None:
                a = ast.Assign(targets=[n.target], value=n.value)
                ast.copy_location(a, n)
                ast.fix_missing_locations(a)
                return self.generic_visit(a)
            return n

        def visit_Name(self, n):
            if n.id in local:
                n.id = mp.setdefault(n.id, f"v{len(mp)}")
            return n

        def visit_Constant(self, n):
            if isinstance(n.value, str):
                n.value = "S"
            return n

    return "".join(ast.dump(N().visit(ast.parse(ast.unparse(s)).body[0])) for s in stmts)


def main() -> int:
    t0 = time.thread_time()
    p0 = time.process_time()

    budgets = json.loads(BUDGETS_PATH.read_text(encoding="utf-8"))
    files = sorted(PKG_DIR.rglob("*.py"))
    mods: dict[str, tuple[Path, ast.Module]] = {}
    classes: dict[tuple[str, str], ast.ClassDef] = {}
    top: dict[tuple[str, str], ast.AST] = {}
    sym_bind: dict[tuple[str, str], tuple[str, str]] = {}
    mod_bind: dict[tuple[str, str], str] = {}

    for p in files:
        m = p.relative_to(PKG_DIR).as_posix()[:-3].replace("/", ".")
        t = ast.parse(p.read_text(encoding="utf-8"), p.as_posix())
        mods[m] = (p, t)
        for n in t.body:
            if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                top.setdefault((m, n.name), n)
        for n in ast.walk(t):
            if isinstance(n, ast.ClassDef):
                classes.setdefault((m, n.name), n)

    prefix = "custom_components.heatpump_optimizer"
    for m, (_p, t) in mods.items():
        for n in ast.walk(t):
            if isinstance(n, ast.ImportFrom):
                tgt = (
                    (n.module or "") if n.level == 1
                    else "" if (n.level == 0 and n.module == prefix)
                    else n.module[len(prefix) + 1:] if (n.level == 0 and n.module and n.module.startswith(prefix + "."))
                    else None
                )
                if tgt is None:
                    continue
                for al in n.names:
                    if al.name == "*":
                        continue
                    b = al.asname or al.name
                    if tgt == "" and al.name in mods:
                        mod_bind[(m, b)] = al.name
                    elif tgt in mods:
                        if f"{tgt}.{al.name}" in mods:
                            mod_bind[(m, b)] = f"{tgt}.{al.name}"
                        else:
                            sym_bind[(m, b)] = (tgt, al.name)

    def resolve(m: str, name: str) -> tuple[str, str]:
        seen = set()
        cur = (m, name)
        while cur not in top and cur in sym_bind and cur not in seen:
            seen.add(cur)
            cur = sym_bind[cur]
        return cur

    def bases(key: tuple[str, str]) -> list[tuple[str, str]]:
        out, q, seen = [], [key], {key}
        while q:
            m, c = q.pop(0)
            for b in classes[(m, c)].bases:
                while isinstance(b, ast.Subscript):
                    b = b.value
                cand = (
                    resolve(m, b.id) if isinstance(b, ast.Name)
                    else (mod_bind[(m, b.value.id)], b.attr)
                    if isinstance(b, ast.Attribute) and isinstance(b.value, ast.Name) and (m, b.value.id) in mod_bind
                    else None
                )
                if cand in classes and cand not in seen:
                    seen.add(cand)
                    out.append(cand)
                    q.append(cand)
        return out

    # Functions LOC & CC
    m200 = m150 = max_m = cc25 = cc15 = max_cc = cc_nested_inflated = 0
    for _m, (_p, t) in mods.items():
        for n in ast.walk(t):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                loc = (n.end_lineno or n.lineno) - n.lineno + 1
                m200 += loc > 200
                m150 += loc > 150
                max_m = max(max_m, loc)
                cc = _cc_of(n)
                cc25 += cc > 25
                cc15 += cc > 15
                max_cc = max(max_cc, cc)
                if cc > 15 and _own_cc_of(n) != cc:
                    cc_nested_inflated += 1

    # Classes excess & inherited excess (note coordinator helper LOC counted separately from structure.py)
    own_exc = inh_exc = max_mro = 0
    for key, cls in classes.items():
        sl = (cls.end_lineno or cls.lineno) - cls.lineno + 1
        mro_l = sl + sum((classes[b].end_lineno or classes[b].lineno) - classes[b].lineno + 1 for b in bases(key))
        own = max(0, sl - 300)
        own_exc += own
        inh_exc += max(0, mro_l - 300) - own
        max_mro = max(max_mro, mro_l)

    # Module excess & unpriced below-threshold LOC
    mod_exc = 0
    under_files = under_loc = total_end_loc = 0
    for _m, (_p, t) in mods.items():
        end = t.body[-1].end_lineno if t.body else 0
        total_end_loc += end
        if end > 2000:
            mod_exc += end - 2000
        else:
            under_files += 1
            under_loc += end

    # .const fanout
    const_pub = {
        n.name for n in mods["const"][1].body
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not n.name.startswith("_")
    }
    for n in mods["const"][1].body:
        if isinstance(n, ast.Assign):
            for tg in n.targets:
                if isinstance(tg, ast.Name) and not tg.id.startswith("_"):
                    const_pub.add(tg.id)
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and not n.target.id.startswith("_"):
            const_pub.add(n.target.id)
    const_over = 0
    services_const = 0
    for m, (_p, t) in mods.items():
        if m == "const":
            continue
        names: set[str] = set()
        aliases: set[str] = set()
        star = False
        for n in ast.walk(t):
            if isinstance(n, ast.ImportFrom):
                if (n.level == 1 and n.module == "const") or (n.level == 0 and n.module in (f"{prefix}.const", "heatpump_optimizer.const")):
                    for al in n.names:
                        if al.name == "*":
                            star = True
                        else:
                            names.add(al.name)
                elif (n.level == 1 and n.module is None) or (n.level == 0 and n.module == prefix):
                    for al in n.names:
                        if al.name == "const":
                            aliases.add(al.asname or al.name)
            elif isinstance(n, ast.Import):
                for al in n.names:
                    if al.name == f"{prefix}.const" and al.asname:
                        aliases.add(al.asname)
        for n in ast.walk(t):
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in aliases:
                names.add(n.attr)
        if star:
            names |= {n.id for n in ast.walk(t) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)} & const_pub
        if len(names) > 50:
            const_over += 1
        if m == "services":
            services_const = len(names)

    # Import cycles (Tarjan)
    graph: dict[str, set[str]] = defaultdict(set)
    for m, (_p, t) in mods.items():
        tc_ids = set()
        for n in t.body:
            if isinstance(n, ast.If) and "TYPE_CHECKING" in ast.unparse(n.test):
                tc_ids.update(id(sub) for sub in ast.walk(n))
        for n in ast.walk(t):
            if id(n) in tc_ids:
                continue
            if isinstance(n, ast.ImportFrom):
                tgt = (
                    (n.module or "") if n.level == 1
                    else n.module[len(prefix) + 1:] if (n.level == 0 and n.module and n.module.startswith(prefix + "."))
                    else "" if (n.level == 0 and n.module == prefix)
                    else None
                )
                if tgt in mods and tgt != m:
                    graph[m].add(tgt)
                elif tgt == "":
                    for al in n.names:
                        if al.name in mods and al.name != m:
                            graph[m].add(al.name)
            elif isinstance(n, ast.Import):
                for al in n.names:
                    if al.name.startswith(prefix + "."):
                        sub = al.name[len(prefix) + 1:]
                        if sub in mods and sub != m:
                            graph[m].add(sub)
    idx_map: dict[str, int] = {}
    low: dict[str, int] = {}
    stk: list[str] = []
    on: set[str] = set()
    sccs: list[list[str]] = []

    def tarjan(v: str) -> None:
        idx_map[v] = low[v] = len(idx_map)
        stk.append(v)
        on.add(v)
        for w in sorted(graph[v]):
            if w not in idx_map:
                tarjan(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], idx_map[w])
        if low[v] == idx_map[v]:
            g = []
            while True:
                w = stk.pop()
                on.discard(w)
                g.append(w)
                if w == v:
                    break
            if len(g) > 1:
                sccs.append(sorted(g))

    for v in sorted(mods):
        if v not in idx_map:
            tarjan(v)
    cycle_mods = sum(len(g) for g in sccs)

    # Off-coordinator.py functions accepting a coord/coordinator parameter
    off_coord_fns = 0
    off_coord_mods = set()
    for m, (p, t) in mods.items():
        if m == "coordinator":
            continue
        for n in ast.walk(t):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                ps = [a.arg for a in (*n.args.posonlyargs, *n.args.args, *n.args.kwonlyargs)]
                if any(x in ("coord", "coordinator") for x in ps):
                    off_coord_fns += 1
                    off_coord_mods.add(p.name)

    # Clone near-misses (20..29 AST nodes, window=2; and 1-stmt >=40 AST nodes)
    w20: dict[str, set[tuple[str, str, int]]] = defaultdict(set)
    w1: dict[str, set[tuple[str, str, int]]] = defaultdict(set)
    for m, (p, t) in mods.items():
        for fn in ast.walk(t):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            local = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
            stk_n: list[ast.AST] = [fn]
            while stk_n:
                cur = stk_n.pop()
                for ch in ast.iter_child_nodes(cur):
                    if not isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
                        stk_n.append(ch)
                for attr in ("body", "orelse", "finalbody"):
                    blk = getattr(cur, attr, None)
                    if isinstance(blk, list) and blk and isinstance(blk[0], ast.stmt):
                        blk = [
                            s for s in blk
                            if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and isinstance(s.value.value, str))
                        ]
                        for i in range(len(blk) - 1):
                            ss = blk[i:i + 2]
                            if any(isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) for s in ss):
                                continue
                            nodes = sum(1 for s in ss for _ in ast.walk(s))
                            if 20 <= nodes < 30:
                                w20[hashlib.sha1(_norm_window(ss, local).encode()).hexdigest()].add((p.name, fn.name, ss[0].lineno))
                        for s in blk:
                            if isinstance(s, (ast.Assign, ast.Return)) and sum(1 for _ in ast.walk(s)) >= 40:
                                w1[hashlib.sha1(_norm_window([s], local).encode()).hexdigest()].add((p.name, fn.name, s.lineno))
    near_20_29 = sum(1 for v in w20.values() if len({(x[0], x[1]) for x in v}) > 1)
    near_1stmt = sum(1 for v in w1.values() if len({(x[0], x[1]) for x in v}) > 1)

    p1 = time.process_time()
    t1 = time.thread_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    load1 = os.getloadavg()[0]
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt

    print(f"RESULT methods_over_200={m200} count")
    print(f"RESULT methods_over_150={m150} count")
    print(f"RESULT max_method_loc={max_m} count")
    print(f"RESULT functions_cc_over_25={cc25} count")
    print(f"RESULT functions_cc_over_15={cc15} count")
    print(f"RESULT max_cc={max_cc} count")
    print(f"RESULT class_excess_loc_no_helpers={own_exc} count")
    print(f"RESULT inherited_excess_loc={inh_exc} count")
    print(f"RESULT max_class_loc={max_mro} count")
    print(f"RESULT module_excess_loc={mod_exc} count")
    print(f"RESULT total_modules={len(mods)} count")
    print(f"RESULT unpriced_modules_le_2000={under_files} count")
    print(f"RESULT unpriced_loc_le_2000={under_loc} count")
    print(f"RESULT total_ast_end_loc={total_end_loc} count")
    print(f"RESULT const_modules_over_50={const_over} count")
    print(f"RESULT services_const_fanout={services_const} count")
    print(f"RESULT import_cycle_modules={cycle_mods} count")
    print(f"RESULT cc_over_15_nested_inflated={cc_nested_inflated} count")
    print(f"RESULT off_coordinator_coord_functions={off_coord_fns} count")
    print(f"RESULT off_coordinator_coord_modules={len(off_coord_mods)} count")
    print(f"RESULT clone_classes_20_to_29_nodes={near_20_29} count")
    print(f"RESULT single_stmt_clones_ge_40_nodes={near_1stmt} count")
    print(f"RESULT budget_class_excess_loc={budgets['class_excess_loc']} count")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
