"""Non-finding sweep: spellings untyped_payload_keys and card_dead_definitions SHOULD see.
Payload arms publish one new key m7_probe (a reading of 1 = seen untyped); card arms add one dead
definition (a reading of 1 = seen dead)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L

MERGE = "            data = {**data, **view()}\n"


def view(body: str, ann: str = ""):
    def apply(root):
        L.edit(root, "coordinator.py", MERGE, MERGE + "        data = {**data, **_m7_view()}\n")
        L.append(root, "coordinator.py", f"def _m7_view(){ann}:\n" + body)
    return apply


def inline(code: str):
    return lambda r: L.edit(r, "coordinator.py", MERGE, MERGE + code)


payload = {
    "baseline": None,
    "mapping_any_return": view('    return {"m7_probe": 1}\n', " -> Mapping[str, Any]"),
    "dict_update_kw": inline("        data.update(m7_probe=1)\n"),
    "setdefault": inline('        data.setdefault("m7_probe", 1)\n'),
    "ior_merge": inline('        data |= {"m7_probe": 1}\n'),
    "await_wrapped_ifexp": view('    d = {"m7_probe": 1}\n    return d if d else {}\n'),
}
CARD = "www/heatpump-optimizer-card.js"
ANCHOR = "class PlanSource {\n"
card = {
    "baseline": None,
    "getter": lambda r: L.edit(r, CARD, ANCHOR, ANCHOR + "  get m7Unused() {\n    return 1;\n  }\n\n"),
    "static_method": lambda r: L.edit(r, CARD, ANCHOR, ANCHOR + "  static m7Unused() {\n    return 1;\n  }\n\n"),
    "top_const": lambda r: L.append(r, CARD, "const M7_UNUSED = 1;\n"),
}

if __name__ == "__main__":
    for metric, arms, job in (("untyped_payload_keys", payload, None), ("card_dead_definitions", card, "card")):
        res = L.run(metric, arms, job=job)
        for k, v in res.items():
            if k != "baseline":
                print(f"{metric} {k}: {'seen' if v > res['baseline'] else 'NOT SEEN'}")
