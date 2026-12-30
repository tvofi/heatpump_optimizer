"""outcomes.py <log folder>: per test script, checks passed and failed on head and with the patch, and whether the same ones."""
import re, sys
d = sys.argv[1]
for f in ("features_model", "features_surface", "guard_pins", "physics_metamorphic", "structure"):
    g = {}
    for t in ("head", "new"):
        L = open(f"{d}/{t}.{f}.log", errors="replace").read().splitlines()
        ok = [re.sub(r"\s\s\[.*", "", l) for l in L if re.match(r"\s*ok   ", l)]; bad = [re.sub(r"\s\s\[.*", "", l) for l in L if re.match(r"\s*FAIL ", l)]
        g[t] = (ok, bad, L[-1], L[-2].strip()[:150])
    a, b = g["head"], g["new"]
    print(f"{f}: head {len(a[0])} ok {len(a[1])} FAIL {a[2]}; patch {len(b[0])} ok {len(b[1])} FAIL {b[2]}; same FAIL lines: {a[1] == b[1]}; last line: {b[3]}")
    if f in ("guard_pins", "physics_metamorphic", "structure"): print("   " + "\n   ".join(x.strip()[:200] for x in b[1]))
L = open(f"{d}/new.stress.log", errors="replace").read().splitlines()
print("stress, patch:"); print("\n".join("   " + l.strip()[:420] for l in L if re.match(r"\s*FAIL ", l) or "whole sweep:" in l or "own recorded cost" in l or "re-solve" in l), "\n  ", L[-2], L[-1])
