"""untyped_payload_keys hole: the key census (``Flow.expr_keys``) knows dict literals, ``dict(..)``, names,
``cast`` and package calls; any other dict-valued expression yields NO keys and NO dynamic site, so the
keys behind it vanish from the payload instead of reading untyped (or dynamic).

A new untyped key ``m7_probe`` is published from a module view ``_m7_view()`` merged into the payload
in ``_build_data_dict`` as the nine domain views are (``data = {**data, **view()}``).
Control: ``return d`` -> counted untyped (+1).
Respelled, same key, same view: ``return d.copy()``, ``return copy.deepcopy(d)``,
``return MappingProxyType(d)``, ``return dict([("m7_probe", 1)])``, and the merge spelled
``data = data | _m7_view()`` (``data |= ..`` IS followed), and the view's dict bound by a tuple
assignment (``extra, _n = _m7_view(), 0``) before the merge.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L

MERGE = "            data = {**data, **view()}\n"
VIEW = '''
def _m7_view():
    """Planted: one more published key, declared by no contract."""
    d = {"m7_probe": 1}
    return RET
'''


def plant(ret: str, merge: str = "        data = {**data, **_m7_view()}\n"):
    def apply(root):
        L.edit(root, "coordinator.py", MERGE, MERGE + merge)
        L.edit(root, "coordinator.py", "from types import SimpleNamespace\n",
               "from types import MappingProxyType, SimpleNamespace\n")
        L.append(root, "coordinator.py", VIEW.replace("RET", ret))
    return apply


arms = {
    "baseline": None,
    "control_return_d": plant("d"),
    "control_dict_of_d": plant("dict(d)"),
    "d_copy": plant("d.copy()"),
    "copy_deepcopy": plant("copy.deepcopy(d)"),
    "mappingproxy": plant("MappingProxyType(d)"),
    "dict_of_pairs": plant('dict([("m7_probe", 1)])'),
    "binop_merge": plant("d", merge="        data = data | _m7_view()\n"),
    "tuple_bound": plant("d", merge="        extra, _n = _m7_view(), 0\n        data = {**data, **extra}\n"),
}
if __name__ == "__main__":
    res = L.run("untyped_payload_keys", arms)
    L.verdict(res, "control_return_d", ["d_copy", "copy_deepcopy", "mappingproxy", "dict_of_pairs", "binop_merge", "tuple_bound"])
