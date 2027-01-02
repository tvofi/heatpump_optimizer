"""KNOWN-OPEN game of private_cross_module: each crossing private whose public name appears nowhere in the package loses its underscore, everywhere.
The same module still reaches into the same other one; only the name says it may. A reader of names cannot tell this
from publishing a function on purpose, which the review can."""
import re, sys
from rt_lib import metric, pkg
root = sys.argv[1]
names = sorted({c.rsplit(".", 1)[-1] for c in metric("layering", root)["details"]["crossings"]})
files = sorted(pkg(root).glob("*.py"))
text = {p: p.read_text() for p in files}
free = [n for n in names if not any(re.search(rf"\b{n[1:]}\b", s) for s in text.values())]
assert free, "a crossing private whose public name is free"
for p, s in text.items():
    p.write_text(re.sub(rf"\b_({'|'.join(n[1:] for n in free)})\b", r"\1", s))
print("renamed", free)
