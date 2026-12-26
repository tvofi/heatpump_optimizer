import json, subprocess
from pathlib import Path
names = subprocess.check_output("git diff --diff-filter=A --name-only 9b78484b 631eed34 -- tests/mutation_ledger".split(), text=True).split("\n")
bad = n = 0; killers = {}
for f in filter(None, names):
    if not Path(f).exists(): print("gone at C", f); continue
    d = json.loads(Path(f).read_text()); src = Path(d["anchor"].split(":")[0]).read_text(); n += 1
    if "old" in d and d["old"].strip() not in src: bad += 1; print("STALE", f)
    killers.setdefault(str({k: v for k, v in d.items() if k not in ("anchor", "old", "reason")})[:200], []).append(f)
print(n, "rows,", bad, "stale"); print(json.dumps(d))
for k, v in list(killers.items())[:12]: print(len(v), k)
