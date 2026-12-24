#!/usr/bin/env python3
# Extract the run bodies of the governance.yml wave-script job, in order, so
# run.sh executes every one of them exactly as CI does (minus `uses:` steps).
# Writes wave/NN-<slug>.sh and wave/index.txt ("<slug>\t<path>" per line).
import os
import re
import sys

import yaml

ROOT = sys.argv[1]
src = os.path.join(ROOT, ".github", "workflows", "governance.yml")
with open(src, encoding="utf-8") as fh:
    doc = yaml.safe_load(fh)
steps = doc["jobs"]["wave-script"]["steps"]
out = os.path.join(ROOT, "cloud-run", "wave")
os.makedirs(out, exist_ok=True)
index = []
n = 0
for st in steps:
    if "run" not in st:
        continue
    n += 1
    name = st.get("name", f"step-{n}")
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:60]
    path = os.path.join(out, f"{n:02d}-{slug}.sh")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(st["run"])
    index.append(f"{name}\t{path}")
with open(os.path.join(out, "index.txt"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(index) + "\n")
print(len(index))
