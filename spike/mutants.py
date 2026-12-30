#!/usr/bin/env python3
"""Spike control: one part of the new rule removed at a time; attack2.py must then report a DIFF.   python3 mutants.py <today's tools/ci> <patched tools/ci>"""
import shutil, subprocess, sys, tempfile
from pathlib import Path
M = [("red before the record", "elif ends - {\"success\", \"cancelled\"}:", "elif False:"),
     ("a missing shard", "elif any(map(shards.is_fast, mine)) and set(mine) != set(shards.owed_fast(mine)):", "elif False:"),
     ("cancelled after its tests began", "elif any(v[1] == \"cancelled\" and v[2]", "elif False and any(v[1] == \"cancelled\" and v[2]"),
     ("the cancel's own echo", "        if conclusion == \"cancelled\":\n            return False", "        if False:\n            return False"),
     ("a source older than the event", "if passed and src is not None and fresh(src, unit)[0]", "if False and fresh(src, unit)[0]"),
     ("the record's own answer", "record[\"names\"].get(full) is not True", "False"),
     ("an own cancelled unit is passed over", "record is not None and r is me and all(", "False and r is me and all("),
     ("the unexpanded matrix", "k.startswith(\"tests / fast (${{\")), None) if unit", "False), None) if unit"),
     ("only `tests` is replaced", "RECORD_UNITS = (\"tests\",)", "RECORD_UNITS = tuple(UNITS)"),
     ("a cut prelude reads from the event", "cut = record is not None and", "cut = False and"),
     ("busy() stays", "    if waiting:\n", "    if waiting and record is None:\n"),
     ("the record run never owns tests", "(set(CODE_UNITS) - {\"tests\"}) | set(BODY_UNITS)", "set(CODE_UNITS) | set(BODY_UNITS)")]
here, n = Path(__file__).resolve().parent, 0
for label, a, b in M:
    with tempfile.TemporaryDirectory() as t:
        d = Path(t) / "ci"; shutil.copytree(sys.argv[2], d); hit = 0
        for f in ("gate.py", "prelude.py"):
            s = (d / f).read_text(); hit += s.count(a); (d / f).write_text(s.replace(a, b, 1))
        rc = subprocess.run([sys.executable, here / "attack2.py", sys.argv[1], d], capture_output=True, text=True)
        diffs = [l[5:60] for l in rc.stdout.splitlines() if l.startswith("DIFF ") and l[5:].strip("0123456789")]
        dead = hit == 1 and rc.returncode != 0; n += not dead
        print(f"{'caught  ' if dead else 'SURVIVES'} {label} (sites {hit}): {len(diffs)} DIFF, first: {diffs[0] if diffs else rc.stderr.strip()[-80:]}")
print("survivors", n); sys.exit(bool(n))
