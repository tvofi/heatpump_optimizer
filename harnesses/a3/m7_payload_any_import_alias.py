"""untyped_payload_keys hole: C1/C1b read an untyped annotation by its last dotted name (``Any`` or
``object``) and resolve a package alias only when it is a module-level ASSIGNMENT
(``_alias_bindings``). An import alias, ``from typing import Any as AnyValue``, is neither, so a key
declared ``AnyValue`` reads TYPED.

A new key ``m7_probe`` is published (module view ``_m7_view`` merged in ``_build_data_dict``) and
declared on ``payload.Payload``.
Control: declared ``m7_probe: Any`` -> untyped (+1); declared ``m7_probe: _AnyAlias`` where the module
binds ``_AnyAlias = Any`` -> untyped (+1, C1b's alias arm).
Respelled: declared ``m7_probe: AnyValue`` with ``from typing import Any as AnyValue`` -> typed (0).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L

MERGE = "            data = {**data, **view()}\n"
VIEW = '''
def _m7_view():
    """Planted: one more published key."""
    return {"m7_probe": 1}
'''
DECL_ANCHOR = "    sensor_advisor: SensorAdvisor\n"
IMPORT = "from typing import TYPE_CHECKING, Any, NotRequired, TypedDict\n"


def plant(ann: str, extra_import: str = "", module_alias: str = ""):
    def apply(root):
        L.edit(root, "coordinator.py", MERGE, MERGE + "        data = {**data, **_m7_view()}\n")
        L.append(root, "coordinator.py", VIEW)
        L.edit(root, "payload.py", DECL_ANCHOR, DECL_ANCHOR + f"    m7_probe: {ann}\n")
        L.edit(root, "payload.py", IMPORT, IMPORT + extra_import)
        if module_alias:
            L.append(root, "payload.py", module_alias)
    return apply


arms = {
    "baseline": None,
    "control_Any": plant("Any"),
    "control_module_alias": plant("_AnyAlias", module_alias="_AnyAlias = Any"),
    "control_typed_int": plant("int"),
    "import_alias": plant("AnyValue", extra_import="from typing import Any as AnyValue\n"),
}
if __name__ == "__main__":
    res = L.run("untyped_payload_keys", arms)
    L.verdict(res, "control_Any", ["import_alias"])
