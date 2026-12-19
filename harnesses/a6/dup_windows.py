"""Print, for each duplication_copies clone group, the shared statement windows (score's gapped window, C3 on)
with file:line of both statements in every copy.

    PYTHONPATH=tests/hastub python3 harnesses/dup_windows.py [ROOT]
"""
from __future__ import annotations

import ast
import hashlib
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "tools" / "audit"))
from archscore import counters as K  # noqa: E402
from archscore import vector as V  # noqa: E402

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
with tempfile.TemporaryDirectory() as tmp:
    flat = Path(tmp)
    K.flatten(root, flat, inline=True)
    S = V.load_structure(flat)
    pkgdir = flat / "custom_components" / "heatpump_optimizer"
    trees = [(p, ast.parse(p.read_text())) for p in sorted(pkgdir.glob("*.py"))]
    windows: dict[str, list] = defaultdict(list)
    for path, tree in trees:
        rel, modalias = path.name, S._module_aliases(tree)
        for fn in S.all_functions(tree):
            local, owner, stack = S._local_names(fn), (rel, fn.name, fn.lineno), [fn]
            while stack:
                node = stack.pop()
                stack += [c for c in ast.iter_child_nodes(node)
                          if not isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef))]
                blocks = [getattr(node, f) for f in ("body", "orelse", "finalbody")
                          if isinstance(getattr(node, f, None), list) and getattr(node, f)
                          and isinstance(getattr(node, f)[0], ast.stmt)]
                for block in blocks + [h.body for h in getattr(node, "handlers", []) or []]:
                    block = [s for s in block if not S._is_docstring(s)
                             and not isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
                    size = [sum(1 for _ in ast.walk(s)) for s in block]
                    form = {}
                    for i in range(len(block)):
                        for j in range(i + 1, len(block)):
                            if size[i] + size[j] < S.DUP_MIN_NODES:
                                continue
                            for k in (i, j):
                                if k not in form:
                                    form[k] = K._statement_form(S, block[k], local, modalias)
                            names = {}
                            key = K._LOCAL.sub(lambda m: names.setdefault(m.group(1), f"v{len(names)}"),
                                               form[i] + form[j])
                            windows[hashlib.sha1(key.encode()).hexdigest()].append(
                                (owner, block[i].lineno, block[j].lineno))
    shared = defaultdict(list)
    for k, occ in windows.items():
        owners = {o for o, _, _ in occ}
        if len(owners) > 1:
            shared[frozenset(owners)].append(sorted(occ))
    for owners, wins in sorted(shared.items(), key=lambda kv: sorted(kv[0])):
        print("== " + " | ".join(f"{r}:{fn}" for r, fn, _ in sorted(owners)) + f"  ({len(wins)} windows)")
        seen = set()
        for occ in wins[:12]:
            s = "; ".join(f"{o[1]}@{a},{b}" for o, a, b in occ)
            if s not in seen:
                seen.add(s)
                print("   ", s)
