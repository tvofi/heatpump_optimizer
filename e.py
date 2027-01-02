"""A person's Cool between two cycles, the next heating step harder than the one before: the writes into a cooling pump."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from own import *
print("TREE", os.path.basename(os.getcwd()))
for nm, q in (("heat to harder heat", ["partial", "partial", "hard", "hard"]), ("heat to hot water", ["partial", "partial", "dhw-only", "dhw-only"])):
    r, w, _ = measure("Cool from 20, " + nm, q, how="ignores", own={20: "Cool"}, every=60); print("   ", w)
