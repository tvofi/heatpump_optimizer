"""H4: ``coordinator_private_reach`` (structure ``private_reach_sites`` over ``CoordinatorRoles``, plus C5)
sees ``<coord>._x`` only where the receiver is a role the engine seeds or carries. ``CoordinatorRoles.is_coord``
reads a Call as the coordinator only when it calls the class by name, and ``roots`` binds a local only
from a plain ``Name`` target. So a private read off a package helper that RETURNS the coordinator
(``get_coordinator(entry)._x``), off a tuple-unpacked local, or through ``vars(coord)["_x"]`` reads 0.
Each plant goes into sensor.async_setup_entry, right after ``coordinator = entry.runtime_data``.
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _a2lib as L  # noqa: E402

KEYS = ("coordinator_private_reach", "reflective_writes", "computed_attr_access")
ANCHOR = '    """Set up Heat Pump Optimizer sensors from a config entry."""\n    coordinator = entry.runtime_data\n'
HELPER = "\n\ndef _a2_coordinator(entry):\n    return entry.runtime_data\n"
PLANTS = {
    "control_direct_read": ("    _a2_failures = coordinator._solve_failures\n", None),
    "hole_helper_returns_coordinator": ("    _a2_failures = _a2_coordinator(entry)._solve_failures\n", HELPER),
    "hole_tuple_unpacked_local":
        ("    _a2_coord, _a2_opts = entry.runtime_data, entry.options\n"
         "    _a2_failures = _a2_coord._solve_failures\n", None),
    "hole_vars_subscript_read": ('    _a2_failures = vars(coordinator)["_solve_failures"]\n', None),
}


def run(root: Path, label: str) -> None:
    m = L.measure(root)
    ts = L.K.trees(root)
    m["reflective_writes"] = L.K.reflective_writes(ts)
    m["computed_attr_access"] = L.K.computed_attr_access(ts)
    L.show(label, m, KEYS)


def main() -> None:
    base = L.copy_tree()
    run(base, "baseline")
    shutil.rmtree(base)
    for label, (line, helper) in PLANTS.items():
        root = L.copy_tree()
        L.edit(root, "sensor.py", ANCHOR, ANCHOR + line + "    del _a2_failures\n")
        if helper:
            L.append(root, "sensor.py", helper)
        run(root, label)
        shutil.rmtree(root)


if __name__ == "__main__":
    main()
