#!/usr/bin/env python3
"""C2: lower-case .py/.md file names a comment or docstring unit names that no tracked
path carries (by basename, at ROOT's index) and that the file's own code does not create
(the name appears nowhere outside its comment units). Prints each and the count.
usage: c2_files.py ROOT [FILE...]"""
import sys as _s; _s.dont_write_bytecode = True
import re, subprocess, sys
root = sys.argv[1]
sys.path.insert(0, root + "/tools/audit")
import text_ledger as T
files = sys.argv[2:] or ["tools/audit/archscore/metrics/common.py", "tools/audit/archscore/metrics/family_splits.py",
                         "tools/audit/archscore/planted/perturb/N3_seam_relabel.py", "tools/audit/seat/agy_capacity_sample.py"]
tracked = {p.rsplit("/", 1)[-1] for p in subprocess.check_output(["git", "-C", root, "ls-files"], text=True).split()}
NAME = re.compile(r"(?<![\w./$<-])([a-z_][a-z0-9_]*\.(?:py|md))\b")
n = 0
for f in files:
    text = T.read(root, f)
    units = T.units_of(f, text, "D5")
    rest = text
    for _, _, _, t in units:
        rest = rest.replace(t, "")
    for _, line, _, t in units:
        for name in sorted(set(NAME.findall(t))):
            if name in tracked or name in rest:
                continue
            print(f"{f}:{line}: {name}")
            n += 1
print(f"RESULT c2_untracked_file_names={n}")
