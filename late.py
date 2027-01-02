import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from own import *
print("TREE", os.path.basename(os.getcwd()))
D = ["partial", "dhw-only", "partial", "dhw-only", "dhw-only", "partial"]
for l in (1, 3, 6, 12, 17, 29): measure(f"takes at once, reports {l} late", D, report="late", rlate=l)
for l in (1, 3, 6, 12, 17, 29): measure(f"takes {l} late", D, how="late", late=l)
measure("opposite", D, report="wrong")
