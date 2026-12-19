"""D14 detector, class P10: CPU work (a model kernel, a fit, a solve) reachable on
the event loop or on a GIL-holding executor thread rather than only in the process
worker.  Static complement of tests/replay.py's runtime barrier (P10 #1658): it lists
EVERY kernel call site in the package, not only those a replayed day reaches.

Command:  PYTHONPATH=tests/hastub python3 harnesses/P10/detect.py --repo .
Property: every call site of a CPU kernel in custom_components/ sits in a function
          whose every reaching route crosses a process-worker hop.
Kernels:  ThermalModel.simulate_* (names derived from thermal_model.py), the sysid
          entry points (identify, identify_slab, _size_step_power, _unadoptable),
          HeatPumpOptimizer.optimize, scipy minimize/linprog/least_squares/curve_fit,
          numpy.linalg solve/lstsq/inv/pinv/cholesky (receiver must name linalg).
          A site inside a kernel's own body is not a seam (outermost call counts).
Routes:   call graph over the package (AST).  LOOP roots: every `async def`, every
          @callback, every @property/@cached_property in an entity platform module.
          Hops: a function passed to *await_process* / *run_in_process* / *off_loop*
          -> WORKER; passed to async_add_executor_job / run_in_executor / to_thread ->
          EXECUTOR, except inside an `except ...Unavailable` handler -> FALLBACK (the
          #511 trade the runtime barrier accepts; not counted).
Resolution (under-approximating, so a listed route is a real call chain):
          f()          -> a def f in the same file, else in the package module f was
                          imported from (`from .m import f`);
          self.f()     -> a def f in the same file;
          mod.f()      -> a def f in package module `mod` (`from . import mod`);
          other.f()    -> the package's def f only if exactly one exists and f is
                          not a method name of a logger/dict/list/str/set/Task.
Key:      the routes that reach the enclosing function of each kernel call site.
Seams:    kernel call sites. instance = reached on loop or executor (route chain
          printed); guarded = reached only via worker/fallback; unreached = no root
          reaches it (listed, not counted as instance).
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
import ast
import os
import sys
from collections import defaultdict

argv = sys.argv[1:]
REPO = os.path.abspath(argv[argv.index("--repo") + 1] if "--repo" in argv else os.getcwd())
PKG = os.path.join(REPO, "custom_components")
PLATFORMS = {"sensor.py", "binary_sensor.py", "climate.py", "button.py", "switch.py",
             "datetime.py", "number.py", "select.py", "entity.py", "water_heater.py"}
FIXED_KERNELS = {"identify", "identify_slab", "_size_step_power", "_unadoptable", "optimize",
                 "minimize", "linprog", "least_squares", "curve_fit"}
LINALG = {"solve", "lstsq", "inv", "pinv", "cholesky"}
WORKER_HOP = ("await_process", "run_in_process", "off_loop")
EXEC_HOP = ("async_add_executor_job", "run_in_executor", "to_thread")
# Method names a stdlib object answers (a logger's .error, a dict's .get): a call
# `other.error()` is never resolved to a package def of that name.
import asyncio as _aio, logging as _lg
BUILTIN_METHODS = set().union(*(dir(t) for t in (_lg.Logger, dict, list, str, set, bytes, _aio.Task, _aio.Event)))


def dotted(n):
    if isinstance(n, ast.Name):
        return n.id
    if isinstance(n, ast.Attribute):
        b = dotted(n.value)
        return f"{b}.{n.attr}" if b else n.attr
    return None


def ref_of(n):
    """(kind, receiver, name) for a callee / function reference expression."""
    if isinstance(n, ast.Call) and dotted(n.func) and dotted(n.func).endswith("partial") and n.args:
        n = n.args[0]
    if isinstance(n, ast.Name):
        return ("bare", None, n.id)
    if isinstance(n, ast.Attribute):
        recv = dotted(n.value)
        if recv in ("self", "cls"):
            return ("self", None, n.attr)
        return ("attr", recv, n.attr)
    return None


def main():
    mods = {}
    for root, _d, files in os.walk(PKG):
        for f in sorted(files):
            if f.endswith(".py"):
                p = os.path.join(root, f)
                try:
                    mods[os.path.relpath(p, REPO)] = ast.parse(open(p, encoding="utf-8").read())
                except SyntaxError:
                    pass
    file_of_mod = {os.path.basename(r)[:-3]: r for r in mods}
    kernels = set(FIXED_KERNELS)
    for rel, t in mods.items():
        if rel.endswith("thermal_model.py"):
            kernels |= {n.name for n in ast.walk(t)
                        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("simulate_")}
    funcs, by_name, by_file_name = {}, defaultdict(set), defaultdict(set)
    imports = defaultdict(dict)    # rel -> {local name: (module rel, symbol or None)}
    edges = defaultdict(set)       # fid -> {(ref, hop)}
    roots, sites = set(), []
    for rel, t in mods.items():
        for n in ast.walk(t):
            if isinstance(n, ast.ImportFrom) and n.level >= 1:
                for a in n.names:
                    local = a.asname or a.name
                    if n.module:
                        m = file_of_mod.get(n.module.split(".")[-1])
                        if m:
                            imports[rel][local] = (m, a.name)
                    else:
                        m = file_of_mod.get(a.name)
                        if m:
                            imports[rel][local] = (m, None)
    for rel, t in mods.items():
        base = os.path.basename(rel)

        def visit(node, owner, fallback=False):
            for ch in ast.iter_child_nodes(node):
                if isinstance(ch, ast.ExceptHandler) and ch.type is not None and "Unavailable" in ast.unparse(ch.type):
                    visit(ch, owner, True)
                    continue
                if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    fid = f"{rel}:{ch.lineno}:{ch.name}"
                    funcs[fid] = (rel, ch)
                    by_name[ch.name].add(fid)
                    by_file_name[(rel, ch.name)].add(fid)
                    decos = {(dotted(d.func if isinstance(d, ast.Call) else d) or "").rsplit(".", 1)[-1]
                             for d in ch.decorator_list}
                    if isinstance(ch, ast.AsyncFunctionDef) or "callback" in decos or (
                            base in PLATFORMS and decos & {"property", "cached_property"}):
                        roots.add(fid)
                    if owner is not None:
                        edges[owner].add((("self", None, ch.name), None))
                    visit(ch, fid)
                    continue
                if owner is not None and isinstance(ch, ast.Call):
                    r = ref_of(ch.func)
                    nm = r[2] if r else None
                    if nm and any(h in nm for h in WORKER_HOP):
                        for a in ch.args:
                            ra = ref_of(a)
                            if ra:
                                edges[owner].add((ra, "worker"))
                    elif nm in EXEC_HOP:
                        refs = [ref_of(a) for a in ch.args[:1]]
                        for ra in refs:
                            if ra:
                                route = ("worker" if ra[2] == "_run_in_process"
                                         else "fallback" if fallback else "executor")
                                edges[owner].add((ra, route))
                    elif r:
                        edges[owner].add((r, None))
                        is_k = (nm in kernels) or (nm in LINALG and "linalg" in (dotted(ch.func) or ""))
                        if is_k and funcs[owner][1].name not in kernels:
                            sites.append((rel, ch.lineno, nm, owner))
                visit(ch, owner, fallback)
        visit(t, None)

    def resolve(src_rel, ref):
        kind, recv, name = ref
        if kind == "self":
            return by_file_name.get((src_rel, name), set())
        if kind == "bare":
            local = by_file_name.get((src_rel, name))
            if local:
                return local
            imp = imports[src_rel].get(name)
            if imp and imp[1]:
                return by_file_name.get((imp[0], imp[1]), set())
            return set()
        imp = imports[src_rel].get((recv or "").split(".")[0])
        if imp and imp[1] is None and "." not in (recv or ""):
            return by_file_name.get((imp[0], name), set())
        if name in BUILTIN_METHODS:
            return set()
        cands = by_name.get(name, set())
        return cands if len(cands) == 1 else set()

    ctx, parent = defaultdict(set), {}
    work = [(r, "loop") for r in roots]
    while work:
        fid, route = work.pop()
        if route in ctx[fid]:
            continue
        ctx[fid].add(route)
        for ref, hop in edges[fid]:
            for tgt in resolve(funcs[fid][0], ref):
                nr = hop or route
                if nr not in ctx[tgt]:
                    parent.setdefault((tgt, nr), (fid, route))
                work.append((tgt, nr))
    inst = unreached = 0
    rows = []
    for rel, ln, k, fid in sorted(sites):
        routes = ctx[fid]
        bad = routes & {"loop", "executor"}
        if bad:
            inst += 1
            r = "loop" if "loop" in bad else "executor"
            chain, node = [], (fid, r)
            while node in parent and len(chain) < 15:
                node = parent[node]
                chain.append(f"{node[0].rsplit(':', 1)[-1]}@{os.path.basename(node[0].split(':')[0])}:{node[0].split(':')[1]}")
            status = f"instance ({'+'.join(sorted(bad))}) via {' <- '.join(chain)}"
        elif routes:
            status = f"guarded ({'+'.join(sorted(routes))})"
        else:
            unreached += 1
            status = "unreached"
        rows.append(f"{rel}:{ln}: {k} in {funcs[fid][1].name} {status}")
    print("\n".join(rows))
    print(f"RESULT kernels={len(kernels)} functions={len(funcs)} roots={len(roots)} unreached={unreached}")
    print(f"RESULT seams={len(sites)} instances={inst}")


if __name__ == "__main__":
    main()
