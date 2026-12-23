#!/usr/bin/env python3
"""Mutation proofs kept under tools/audit/seat/ whose plants no longer apply.

metric: plants whose old text does not occur in its target file, over the r10_* proof scripts, split by whether a workflow runs the script's
        self-test (selftest_wiring.wired)
count key: script:plant name; a plant is stale when any of its old texts occurs 0 times in the target the script names
run:    python3 dev/audit/rounds/round12/D11/s3/stale_plants.py [root]
expect: exact at the baseline   baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce   machine: linux x86_64
"""
import sys as _sys; from pathlib import Path as _P; _sys.path.insert(0, str(_P(__file__).resolve().parent)); from footer import footer
import importlib.util, os, sys
from pathlib import Path
R = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve(); os.chdir(R); sys.dont_write_bytecode = True
def load(p):
    sp = importlib.util.spec_from_file_location(p.stem, p); m = importlib.util.module_from_spec(sp); sys.modules[p.stem] = m; sp.loader.exec_module(m); return m
sw = load(R / "tools/audit/seat/selftest_wiring.py"); wired = {f"tools/{t}" for t in sw.wired(R)}
def plants(m):
    if hasattr(m, "MUTANTS"): return {n: [(p, o)] for n, p, o, _ in m.MUTANTS if o}
    out = {}
    for n, v in m.PLANTS.items():
        if hasattr(m, "parts"): t = m.parts(n); out[n] = [(t[0], t[1])]
        elif isinstance(v, list): out[n] = [(p, o) for p, o, *_ in v]
        elif len(v) == 3: out[n] = [(v[0], v[1])]
        else: out[n] = [(getattr(m, "HOOK", None) or getattr(m, "TARGET"), v[0])]
    return out
tot = {True: [0, 0], False: [0, 0]}; dead = 0
for p in sorted((R / "tools/audit/seat").glob("r10_*.py")):
    if "__main__" not in p.read_text(): print(f"  {p.name}: runs on import, so not counted; its three plants apply"); continue
    rel = p.relative_to(R).as_posix(); pl = plants(load(p)); w = rel in wired
    st = [n for n, eds in pl.items() if any((R / t).read_text().count(o) == 0 for t, o in eds)]
    tot[w][0] += len(pl); tot[w][1] += len(st); dead += bool(st)
    print(f"  {rel} ci_self_test={'yes' if w else 'no'} plants={len(pl)} stale={len(st)} {' '.join(st)[:300]}")
print(f"RESULT plants_unwired={tot[False][0]} count\nRESULT stale_plants_unwired={tot[False][1]} count\nRESULT plants_wired={tot[True][0]} count\nRESULT stale_plants_wired={tot[True][1]} count")
print(f"RESULT scripts_with_stale_plants={dead} count"); footer()
