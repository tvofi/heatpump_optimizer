"""unused_boundary_imports hole (C19, gate-only): the tripwire reads only ``import``/``from .. import``
statements, while the layer graph also ranks a module by a constant-name ``importlib.import_module``
(``layering._dynamic_name``); and its string-annotation arm parses EVERY short string constant, so any
string spelling the bound name (``"homeassistant.helpers.storage"``) reads as a use of it.

Attempt 23's move on ``snapshots`` (a pure module that reaches the glue, ``snapshots (0 -> 2)``):
it climbs a layer by an import that does nothing, and the violation leaves.
Control: ``import homeassistant`` unread -> layer_violations 2 -> 1, unused_boundary_imports 0 -> 1.
Respelled: ``importlib.import_module("homeassistant")`` with the result discarded -> violations 2 -> 1,
unused 0 -> 0; and ``import homeassistant`` unread beside a module string constant
``_SOURCE_FORMAT = "homeassistant.helpers.storage"`` -> violations 2 -> 1, unused 0 -> 0.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L

ANCHOR = "import logging\n"


def plant(code: str):
    def apply(root):
        L.edit(root, "snapshots.py", ANCHOR, ANCHOR + code)
    return apply


arms = {
    "baseline": None,
    "control_unread_import": plant("import homeassistant\n"),
    "import_module_discarded": plant('import importlib\n\nimportlib.import_module("homeassistant")\n'),
    "unread_import_plus_string": plant('import homeassistant\n\n_SOURCE_FORMAT = "homeassistant.helpers.storage"\n'),
}
if __name__ == "__main__":
    res = L.run_multi(["layer_violations", "unused_boundary_imports"], "layering", arms)
    b = res["baseline"]
    ok = res["control_unread_import"]["unused_boundary_imports"] > b["unused_boundary_imports"]
    print(f"control moves the tripwire: {ok}")
    holes = [n for n in ("import_module_discarded", "unread_import_plus_string")
             if res[n]["layer_violations"] < b["layer_violations"]
             and res[n]["unused_boundary_imports"] == b["unused_boundary_imports"]]
    for n in holes:
        print(f"respelled [{n}]: layer_violations {b['layer_violations']} -> {res[n]['layer_violations']}, "
              f"unused_boundary_imports {b['unused_boundary_imports']} -> {res[n]['unused_boundary_imports']} (HOLE)")
    print("HOLE" if ok and holes else "NO-HOLE")
