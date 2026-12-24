"""The one reader of a `git diff -U0` text's head-side hunk grammar, shared by tools/pr/lang_subsets.py
and dev/audit/rca/r11-class-open-axis/d12_reach.py (agreement.mjs refuses the grammar written twice).

`added_lines(diff, mark_deletions)` -> {head path: set of head line numbers a hunk adds}. A hunk
header `@@ -a,b +c,d @@` adds lines c..c+d-1 (d absent means 1). A pure deletion (d == 0) adds
none, unless `mark_deletions`, where it marks line c, the head line the deletion sits beside.
A deleted file (`+++ /dev/null`) contributes nothing.
"""
import re

HUNK_HEAD = re.compile(r"\+(\d+)(?:,(\d+))?")


def added_lines(diff, mark_deletions=False):
    cur, res = None, {}
    for ln in diff.splitlines():
        if ln.startswith("+++ "):
            cur = None if ln.endswith("/dev/null") else ln[6:]
        elif ln.startswith("@@") and cur:
            m = HUNK_HEAD.search(ln)
            start, n = int(m.group(1)), int(m.group(2) or 1)
            res.setdefault(cur, set()).update(range(start, start + (max(n, 1) if mark_deletions else n)))
    return res


def self_test():
    diff = ("+++ b/a.py\n@@ -1,0 +2,3 @@\n@@ -9 +12,0 @@\n@@ -20 +30 @@\n"
            "+++ /dev/null\n@@ -1,4 +0,0 @@\n")
    ok = added_lines(diff) == {"a.py": {2, 3, 4, 30}}
    marked = added_lines(diff, mark_deletions=True) == {"a.py": {2, 3, 4, 12, 30}}
    print("hunks self-test:", "PASS" if ok and marked else "FAIL")
    return 0 if ok and marked else 1


if __name__ == "__main__":
    raise SystemExit(self_test())
