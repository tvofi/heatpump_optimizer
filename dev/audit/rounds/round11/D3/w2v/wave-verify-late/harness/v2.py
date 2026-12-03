#!/usr/bin/env python3
"""V2 (verifier D3-w2v): for each key, write its one-line mutant (from s1/state/results/complete/<key>.json,
refusing a moved line) ON DISK into the production file of a private copy of custom_components/, run
v2_worker.py against the clean copy and the mutant copy, and count rows that differ (in-domain / out-of-domain).
Metric (V2): rows of this verifier's own seeded+constructed input set whose returned value differs between the
baseline package and the on-disk one-line mutant package; reported with the constructed-case values.
Command: PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 python3 harness/v2.py <tree> <outdir>"""
import json, os, shutil, subprocess, sys, tempfile, pathlib
tree, outd = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); outd.mkdir(parents=True, exist_ok=True)
H = pathlib.Path(__file__).parent
FN = {2587: "valve", 2593: "valve", 2594: "valve", 2598: "valve", 2851: "mold", 2852: "mold", 2854: "mold", 2856: "mold",
      2906: "wood", 2946: "wood", 2998: "dhw", 3004: "dhw", 3073: "newton", 3080: "newton"}
tmp = pathlib.Path(tempfile.mkdtemp(prefix="w2v-"))
base = tmp / "base"; shutil.copytree(tree / "custom_components", base / "custom_components")
env = dict(os.environ, OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
def run(root, fn):
    r = subprocess.run([sys.executable, "-I", str(H / "v2_worker.py"), str(root), fn, str(tree)], capture_output=True, text=True, env=env, timeout=1800)
    if r.returncode: raise SystemExit(r.stderr[-2000:])
    return json.loads(r.stdout)
cache = {}
for line in open(H / "keys.tsv"):
    if not line.strip(): continue
    key, ln = line.split("\t")[:2]; ln = int(ln)
    o = outd / f"{key}.json"
    if o.exists(): continue
    mut = json.load(open(tree / f"dev/audit/rounds/round11/D3/s1/state/results/complete/{key}.json"))["mutant"]
    assert mut["line"] == ln
    mroot = tmp / key; shutil.copytree(base, mroot)
    f = mroot / mut["file"]; L = f.read_text().split("\n")
    if L[ln - 1] != mut["old"]: raise SystemExit(f"REFUSE moved line {key}: {L[ln-1]!r} != {mut['old']!r}")
    L[ln - 1] = mut["new"]; f.write_text("\n".join(L))
    fn = FN[ln]
    if fn not in cache: cache[fn] = run(base, fn)
    b, m = cache[fn], run(mroot, fn)
    diff = [(x[0], x[1], x[2], y[2]) for x, y in zip(b, m) if x[2] != y[2]]
    res = {"key": key, "line": ln, "fn": fn, "mutant": mut, "n_rows": len(b), "n_in_domain": sum(1 for x in b if x[1]),
           "n_differing": len(diff), "n_differing_in_domain": sum(1 for d in diff if d[1]),
           "n_differing_out_of_domain": sum(1 for d in diff if not d[1]),
           "constructed": [[x[0], x[2], y[2]] for x, y in zip(b, m) if not x[0].startswith(("rand", "vec"))],
           "first_diffs": [list(d) for d in diff[:8]], "load1": os.getloadavg()[0]}
    json.dump(res, open(o, "w"), indent=1)
    print("V2", key, fn, "differ", res["n_differing"], "in_domain", res["n_differing_in_domain"], "of", res["n_rows"], flush=True)
    shutil.rmtree(mroot)
# null control: the clean copy against itself (a second process)
nul = {fn: sum(1 for x, y in zip(cache[fn], run(base, fn)) if x[2] != y[2]) for fn in cache}
json.dump(nul, open(outd / "null.json", "w")); print("V2-NULL", nul)
shutil.rmtree(tmp); print("V2-DONE")
