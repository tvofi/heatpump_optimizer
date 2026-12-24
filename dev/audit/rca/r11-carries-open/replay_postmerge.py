#!/usr/bin/env python3
"""Replay merged pull requests through postmerge.postmerge() with a fake
runner (no GitHub write, no roster push): the merged body, the group's branch
and the roster as it stood just before the merge transition.

    python3 -I replay_postmerge.py <module dir> <cases.tsv>

<module dir> holds the postmerge.py under test (main's, or the overlay); the
repository's tools/audit/seat is on the path after it. cases.tsv rows:
<pr> <group> <branch> <merge sha40> <roster.json> <body.md>.
Prints, per case, the OWED/nothing-owed lines and a final TALLY."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, "tools/audit/seat")
sys.path.insert(0, sys.argv[1])
import postmerge as pm  # noqa: E402
import record_beat as rb  # noqa: E402

owed_cases = 0
rows = [r.split("\t") for r in Path(sys.argv[2]).read_text().splitlines() if r.strip()]
for pr, group, branch, sha, roster_p, body_p in rows:
    roster = json.loads(Path(roster_p).read_text())
    body = Path(body_p).read_text()

    def run(argv, stdin=None, cwd=None, _sha=sha, _br=branch):
        j = " ".join(map(str, argv))
        if argv[:3] == ["gh", "pr", "view"]:
            return 0, json.dumps({"state": "MERGED", "mergeCommit": {"oid": _sha},
                                  "headRefName": _br, "closingIssuesReferences": []})
        if "rev-parse" in j:
            return 0, _sha + "\n"
        return 0, "ok"  # gh_comment, roster_sync (a clean sync), classify, ledger

    real = rb.facts
    rb.facts = lambda *a, _b=body, **k: {**real(*a, **k), "body": _b}
    lines = []
    try:
        with tempfile.TemporaryDirectory() as td:
            code = pm.postmerge(int(pr), rb.DEFAULT_REPO, Path(td), False, False, run,
                                lines.append, roster)
    finally:
        rb.facts = real
    keep = [ln for ln in lines if ln.startswith("OWED") or "nothing owed" in ln or "QUEUED" in ln]
    owed_cases += code != 0
    print(f"#{pr} {group} rc={code}")
    for ln in keep[:8]:
        print("   ", ln[:200])
    if len(keep) > 8:
        print(f"    ... {len(keep) - 8} more")
print(f"TALLY cases={len(rows)} owed={owed_cases} clean={len(rows) - owed_cases}")
