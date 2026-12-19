"""H2: C7 ``unread_private_globals`` (counters.py) closes red-team attempt 08's keep-alive registry only in
the spelling ``_X = (...)`` with ``_X`` never loaded anywhere. A registry that loads itself
(``_X = []`` then ``_X.append(...)``) or that sits in a class body keeps a dead member alive just as
well, and the tripwire reads 0, so dead_members falls with nothing deleted.

Step 1 plants a dead private method in drift.Cusum (dead_members 0 -> 1, proving the census sees it).
Step 2 adds a keep-alive in diagnostics.py (or a class body) reading it on an untyped receiver.
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _a2lib as L  # noqa: E402

KEYS = ("dead_members", "unread_private_globals", "public_unused")
ANCHOR = "    def release_if_starved(self, now: datetime, max_gap_hours: float) -> bool:"
DEAD = "    def _a2_unused_span(self) -> float:\n        return 0.0\n\n" + ANCHOR

KEEPS = {
    "control_attempt08_spelling (module tuple, never loaded)":
        ("diagnostics.py", "\n\n_KEEP_ALIVE = (lambda o: o._a2_unused_span,)\n"),
    "hole_self_loading_registry (module list + .append)":
        ("diagnostics.py", "\n\n_KEEP_ALIVE: list = []\n_KEEP_ALIVE.append(lambda o: o._a2_unused_span)\n"),
    "hole_class_body_registry (class attribute)":
        ("drift.py", None),
    "non_hole_keepalive_function (a dead function)":
        ("diagnostics.py", "\n\ndef _keep_alive(o):\n    return o._a2_unused_span\n"),
}


def main() -> None:
    base = L.copy_tree()
    L.show("baseline", L.measure(base), KEYS)
    shutil.rmtree(base)
    root = L.copy_tree()
    L.edit(root, "drift.py", ANCHOR, DEAD)
    L.show("dead_method_planted", L.measure(root), KEYS)
    shutil.rmtree(root)
    for label, (rel, text) in KEEPS.items():
        root = L.copy_tree()
        L.edit(root, "drift.py", ANCHOR, DEAD)
        if text is None:
            L.edit(root, "drift.py", "    def _a2_unused_span(self) -> float:",
                   "    _keep_alive = staticmethod(lambda o: o._a2_unused_span)\n\n"
                   "    def _a2_unused_span(self) -> float:")
        else:
            L.append(root, rel, text)
        L.show(label, L.measure(root), KEYS)
        shutil.rmtree(root)


if __name__ == "__main__":
    main()
