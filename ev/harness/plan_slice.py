"""REVIEWER's instrument: runs only the R12-SEAM-cycle section of tests/features_plan.py.
Preamble = everything before the first R.section call. Run from a tree root."""
import os, re, sys
sys.path.insert(0, os.path.abspath("tests"))
p = os.path.abspath("tests/features_plan.py")
L = open(p).read().split("\n")
first = next(i for i, l in enumerate(L) if l.startswith("R.section("))
s = next(i for i, l in enumerate(L) if l.startswith("R.section(") and "R12-SEAM-cycle" in l)
e = max(i for i, l in enumerate(L) if l.startswith("sys.exit(R.close"))
src = "\n".join(L[:first] + L[s:])
exec(compile(src, p, "exec"), {"__name__": "__main__", "__file__": p})
