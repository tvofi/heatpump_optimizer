"""Enumerate the instances behind duplication_copies, shape_copies, literal_clone_copies and the
coord_footprint charged contributors, as vector.py measures them (all counters on).

    PYTHONPATH=tests/hastub python3 harnesses/enumerate_clones.py [ROOT] [--only dup,shape,lit,fp]

Run from the repository root (ROOT defaults to '.'). Read-only: measures a flattened temp copy.
"""
from __future__ import annotations

import ast
import sys
import tempfile
from pathlib import Path

REPO = Path.cwd()
sys.path.insert(0, str(REPO / "tools" / "audit"))
from archscore import counters as K  # noqa: E402
from archscore import vector as V  # noqa: E402
from archscore.metrics import common as C, footprint, literal_clones, shapes  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith("--")]
only = set()
for a in sys.argv[1:]:
    if a.startswith("--only"):
        only = set(a.split("=", 1)[1].split(","))
root = Path(args[0] if args else ".").resolve()
want = lambda k: not only or k in only  # noqa: E731

with tempfile.TemporaryDirectory() as tmp:
    flat = Path(tmp)
    K.flatten(root, flat, inline=True)
    pkgdir = flat / "custom_components" / "heatpump_optimizer"
    if want("dup"):
        S = V.load_structure(flat)
        trees = [(p, ast.parse(p.read_text())) for p in sorted(pkgdir.glob("*.py"))]
        groups = K.gapped_clones(S, trees)
        print(f"== duplication_copies = {sum(len(g) for g in groups)} ({len(groups)} groups)")
        for g in groups:
            print("  group:", " | ".join(f"{r}:{ln} {fn}" for r, fn, ln in g))
        g0 = S.duplicate_clones(trees) if hasattr(S, "duplicate_clones") else []
        print(f"   (structure adjacent-window census: {sum(len(x) for x in g0)} copies)")
    if want("shape"):
        cls = shapes.classes(flat)
        print(f"== shape_copies = {sum(len(g) for g in cls)} ({len(cls)} classes)")
        pkg = C.load(str(flat))
        for g in cls:
            locs = []
            for mem in g:
                m, q = mem.split(":", 1)
                node = pkg.mods[m].tree
                for part in q.split("."):
                    node = next(c for c in ast.walk(node) if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and c.name == part and c is not node)
                locs.append(f"{m}.py:{node.lineno} {q}")
            print("  class:", " | ".join(locs))
    if want("lit"):
        sp = literal_clones.specs(flat)
        print(f"== literal_clone_copies = {sum(len(v) for v in sp.values())} ({len(sp)} classes)")
        src = {p.stem: p.read_text().splitlines() for p in pkgdir.glob("*.py")}
        for k, v in sorted(sp.items(), key=lambda kv: (-len(kv[1]), kv[1])):
            m0, l0 = v[0]
            print(f"  class x{len(v)}: " + " | ".join(f"{m}.py:{ln}" for m, ln in v)
                  + f"   e.g. {src[m0][l0 - 1].strip()[:90]}")
    if want("fp"):
        pkg = C.load(str(flat))
        eng = C.engine(pkg)
        fp, charged = footprint.coord_footprint(pkg, eng)
        cls = pkg.classes[pkg.coord_key].node
        per = []
        for f in cls.body:
            if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
                per.append((footprint.logic_stmts(f), f"coordinator.{f.name}"))
        own = footprint.logic_stmts(cls)
        print(f"== coord_footprint = {fp} (class {own}, {len(charged)} charged functions "
              f"{fp - own})")
        for c in charged:
            n, name = int(c.rsplit(":", 1)[1]), c.rsplit(":", 1)[0]
            per.append((n, name))
        for n, name in sorted(per, reverse=True)[:40]:
            print(f"  {n:4d} {name}")
C.reset_caches()
