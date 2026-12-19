#!/usr/bin/env python3
"""N-leaf-imports-solver detector (D14, R12 slice 1).

Command (from a tree root):
  PYTHONPATH=tests/hastub python3 harnesses/N-leaf-imports-solver/detect.py --repo . [--probe] [--all-scopes]

Property: a PURE module of custom_components/heatpump_optimizer -- one that imports neither scipy nor
homeassistant at import time itself -- must not reach scipy at import time through other package modules.
Seam  = every pure module of the package (one line each).
Count key: instance = a pure seam whose IMPORT-TIME closure (module-level imports, outside every function
body and outside a positive ``if TYPE_CHECKING:`` body, relative or absolute self-package) contains a
module that imports scipy at module level; the line names the first path found (BFS). guarded = it does not.
The key is the production import graph the interpreter executes, not a label: moving the misplaced symbol
to a pure module (the honest fix) removes the edge and the instance.
--probe additionally imports each instance in a fresh interpreter and reports whether 'scipy' is in
sys.modules afterwards (the runtime consequence), as RESULT probed_scipy_loaded=<n>.
Expected at baseline 20d2f3a9e5: see the finding; tolerance 0 (a count).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import ast
import subprocess
import sys
from collections import deque
from pathlib import Path

PKG = "custom_components.heatpump_optimizer"
BOUNDARY = {"scipy": "solver", "homeassistant": "glue"}
ALL_SCOPES = False


def module_level_imports(tree):
    out = []
    todo = list(tree.body)
    while todo:
        n = todo.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)) and not ALL_SCOPES:
            continue
        if isinstance(n, ast.If):
            t = n.test
            is_tc = (isinstance(t, ast.Name) and t.id == "TYPE_CHECKING") or (
                isinstance(t, ast.Attribute) and t.attr == "TYPE_CHECKING")
            if is_tc:
                todo.extend(n.orelse)
                continue
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            out.append(n)
        todo.extend(ast.iter_child_nodes(n))
    return out


def analyse(root: Path):
    pdir = root / "custom_components" / "heatpump_optimizer"
    mods = {p.stem: p for p in sorted(pdir.glob("*.py"))}
    edges, roots, lines = {}, {}, {}
    for name, path in mods.items():
        tree = ast.parse(path.read_text(), str(path))
        e, r = {}, set()
        for n in module_level_imports(tree):
            if isinstance(n, ast.Import):
                for a in n.names:
                    if a.name.startswith(PKG + "."):
                        tgt = a.name[len(PKG) + 1:].split(".")[0]
                        if tgt in mods:
                            e.setdefault(tgt, n.lineno)
                    else:
                        r.add(a.name.split(".")[0])
            else:
                if n.level:
                    src = n.module or ""
                elif n.module and (n.module == PKG or n.module.startswith(PKG + ".")):
                    src = n.module[len(PKG) + 1:] if n.module != PKG else ""
                else:
                    if n.module:
                        r.add(n.module.split(".")[0])
                    continue
                if src:
                    tgt = src.split(".")[0]
                    if tgt in mods:
                        e.setdefault(tgt, n.lineno)
                else:
                    for a in n.names:
                        if a.name in mods:
                            e.setdefault(a.name, n.lineno)
                    e.setdefault("__init__", n.lineno)
        e.pop(name, None)
        edges[name], roots[name] = e, r
    return mods, edges, roots


def path_to_solver(edges, roots, start):
    prev = {start: None}
    q = deque([start])
    while q:
        m = q.popleft()
        if m != start and "scipy" in roots[m]:
            chain = []
            while m is not None:
                chain.append(m)
                m = prev[m]
            return list(reversed(chain))
        for t in edges.get(m, {}):
            if t not in prev:
                prev[t] = m
                q.append(t)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--all-scopes", action="store_true", help="also follow function-scope (lazy) imports; secondary reading")
    a = ap.parse_args()
    global ALL_SCOPES
    ALL_SCOPES = a.all_scopes
    root = Path(a.repo).resolve()
    mods, edges, roots = analyse(root)
    pure = [m for m in mods if not (roots[m] & set(BOUNDARY))]
    inst = []
    for m in pure:
        chain = path_to_solver(edges, roots, m)
        rel = f"custom_components/heatpump_optimizer/{m}.py"
        if chain:
            first = chain[1]
            ln = edges[m][first]
            inst.append(m)
            print(f"instance {rel}:{ln} reaches scipy via {' -> '.join(chain)}")
        else:
            print(f"guarded  {rel}")
    if a.probe:
        loaded = 0
        env = dict(os.environ, PYTHONPATH=str(root / "tests" / "hastub") + os.pathsep + str(root))
        for m in inst:
            r = subprocess.run([sys.executable, "-c",
                                f"import sys, {PKG}.{m}; print('scipy' in sys.modules)"],
                               cwd=root, env=env, capture_output=True, text=True)
            ok = r.stdout.strip().endswith("True")
            loaded += ok
            print(f"probe {m}: scipy_loaded={r.stdout.strip() or r.stderr.strip()[-120:]}")
        print(f"RESULT probed_scipy_loaded={loaded}")
    print(f"RESULT seams={len(pure)} instances={len(inst)}")


if __name__ == "__main__":
    main()
