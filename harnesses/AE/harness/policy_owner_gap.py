#!/usr/bin/env python3
"""policy_owner_gap.py -- policy files CLAUDE.md names that CODEOWNERS leaves unowned.

Run from the tree root:  python3 -I <this> [CODEOWNERS path]
Policy set: every backticked token in CLAUDE.md that resolves to a tracked file,
directly or under dev/governance/{rules,roles,dimensions}/, .md files only;
minus HANDOVER.md (CLAUDE.md excludes it), README.md, RELEASE_NOTES.md, RULINGS.md.
Owner: the last matching CODEOWNERS line (all lines are anchored '/path' or
'/dir/'; the harness refuses any other shape). Unowned = last match has no owner
or no line matches.
RESULT policy_files=<n>  RESULT unowned_policy_files=<n>
"""
import re, subprocess, sys
co = sys.argv[1] if len(sys.argv) > 1 else ".github/CODEOWNERS"
tracked = subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout.split()
ts = set(tracked)
rules = []
for line in open(co):
    s = line.strip()
    if not s or s.startswith("#"):
        continue
    parts = s.split()
    pat, owners = parts[0], parts[1:]
    if not pat.startswith("/") or any(c in pat for c in "*?["):
        sys.exit(f"unsupported pattern shape: {pat}")
    rules.append((pat[1:], owners))
def owner(path):
    got = None
    for pat, owners in rules:
        if (pat.endswith("/") and path.startswith(pat)) or path == pat:
            got = owners
    return got
text = open("CLAUDE.md").read()
names = set(re.findall(r"`([^`\s]+)`", text))
pol = set()
for n in names:
    cands = [n] + [f"dev/governance/{d}/{n}" for d in ("rules", "roles", "dimensions")]
    for c in cands:
        if c in ts and c.endswith(".md"):
            pol.add(c)
pol.add("CLAUDE.md")
for x in ("dev/programme/HANDOVER.md", "README.md", "RELEASE_NOTES.md", "dev/programme/RULINGS.md"):
    pol.discard(x)  # HANDOVER excluded by CLAUDE.md; README/docs outside (writing-for-agents.md); RULINGS 'not policy'; notes are stamped
unowned = sorted(p for p in pol if not owner(p))
for p in unowned:
    print("  UNOWNED", p)
print(f"RESULT policy_files={len(pol)} count")
print(f"RESULT unowned_policy_files={len(unowned)} count")
