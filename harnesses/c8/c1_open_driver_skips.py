#!/usr/bin/env python3
"""c8 C1 harness: skip reasons open_driver.run_pass emits that its module docstring's SKIPPED list omits.

Usage: python3 c1_open_driver_skips.py <tree-root>
Instrumented symbol: tools/audit/seat/open_driver.py:run_pass, driven over a fake World with one
board topic per prefix the pass can skip; key = the reason word of every `SKIP <topic> <sha8> <reason>`
line the real pass logs. Docstring side: the backticked words of the `SKIPPED (...)` paragraph.
Prints `RESULT undocumented_skip_reasons=<n>` (reasons logged by the pass, absent from the docstring).
"""
import sys as _s
_s.dont_write_bytecode = True  # never write into the tree under audit
import os, re, sys, tempfile
from pathlib import Path
root = sys.argv[1]
sys.path.insert(0, os.path.join(root, "tools/audit/seat"))
import open_driver as od
doc = od.__doc__
para = doc[doc.index("SKIPPED ("):].split("\n\n")[0]
documented = set(re.findall(r"`([a-z-]+)`", para))
A = "a" * 40
class W:
    tools_head = lambda self: ""
    def tips(self):
        return {"refs/heads/main": "m" * 40, "refs/heads/handoff/triage-s1-batch1": A,
                "refs/heads/handoff-body/triage-s1-batch1": A, "refs/heads/handoff/roster-x": A,
                "refs/heads/handoff-body/roster-x": A}
    roster = lambda self: {"groups": []}
    landed = lambda self, m, s: False
    body_head = lambda self, t: ""
    alive = lambda self, p: False
    launch = lambda self, *a: 1
board = "\n".join(f"OWED 2026-01-01T00:00:00Z handoff-no-pr refs/heads/handoff/{t} {A}"
                  for t in ("triage-s1-batch1", "roster-x", "r10-gone"))
logged = []
with tempfile.TemporaryDirectory() as d:
    od.run_pass(board, W(), Path(d), 1_800_000_000.0, out=logged.append)
reasons = {l.split()[3] for l in logged if l.startswith("SKIP ")}
missing = sorted(reasons - documented)
print("logged:", sorted(reasons), "documented:", sorted(documented))
print("undocumented:", missing)
print(f"RESULT undocumented_skip_reasons={len(missing)}")
