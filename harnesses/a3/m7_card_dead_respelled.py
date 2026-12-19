"""card_dead_definitions holes.

(A) a definition counts as used when its name appears as any other identifier token, its own body
included, so a dead recursive or self-rescheduling definition reads alive (tests/structure.py's Python
census reads a self-called dead method dead: planted case B5d).
(B) ``definitions`` takes a class member only as ``name(..) {`` after ``; } { static get set async *``,
so an ES2022 private method ``#name(..) {`` and a class-field arrow ``name = (..) => {..};`` are never
definitions, whatever reads them.

Plants into ``class PlanSource`` (and one top-level function), each named by nothing else.
Control: ``_m7Unused(x) { return x + 1; }`` -> +1; top-level ``function m7Dead(n) { return n; }`` -> +1.
Respelled (each alone): a recursive member, a self-rescheduling member, a recursive top-level function,
a private method, a class-field arrow.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L

CARD = "www/heatpump-optimizer-card.js"
ANCHOR = "class PlanSource {\n"


def member(code: str):
    def apply(root):
        L.edit(root, CARD, ANCHOR, ANCHOR + code)
    return apply


def top(code: str):
    def apply(root):
        L.append(root, CARD, code)
    return apply


arms = {
    "baseline": None,
    "control_member": member("  _m7Unused(x) {\n    return x + 1;\n  }\n\n"),
    "control_top_function": top("function m7Dead(n) {\n  return n;\n}\n"),
    "recursive_member": member("  _m7Unused(n) {\n    return n > 0 ? this._m7Unused(n - 1) : 0;\n  }\n\n"),
    "self_rescheduling_member": member("  _m7Tick() {\n    this._m7Timer = setTimeout(() => this._m7Tick(), 1000);\n  }\n\n"),
    "recursive_top_function": top("function m7Dead(n) {\n  return n > 0 ? m7Dead(n - 1) : 0;\n}\n"),
    "private_method": member("  #m7Unused(x) {\n    return x + 1;\n  }\n\n"),
    "class_field_arrow": member("  _m7Unused = (x) => {\n    return x + 1;\n  };\n\n"),
}
if __name__ == "__main__":
    res = L.run("card_dead_definitions", arms, job="card")
    L.verdict(res, "control_member", ["recursive_member", "self_rescheduling_member", "recursive_top_function",
                                      "private_method", "class_field_arrow"])
