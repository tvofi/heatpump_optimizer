"""H6: the three censuses of unused module-level names index only a plain ``Name`` target:
tests/structure.py ``measure``'s ``top_level_defs`` (dead_top_level_symbols -> dead_members),
metrics/common.py ``Pkg.tops`` (public_unused), and counters.py ``unread_private_globals`` (C7). A constant
bound by unpacking -- the package's own idiom, 45 names at baseline (store.py:283-287, price_model.py:726,
duty_switch.py:82 ...) -- is invisible to all three: an unused one reads 0 everywhere.
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _a2lib as L  # noqa: E402

KEYS = ("dead_members", "public_unused", "unread_private_globals")
PLANTS = {
    "control_public_single (1 unused)": "\n\nA2_SPARE_ON = 3\n",
    "hole_public_unpacked (2 unused)": "\n\nA2_SPARE_ON, A2_SPARE_OFF = 3, 4\n",
    "control_private_single (1 unused)": "\n\n_A2_SPARE_ON = 3\n",
    "hole_private_unpacked (2 unused)": "\n\n_A2_SPARE_ON, _A2_SPARE_OFF = 3, 4\n",
}


def main() -> None:
    base = L.copy_tree()
    L.show("baseline", L.measure(base), KEYS)
    shutil.rmtree(base)
    for label, text in PLANTS.items():
        root = L.copy_tree()
        L.append(root, "drift.py", text)
        L.show(label, L.measure(root), KEYS)
        shutil.rmtree(root)


if __name__ == "__main__":
    main()
