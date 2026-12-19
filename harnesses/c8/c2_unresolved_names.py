#!/usr/bin/env python3
"""c8 C2 harness: comment units of the chunk's files naming a code/record file that does not exist.

Usage: python3 c2_unresolved_names.py <tree-root>
Units: tools/audit/text_ledger.py units_of(..., "D5") over the 12 tools/audit/seat files of chunk 8.
Key: a token in a comment unit that is (a) a bare NAME.py / NAME.sh, or (b) a slash path ending in
.py/.sh/.txt/.md/.json, and that is neither a tracked path (exact, suffix or basename) nor a string
literal / word elsewhere in the same file's code (fixture names a self-test writes).
Prints each hit and `RESULT unresolved_names=<n>`.
"""
import sys as _s
_s.dont_write_bytecode = True  # never write into the tree under audit
import os, re, subprocess, sys
root = sys.argv[1]
sys.path.insert(0, os.path.join(root, "tools/audit"))
import text_ledger as T
FILES = ["moved_paths.py", "mutant_run.py", "offline_spy.py", "open_driver.py", "open_driver_selftest.py",
         "open_pr.sh", "orchestrator_tick.py", "outside_intake.py", "outside_intake_selftest.py",
         "owed_unactioned.py", "owed_watch.py", "owner_only.py"]
ls = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True).stdout.split()
if not ls:  # an export with no .git
    ls = [os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) if "/.git" not in d for f in fs]
tracked = set(ls); base = {os.path.basename(t) for t in ls}
TOK = re.compile(r"(?<![\w./$-])((?:[\w.-]+/)+[\w.-]+\.(?:py|sh|txt|md|json)|[\w-]+\.(?:py|sh))(?![\w/])")
hits = 0
for f in FILES:
    rel = "tools/audit/seat/" + f
    text = T.read(root, rel)
    units = T.units_of(rel, text, "D5")
    comment_text = "\n".join(u[3] for u in units)
    code = text
    for u in units:  # code = the file less its comment units
        code = code.replace(u[3], " ")
    for uid, line, kind, t in units:
        for m in TOK.findall(t):
            if m in tracked or m in base or any(x.endswith("/" + m) for x in tracked):
                continue
            if re.search(r"['\"]" + re.escape(m) + r"['\"]", code):
                continue
            hits += 1
            print(f"{rel}:{line}: {m}")
print(f"RESULT unresolved_names={hits}")
