"""What part 5 saves of the `mutation` job, head by head.

    python3 pinmix.py REPO ROWS FACTORS OUT        (cwd REPO; PYTHONPATH tests:tests/hastub)

The job drives up to 10 mutants (at most 3 a file, 2 whose script takes over 900 s) of the head's changed production files, each starting with the script its pin names, after one
traced clean run of every script used; 3 at once. Job logs cannot be read here, so the draw is made anew: pins of the files the head changes, seeded.
FACTORS: {script: {"whole": s, "clean": x, "mutant": x, "stop": x, "wstop": x}} as shares of the whole script, from pins.py; a script without a measurement
keeps its full time ("floor") or gets the pooled share ("pooled").
"""
import collections, json, os, random, re, statistics as st, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
repo, rowsf, facf, outf = sys.argv[1:5]
import glob
P = "custom_components/heatpump_optimizer/"
sec = {os.path.relpath(f, "tests/closures_recorded")[:-5]: float(json.load(open(f)).get("seconds") or 0) for f in glob.glob("tests/closures_recorded/**/*.json", recursive=True)}
pins = collections.defaultdict(list)
for f in glob.glob("tests/mutation_ledger/killed_by/**/*.json", recursive=True):
    pins[os.path.dirname(os.path.relpath(f, "tests/mutation_ledger/killed_by"))].append(json.load(open(f))["killed_by"])
F = json.load(open(facf)); R = [x for x in json.load(open(rowsf)) if x["event"] == "pull_request"]
g = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True)
FP = g("rev-list", "--first-parent", "--reverse", "--since=2026-11-20", "origin/main").stdout.split()
anc = lambda a, b: g("merge-base", "--is-ancestor", a, b).returncode == 0


def files(x):
    h, m = x["head"], "origin/main"
    if anc(h, m):
        lo, hi = 0, len(FP) - 1
        while lo < hi:
            k = (lo + hi) // 2
            if anc(h, FP[k]): hi = k
            else: lo = k + 1
        m = FP[lo] + "^"
    r = g("diff", "--name-only", g("merge-base", m, h).stdout.strip(), h, "--", P)
    return [f[len(P):] for f in r.stdout.split() if f.endswith(".py")]


def lpt(ws, n=3):
    h = [0.0] * n
    for w in sorted(ws, reverse=True): h.sort(); h[0] += w
    return max(h)


with ThreadPoolExecutor(4) as ex: FS = list(ex.map(files, R))
pooled = {k: sum(f[k] * f["whole"] for f in F.values() if f[k]) / sum(f["whole"] for f in F.values() if f[k]) for k in ("clean", "mutant", "stop", "wstop")}
rng = random.Random(20261231); out = {}; stat = collections.defaultdict(list); cover = collections.Counter()
for x, fs in zip(R, FS):
    pool = [k for f in fs for k in rng.sample(pins[f], min(3, len(pins[f]))) if k in sec]; rng.shuffle(pool)
    pool = [k for i, k in enumerate(pool) if sec[k] <= 900 or sum(sec[q] > 900 for q in pool[:i]) < 2][:10]
    if not pool: continue
    d = set(pool); now = lpt([sec[k] * 1.08 for k in d]) + lpt([sec[k] for k in pool]); r = {}
    for k in pool: cover[k in F] += sec[k]
    for lab, dflt in (("floor", None), ("pooled", pooled)):
        f = lambda k, w: F[k][w] if k in F and F[k][w] else dflt[w] if dflt else 1.0
        r["wstop_" + lab] = (lpt([sec[k] * 1.08 for k in d]) + lpt([sec[k] * f(k, "wstop") for k in pool])) / now
        r["wstopnoclean_" + lab] = lpt([sec[k] * f(k, "wstop") for k in pool]) / now
        r["blocks_" + lab] = (lpt([sec[k] * f(k, "clean") for k in pool]) + lpt([sec[k] * f(k, "mutant") for k in pool])) / now
        r["blockstop_" + lab] = (lpt([sec[k] * f(k, "clean") for k in pool]) + lpt([sec[k] * f(k, "stop") for k in pool])) / now
    r["now"] = now; out[x["id"]] = r
    for k, v in r.items(): stat[k].append(v)
json.dump(out, open(outf, "w"))
print(f"{len(out)} of {len(R)} heads change a production file with pins; scripts with a measurement carry {100*cover[True]/sum(cover.values()):.0f} % of the drawn pins' seconds")
for k in ("wstop_floor", "wstopnoclean_floor", "wstop_pooled", "blocks_floor", "blocks_pooled", "blockstop_floor", "blockstop_pooled"): v = sorted(stat[k]); print(f"  {k:<18} job's work after / before: median {st.median(v):.2f}, 80th pct {v[int(.8*len(v))]:.2f}, by time {sum(a*b for a, b in zip(stat[k], stat['now']))/sum(stat['now']):.2f}")
