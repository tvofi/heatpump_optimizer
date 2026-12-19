"""Non-findings: respellings of each zero-floor metric's defect that the counter DOES read (each must move
it off 0). One temp copy per plant."""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _a2lib as L  # noqa: E402

SENSOR = '    """Set up Heat Pump Optimizer sensors from a config entry."""\n    coordinator = entry.runtime_data\n'
CUSUM = "    def release_if_starved(self, now: datetime, max_gap_hours: float) -> bool:"
PLANTS = [
    ("dead_members", "recursive_dead_top_level", [("append", "drift.py",
        "\n\ndef _a2_rec(n=0):\n    return _a2_rec(n - 1) if n > 0 else 0\n")]),
    ("dead_members", "dead_method_only_self_called", [("edit", "drift.py", CUSUM,
        "    def _a2_loop(self, n=0):\n        return self._a2_loop(n - 1) if n > 0 else 0\n\n" + CUSUM)]),
    ("public_unused", "unused_public_method_pure_class", [("edit", "drift.py", CUSUM,
        "    def a2_spare_report(self) -> float:\n        return 0.0\n\n" + CUSUM)]),
    ("coordinator_private_reach", "getattr_literal", [("edit", "sensor.py", SENSOR,
        SENSOR + '    _a2 = getattr(coordinator, "_solve_failures")\n    del _a2\n')]),
    ("coordinator_private_reach", "walrus_runtime_data", [("edit", "sensor.py", SENSOR,
        SENSOR + "    _a2 = (c := entry.runtime_data)._solve_failures\n    del _a2, c\n")]),
    ("coordinator_private_reach", "annotated_parameter", [("append", "sensor.py",
        "\n\ndef _a2_failures(c: HeatPumpOptimizerCoordinator) -> int:\n    return c._solve_failures\n"),
        ("edit", "sensor.py", SENSOR, SENSOR + "    _a2_failures(coordinator)\n")]),
    ("import_cycle_modules", "module_level_from_dot_import", [("edit", "drift.py",
        "import numpy as np\n", "import numpy as np\n\nfrom . import away  # noqa: F401\n")]),
    ("unread_private_globals", "unread_private_constant", [("append", "drift.py", "\n\n_A2_SPARE = 3\n")]),
    ("_inlined_bases", "empty_subclass_in_module (05d)", "05d"),
]


def main() -> None:
    for metric, label, edits in PLANTS:
        root = L.copy_tree()
        if edits == "05d":
            import subprocess
            subprocess.run([sys.executable, str(L.REPO / "tools/audit/archscore/planted/redteam/05d_coord_empty_subclass.py"),
                            str(root)], check=True, capture_output=True)
        else:
            for kind, rel, *args in edits:
                (L.edit if kind == "edit" else L.append)(root, rel, *args)
        L.show(f"{metric}/{label}", L.measure(root), (metric,))
        shutil.rmtree(root)


if __name__ == "__main__":
    main()
