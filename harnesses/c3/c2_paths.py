#!/usr/bin/env python3
"""D5 C2 harness (c3): repository paths named in one file's D5 comment units that do not exist.

usage: python3 c2_paths.py <tree-root> <repo-relative file> [--list]
Units: tools/audit/text_ledger.py units_of(path, text, "D5").
A candidate is a slash-separated token starting with a top-level tracked
directory (tools/ tests/ dev/ docs/ custom_components/ .github/ .claude/) and
ending in a file extension; globs (*), placeholders (<...>, {...}) and URLs are
skipped. Count key: one per (unit, path) where the path is neither a file nor a
directory under <tree-root>.
Prints RESULT missing_paths=<n>.
"""
import re, sys
from pathlib import Path
root = Path(sys.argv[1]); rel = sys.argv[2]
sys.path.insert(0, str(root / "tools" / "audit"))
import text_ledger as T  # noqa: E402
PAT = re.compile(r'(?<![\w/.-])((?:tools|tests|dev|docs|custom_components|\.github|\.claude)/[\w./-]*\.[A-Za-z]{1,5})\b')
n, hits = 0, []
for uid, line, kind, t in T.units_of(rel, T.read(root, rel), "D5"):
    for p in sorted(set(PAT.findall(t))):
        if any(c in p for c in "*<>{}") or "//" in p:
            continue
        if not (root / p).exists():
            n += 1; hits.append((line, p))
if "--list" in sys.argv:
    for h in hits: print("L%s\t%s" % h)
print(f"RESULT missing_paths={n}")
