#!/usr/bin/env python3
"""What tools/ci/nightly_gate.py would have run on past nights, and how much
of the tree each lane's closure covers.

    python3 dev/audit/harnesses/r11_nightly_gate_replay.py SHA... [--partition]

Each SHA is one scheduled nightly's head, oldest first (from `gh api
repos/<owner>/<repo>/actions/workflows/nightly.yml/runs?event=schedule`,
reversed). The rule: night 1 has no record and runs every lane; each later
night is `decide`d against the record `new_record` wrote after the night
before as if it was green, with the Home Assistant version held fixed. It uses this
checkout's lane closures (`all_paths`) and git's diff between the two shas.
Prints each night's lanes and the total against five lanes a night.
`--partition` prints how many tracked files reach each lane set, `()` being
the files no lane reads, so a change there runs nothing.
"""
from __future__ import annotations

import subprocess
import sys
from collections import Counter

sys.path.insert(0, "tools/ci")
import nightly_gate as g  # noqa: E402


def main(argv: list[str]) -> int:
    paths = g.all_paths()
    if "--partition" in argv:
        files = subprocess.run(["git", "ls-files"], capture_output=True,
                               text=True).stdout.split()
        parts = Counter(tuple(l for l in g.LANES if g.touches([f], paths[l]))
                        for f in files)
        for lanes, n in parts.most_common():
            print(n, lanes)
        print(f"tracked {len(files)}")
        argv = [a for a in argv if a != "--partition"]
    record, total = None, 0
    for sha in argv:
        decision, unchanged = g.decide(record, sha, "fixed",
                                       lambda base: g.git_changed(base, sha), paths)
        ran = [lane for lane, (go, _) in decision.items() if go]
        total += len(ran)
        print(sha[:10], "UNCHANGED" if unchanged else "", len(ran), ran)
        record = g.new_record(record, sha, "fixed", "replay", ran)
    if argv:
        print(f"nights {len(argv)}: lanes run {total} of {len(g.LANES) * len(argv)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
