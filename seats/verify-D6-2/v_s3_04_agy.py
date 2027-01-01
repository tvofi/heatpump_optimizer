#!/usr/bin/env python3
"""verify-D6-2, D6-s3-04 (own harness). Metric 1: bytes of the orchestrator SKILL.md that change when each candidate source file is
edited (the header names one source). Metric 2: generated lines naming Antigravity that no line of platform_antigravity.md holds.
Run from the tree root: python3 $HOME/verify-D6-2/v_s3_04_agy.py   Expected: see REPORT.md (exact).
"""
import sys; sys.path[:0] = [".", "tools/audit/seat"]
from pathlib import Path
from unittest import mock
import agy_sync_from_claude as a
PLAT, ORCH, KEY = "tools/policy/platform_antigravity.md", "dev/governance/roles/orchestrator.md", "skills/hpo-orchestrator/SKILL.md"
def build(edit=None):
    def read(repo, ref, rel):
        t = Path(rel).read_text(encoding="utf-8")
        # the edit goes into every paragraph, so a section reader meets it wherever its section lies
        return (t.replace("\n\n", "\n\nEDITED\n\n") if rel == edit else t), ref
    with mock.patch.object(a, "read_source", read), mock.patch.object(a, "discover_rules", lambda *x: []), \
         mock.patch.object(a, "_git_rev", lambda *x: "0" * 40), mock.patch.object(a, "_sources_digest", lambda *x: ("0", "0")):
        return a.compute_targets(Path("."), "REF", Path("/S"), Path("/P"))[0]
base = build()
for f in (ORCH, PLAT):
    print(f, "-> SKILL.md changes:", build(f)[KEY] != base[KEY])
print("header:", [l for l in base[KEY].splitlines() if "GENERATED" in l][:2])
plat = Path(PLAT).read_text(encoding="utf-8"); out = 0
for k, v in base.items():
    if not isinstance(v, str): continue
    for l in v.splitlines():
        if "ntigravity" in l and l.strip() not in plat:
            out += 1; print("  not from the platform file:", k, "|", l.strip()[:150])
print(f"RESULT skill_changes_with_named_source={int(build(ORCH)[KEY] != base[KEY])}\nRESULT skill_changes_with_platform_file={int(build(PLAT)[KEY] != base[KEY])}\nRESULT antigravity_lines_from_elsewhere={out} lines")
