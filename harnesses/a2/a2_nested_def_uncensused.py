"""H7: no dead/unused census enumerates a def NESTED in a function. structure's ``Package`` makes a nested
def part of its enclosing unit ("as its closure is"), ``top_level_defs`` reads ``tree.body`` only and
``dead_members`` reads class bodies only; public_surface reads ``Pkg.tops``. So a closure defined in a
live function and never called is invisible (reads 0), and every member it reads stays live.

Host: drift.stored_instant (live: away.py imports it). Nothing calls the planted closure.
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _a2lib as L  # noqa: E402

KEYS = ("dead_members", "public_unused")
BODY = "    if isinstance(raw, datetime):\n        when = raw\n"
METHOD_ANCHOR = "    def release_if_starved(self, now: datetime, max_gap_hours: float) -> bool:"
DEAD_METHOD = "    def _a2_unused_span(self) -> float:\n        return 0.0\n\n" + METHOD_ANCHOR
CLOSURE = ("    def _a2_as_local(when: datetime) -> datetime:\n"
           "        return when.astimezone(naive_zone)\n\n")
CLOSURE_READS = ("    def _a2_span(detector: Any) -> float:\n"
                 "        return detector._a2_unused_span()\n\n")


def run(label, edits, appends=()):
    root = L.copy_tree()
    for old, new in edits:
        L.edit(root, "drift.py", old, new)
    for text in appends:
        L.append(root, "drift.py", text)
    L.show(label, L.measure(root), KEYS)
    shutil.rmtree(root)


def main() -> None:
    run("baseline", [])
    run("control_top_level_uncalled_helper", [],
        ["\n\ndef _a2_as_local(when: datetime, naive_zone) -> datetime:\n    return when.astimezone(naive_zone)\n"])
    run("hole_same_helper_nested_uncalled", [(BODY, CLOSURE + BODY)])
    run("control_dead_method_alone", [(METHOD_ANCHOR, DEAD_METHOD)])
    run("hole_dead_method_read_by_uncalled_closure", [(METHOD_ANCHOR, DEAD_METHOD), (BODY, CLOSURE_READS + BODY)])


if __name__ == "__main__":
    main()
