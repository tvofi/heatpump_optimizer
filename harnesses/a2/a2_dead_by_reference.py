"""H1: dead_members (structure's dead_top_level_symbols + dead_methods) and public_unused count a load
FROM DEAD CODE as liveness. Top-level symbols are live when any load anywhere resolves to them
(``tests/structure.py`` ``bound_references``), a module-level function is a ROOT place for the member
census (``dead_members``' ``visit`` passes unit=None for it), and public_surface files a name its own
module loads as ``internal_only``, not ``unused``. So dead code that references other dead code reads live.

Each plant is appended to drift.py of a temp copy; nothing in the package references any planted name.
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _a2lib as L  # noqa: E402

KEYS = ("dead_members", "public_unused")
PLANTS = {
    "control_private_orphan (1 dead fn)": "\n\ndef _a2_orphan():\n    return 1\n",
    "control_public_orphan (1 dead public fn)": "\n\ndef a2_orphan():\n    return 1\n",
    "hole_private_pair (2 dead fns calling each other)":
        "\n\ndef _a2_orphan(n=0):\n    return _a2_peer(n - 1) if n > 0 else 0\n"
        "\n\ndef _a2_peer(n=0):\n    return _a2_orphan(n - 1) if n > 0 else 0\n",
    "hole_public_pair (2 dead public fns calling each other)":
        "\n\ndef a2_orphan(n=0):\n    return a2_peer(n - 1) if n > 0 else 0\n"
        "\n\ndef a2_peer(n=0):\n    return a2_orphan(n - 1) if n > 0 else 0\n",
    "hole_dead_chain (dead fn + the class and method only it uses: 3 dead)":
        "\n\nclass _A2Window:\n    def a2_span_hours(self):\n        return 1.0\n"
        "\n\ndef _a2_hours(win):\n    return win.a2_span_hours() if isinstance(win, _A2Window) else 0.0\n",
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
