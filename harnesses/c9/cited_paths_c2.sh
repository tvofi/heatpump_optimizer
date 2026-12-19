#!/usr/bin/env bash
# D5 c9 (C2): comment units in tools/pr/*.{sh,py} and tools/release/stamp.py that cite a
# repository path, document or numbered item as where something lives, which the tree
# does not hold.
# Enumerating rule: every comment/docstring unit tools/audit/text_ledger.py (--dim D5) lists
# for those files; every token shaped <root>/.../<name>.<ext> with root in tools, docs, dev,
# tests, .claude, .github is checked against `git ls-files` (exact path or path suffix).
# Judged non-citations are listed in EXAMPLE (a path used as an example, quoted output, or
# CI's documented fallback path) and are not counted. Two non-path citations are checked by
# name: "plan/ci-layout EXECUTION.md" (any tracked */EXECUTION.md) and "HANDOVER trap 11"
# (a trap numbered 11 in dev/programme/HANDOVER.md).
# usage: bash cited_paths_c2.sh <tree root>   -> RESULT unresolved_citations=<n>
set -euo pipefail
R=${1:?tree root}
cd "$R"
python3 - <<'PY'
import re, subprocess, sys
sys.path.insert(0, "tools/audit")
import text_ledger as T
files = sorted(set(subprocess.run(["git", "ls-files", "tools/pr/*.sh", "tools/pr/*.py", "tools/release/stamp.py"],
                                  capture_output=True, text=True).stdout.split()))
tracked = set(subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout.split("\n"))
EXAMPLE = {  # (file, path): why it is not a citation of an existing file
    ("tools/pr/prepr.sh", "tools/audit/prepr.sh", "CI may restore"): "CI's test -f fallback, stated as such",
    ("tools/pr/gh_comment.py", "docs/HANDOVER.md", "a body of exactly"): "example body text",
    ("tools/pr/prepr.sh", "docs/HANDOVER.md", "refused it with"): "quoted refusal text",
    ("tools/pr/prepr.sh", "ev/midrun.sh", ""): "a reviewer's evidence harness, not a repo path",
    ("tools/release/stamp.py", "docs/plan.md", ""): "example of a non-matching path",
}
ROOTS = ("tools/", "docs/", "dev/", "tests/", ".claude/", ".github/")
pat = re.compile(r"(?<![\w$/.<{-])((?:[A-Za-z0-9_.\-]+/)+[A-Za-z0-9_.\-]+\.(?:py|sh|mjs|js|json|md|yml|yaml|txt))(?![\w/])")
bad = []
for f in files:
    for uid, line, kind, t in T.units_of(f, T.read(".", f), "D5"):
        flat = " ".join(t.split())
        for m in pat.finditer(t):
            p = m.group(1)
            if not p.startswith(ROOTS) or p in tracked:
                continue
            ex = [k for k in EXAMPLE if k[0] == f and k[1] == p and k[2] in flat]
            if ex:
                continue
            bad.append((f, line, p))
        if "EXECUTION.md" in flat and not any(x.endswith("/EXECUTION.md") for x in tracked):
            bad.append((f, line, "plan/ci-layout EXECUTION.md"))
        if re.search(r"HANDOVER trap (\d+)", flat):
            n = re.search(r"HANDOVER trap (\d+)", flat).group(1)
            ho = open("dev/programme/HANDOVER.md", encoding="utf-8").read()
            if not re.search(rf"(?m)^(?:#+\s*)?(?:trap\s*)?{n}[.)]\s", ho, re.I):
                bad.append((f, line, f"HANDOVER trap {n}"))
seen = set()
for f, line, p in bad:
    if (f, line, p) in seen:
        continue
    seen.add((f, line, p))
    print(f"UNRESOLVED {f} (unit line {line}): {p}")
print(f"RESULT unresolved_citations={len(seen)}")
PY
