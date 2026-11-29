"""Which spans of tests/features.py each open PR edits, against the extraction's spans and lines.

usage: python3 pr_overlap.py REPO EXTRACTION.json BASE_SHA PR...
Each PR's three-dot diff is read at its own merge base; its hunks are mapped to
span titles there, and also to BASE's moving statement ranges when the merge
base is BASE.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

repo = Path(sys.argv[1])
sys.path.insert(0, str(repo / "tests"))
import case_select as cs  # noqa: E402

ext = json.loads(Path(sys.argv[2]).read_text())
base = sys.argv[3]
mv = ext["stmts"]


def git(*a):
    return subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True, check=True).stdout


base_src = git("show", f"{base}:tests/features.py")
base_spans = cs.split(base_src)[2]
losing = {s.id for s in base_spans for a, b in mv if s.first <= a <= s.last}
for pr in sys.argv[4:]:
    ref = f"refs/remotes/pr/{pr}"
    mb = git("merge-base", base, ref).strip()
    src = git("show", f"{mb}:tests/features.py")
    spans = cs.split(src)[2]
    hunks = []
    for line in git("diff", "-U0", f"{mb}...{ref}", "--", "tests/features.py").splitlines():
        m = re.match(r"^@@ -(\d+)(?:,(\d+))? ", line)
        if m:
            a, n = int(m.group(1)), int(m.group(2) or 1)
            hunks.append((a, a + max(n, 1) - 1))
    touched = {s.id for s in spans for a, b in hunks if not (b < s.first or a > s.last)}
    inter = sorted(touched & losing)
    line_hits = 0
    if mb == git("rev-parse", base).strip():
        line_hits = sum(1 for a, b in hunks for x, y in mv if not (b < x or a > y))
    print(f"#{pr} mb={mb[:10]} hunks={len(hunks)} spans touched={len(touched)} "
          f"of which lose statements to the extraction={len(inter)} hunk-statement overlaps at base={line_hits if mb.startswith(base[:7]) else 'n/a (other base)'}")
    for t in inter:
        print(f"    {t[:110]}")
