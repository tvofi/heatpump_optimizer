#!/usr/bin/env python3
"""D7 M1 hole: the clone window's normalization keeps a local's annotation, so an annotated copy is a new rule.

Metric: structure.py duplication_copies (duplicate_clones on a temp copy), and archscore vector's
duplication_copies (the same census with C3's gapped window), when away.py:estimate_recovery_hours (266-298) is
copied verbatim into a new module peak_copy.py as `estimate_recovery_hours_copy`, spelled:
  plain      the body as written (ast.unparse of it)
  annotated  the same body, every single-name assignment `x = e` written `x: <type> = e` (a local annotation
             is never evaluated: PEP 526), nothing else changed
Count key: members past the first of each clone class duplicate_clones returns.
Run (WT root): PYTHONPATH=tests/hastub python3 harnesses/m1_dup_annotation_hole.py
Expected at 20d2f3a9e5: plain duplication_copies +1 on both; annotated +0 on structure.py (duplication_copies
and in_function_copies: the hole); archscore's gapped window: see RESULT (it reads pairs of untouched
statements, so it closes the hole only where two of them survive).
Control function (second block): tariff.py:_smooth_topk_sum, whose annotated copy keeps an in-function repeat,
so in_function_copies moves +1 there and the ratchet is NOT dodged -- the hole needs a body with no internal
repeat (most functions: harnesses' search reads 13 of the first 13 12-60-line candidates so).
Count-only, ~2 min.
"""
import ast, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m1_lib as L

TYPES = {"x": "np.ndarray", "z": "np.ndarray", "w": "np.ndarray", "k": "int", "peak": "float", "scale": "float",
         "pad": "float", "mid": "float", "count": "float", "lo": "float", "hi": "float"}


class Annotate(ast.NodeTransformer):
    def visit_Assign(self, n):
        self.generic_visit(n)
        if len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            t = n.targets[0].id
            return ast.copy_location(ast.AnnAssign(target=ast.Name(id=t, ctx=ast.Store()),
                                                   annotation=ast.parse(TYPES.get(t, "float"), mode="eval").body,
                                                   value=n.value, simple=1), n)
        return n


def copy_src(annotate: bool, mod: str = "away.py", name: str = "estimate_recovery_hours") -> str:
    src = (L.WT / L.PKG / mod).read_text()
    fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == name)
    fn.name = name.lstrip("_") + "_copy"
    if annotate:
        fn = ast.fix_missing_locations(Annotate().visit(fn))
    return '"""A copy."""\nfrom __future__ import annotations\n\nfrom dataclasses import replace\n\nimport numpy as np\n\nfrom .away import MAX_RECOVERY_HOURS\n\n\n' + ast.unparse(fn) + f"\n\n\n{fn.name}  # a module-level load keeps it live\n"


WANT = {"duplication_copies", "in_function_copies"}
try:
    base = L.copy_tree("base")
    rb = L.readings(base, WANT)
    ab = L.arch(base, {"structure"})
    print("RESULT arm=baseline", rb, "archscore duplication_copies", ab["duplication_copies"])
    for arm, mod, name in (("plain", "away.py", "estimate_recovery_hours"),
                           ("annotated", "away.py", "estimate_recovery_hours"),
                           ("control_plain", "tariff.py", "_smooth_topk_sum"),
                           ("control_annotated", "tariff.py", "_smooth_topk_sum")):
        root = L.copy_tree(arm)
        text = copy_src(arm.endswith("annotated"), mod, name)
        compile(text, "peak_copy.py", "exec")
        (root / L.PKG / "peak_copy.py").write_text(text)
        r = L.readings(root, WANT)
        a = L.arch(root, {"structure"})
        print(f"RESULT arm={arm} " + " ".join(f"{k}={r[k]}({r[k]-rb[k]:+d})" for k in sorted(WANT))
              + f" | archscore duplication_copies={a['duplication_copies']}({a['duplication_copies']-ab['duplication_copies']:+d})")
finally:
    L.cleanup()
