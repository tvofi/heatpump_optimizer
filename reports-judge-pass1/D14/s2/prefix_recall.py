#!/usr/bin/env python3
"""D14.M3 pre-fix re-find: the baseline's ratcheted enumerators run on the trees where the
ledger's instances were live.
Metric: per class, the ledger instances that carry a package path (`R<n> sw:<path>::<symbol>`)
which the enumerator, overlaid on round n's baseline tree, names (file and symbol) in a seam line.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/prefix_recall.py OUTDIR [CLASS...]
Hooks: tools/audit/classes/ratchet.py:count. Perturbation: overlay an enumerator whose package
glob is empty (or run it at the fixed tree): named falls to 0.
Baseline 9b111749abb5; 4-core Linux cloud box. Counts only, contention-immune.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path.cwd(); out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); only = sys.argv[2:]
led = json.load(open("dev/audit/config/bugclasses.json"))
rat = json.load(open("dev/audit/config/class_ratchet.json"))["classes"]
bases = led["_round_baselines"]
print("round baselines:", json.dumps(bases)[:600])
# R10/R11: the SHAs the rounds' own harness headers name most often
bases = {**bases, "R10": "17f1c55fad", "R11": "92d38ecb64"}
def sha(r):
    v = bases.get(r) or bases.get(r.lstrip("R"))
    if isinstance(v, dict): v = next((x for x in v.values() if re.fullmatch(r"[0-9a-f]{7,40}", str(x))), None)
    m = re.search(r"[0-9a-f]{7,40}", str(v)); return m and m.group(0)
want = {}
for c in rat:
    if only and c not in only: continue
    for i in led.get(c, {}).get("instances", []):
        s = i if isinstance(i, str) else json.dumps(i)
        m = re.match(r"(R\d+) sw:([^:\s]+)::?(.*)", s)
        if m: want.setdefault((c, m[1]), []).append((m[2], m[3]))
root = Path(tempfile.mkdtemp(prefix="d14s2-pre-")); trees = {}
for r in sorted({k[1] for k in want}):
    b = sha(r)
    if not b: print("NOBASE", r); continue
    t = root / r; t.mkdir()
    p = subprocess.run(f"git archive {b} | tar x -C {t}", shell=True, capture_output=True, text=True)
    if p.returncode or not (t / "tests").exists(): print("NOTREE", r, b, p.stderr[:200]); continue
    # the baseline's detectors, config and stub over the historical product
    shutil.rmtree(t/"tools/audit/classes", ignore_errors=True); shutil.copytree(R/"tools/audit/classes", t/"tools/audit/classes")
    shutil.copy(R/"tools/audit/enumerate.py", t/"tools/audit/enumerate.py")
    (t/"dev/audit/config").mkdir(parents=True, exist_ok=True); shutil.copy(R/"dev/audit/config/class_ratchet.json", t/"dev/audit/config/class_ratchet.json")
    trees[r] = t
def cell(k):
    c, r = k
    if r not in trees: return k, None, "", 0
    env = {**os.environ, "PYTHONPATH": f"{trees[r]}/tests/hastub:{trees[r]}/custom_components"}
    e = rat[c]; t0 = time.time()
    p = subprocess.run([sys.executable, str(trees[r]/e["enumerator"]), *e["args"]], cwd=trees[r], env=env, capture_output=True, text=True)
    return k, p.returncode, p.stdout + p.stderr, time.time() - t0
rows = []
with ThreadPoolExecutor(2) as ex:
    for k, rc, txt, s in ex.map(cell, sorted(want)):
        c, r = k; (out / f"{c}-{r}.txt").write_text(txt)
        seams = [m.group(1) for m in re.finditer(rat[c]["seam"], txt, re.M)]
        named = missed = 0
        for path, sym in want[k]:
            f = path.rsplit("/", 1)[-1]; stem = f.rsplit(".", 1)[0]
            toks = [x for x in (y.rstrip("_") for y in re.findall(r"[A-Za-z_][A-Za-z0-9_]{3,}", sym))][:6]
            infile = [x for x in seams if f in x or re.search(rf"\b{re.escape(stem)}\b", x)]
            hit = any(any(tok in x for tok in toks) for x in infile)
            named += hit; missed += not hit
            print(f"  {'HIT ' if hit else 'MISS'} {c} {r} {path}::{sym[:110]} (seams in file: {len(infile)})")
        print(f"RESULT recall_{c}_{r}={named}/{named+missed} rc={rc} seams={len(seams)} wall={s:.0f}s", flush=True)
shutil.rmtree(root)
