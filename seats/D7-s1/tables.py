#!/usr/bin/env python3
"""Writes the ratchet's per-item tables (one JSON file under $TMPDIR) so a recount compares sets, not totals.

Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/tables.py
"""
import json
import pathlib
import sys
import tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lib  # noqa: E402
S = lib.S
OUT = pathlib.Path(tempfile.gettempdir()) / "d7s1_tables.json"


def load():
    if not OUT.exists():
        tr = lib.trees()
        got = S.measure()
        pkg = S.Package(tr)
        roles = S.CoordinatorRoles(pkg, S.ReceiverTypes(pkg))
        cls = pkg.classes[("coordinator", S.COORDINATOR_CLASS_NAME)]
        seam = S.seam_metrics(cls, helpers=roles.coordinator_helpers())
        blob = {"metrics": got["metrics"], "tables": got["tables"],
                "writers": {k: sorted(v) for k, v in S.coordinator_writers(roles).items()},
                "seam": {k: ({a: sorted(b) for a, b in v.items()} if isinstance(v, dict) and v and
                             isinstance(next(iter(v.values())), frozenset) else
                             sorted(v) if isinstance(v, frozenset) else v) for k, v in seam.items()}}
        OUT.write_text(json.dumps(blob, default=str))
    return json.loads(OUT.read_text())


if __name__ == "__main__":
    b = load()
    t = b["tables"]
    for k in ("name_kept", "dead_class_constants", "cc_scores", "monsters", "module_reach", "outside_writers",
              "computed_stores", "dynamic_exempt", "seam_rows"):
        print("##", k)
        for row in t[k]:
            print("  ", row)
    print("## god_classes", t["god_classes"][:6])
    print("## transparent", b["seam"]["transparent"])
    print("## unresolved", b["seam"]["unresolved_unit_names"])
    print("## computed", b["seam"]["computed_names"])
    print("## const", {k: v for k, v in t["const_fanout"].items() if v > 40})
