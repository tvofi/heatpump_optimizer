#!/usr/bin/env python3
"""Build replay cases from the roster branch history: every merge transition
(a group moving from in-progress/not-started to done or carries-open).

    python3 -I build_cases.py <roster ref> <scratch dir>

Writes <scratch>/cases_defect.tsv (transitions to carries-open with a pending
carry) and <scratch>/cases_null.tsv (the last 20 transitions straight to done),
the roster for each at the transition commit's parent under <scratch>/rosters/,
and each body under <scratch>/bodies/ (fetched with gh api when missing)."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, "tools/audit/seat")
import roster_lib as rl  # noqa: E402

REF, S = sys.argv[1], Path(sys.argv[2])
P = "dev/programme/rosters/wave-r11-groups.json"
(S / "rosters").mkdir(exist_ok=True)
(S / "bodies").mkdir(exist_ok=True)


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout


revs = git("log", "--reverse", "--format=%H", REF, "--", P).split()
prev = None
defect, null = [], []
for sha in revs:
    try:
        cur = json.loads(git("show", f"{sha}:{P}"))
    except ValueError:
        continue
    if prev is not None:
        pg = rl.groups_of(prev)
        for n, g in rl.groups_of(cur).items():
            r = g.get("resume") or {}
            was = (pg.get(n, {}).get("resume") or {}).get("stage")
            if was in ("in-progress", "not-started") and r.get("stage") in ("done", "carries-open") \
                    and isinstance(r.get("pr"), int) and r.get("commit"):
                pending = len(rl.pending_carries(pg[n], {}))
                row = (r["pr"], n, r.get("branch") or "", r["commit"], sha, pending)
                if r["stage"] == "carries-open" and pending:
                    defect.append(row)
                elif r["stage"] == "done" and pending == 0:
                    null.append(row)
    prev = cur
null = null[-20:]


def full(c):
    return git("rev-parse", c).strip() or c


for name, rows in (("cases_defect.tsv", defect), ("cases_null.tsv", null)):
    out = []
    for pr, n, br, commit, tsha, pending in rows:
        rp = S / "rosters" / f"{tsha[:12]}.json"
        if not rp.exists():
            rp.write_text(git("show", f"{tsha}^:{P}"))
        bp = S / "bodies" / f"{pr}.md"
        if not bp.exists() or not bp.stat().st_size:
            bp.write_text(subprocess.run(["gh", "api", f"repos/tvofi/heatpump_optimizer/pulls/{pr}",
                                          "--jq", ".body"], capture_output=True, text=True).stdout)
        out.append("\t".join([str(pr), n, br, full(commit), str(rp), str(bp)]))
    (S / name).write_text("\n".join(out) + "\n")
    print(name, len(out))
