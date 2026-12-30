"""Usage: drive.py <dir holding the worktrees head/ main/ before/> <outdir>. Interleaves the trees."""
import json, os, platform, statistics as st, subprocess, sys

base, outdir = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
here = os.path.dirname(os.path.abspath(__file__))
LABELS = """flat/2z/dhw flat/2z/space shoulder/2z/dhw shoulder/2z/space shoulder/pv
shoulder/tariff+cycle winter/2z/dhw winter/pv winter/tariff winter/tariff+cycle
winter/tariff+pv winter/tariff+pv+cycle winter_extreme/2z/space winter_mild/2z/space""".split()
ARMS = {"head": "head", "main": "main", "before": "before", "main2": "main"}  # main2: null control
REPS = 5
env = dict(os.environ, OPENBLAS_CORETYPE="Haswell", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
           MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1", PYTHONHASHSEED="0")
procs = {}
for arm, tree in ARMS.items():
    p = subprocess.Popen([sys.executable, os.path.join(here, "worker.py"), os.path.join(base, tree)],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
    assert p.stdout.readline().strip() == "ready", arm
    procs[arm] = p
raw = []
names = list(ARMS)
for rep in range(REPS):
    for i, label in enumerate(LABELS):
        k = (rep + i) % len(names)
        for arm in names[k:] + names[:k]:
            p = procs[arm]
            p.stdin.write(label + "\n"); p.stdin.flush()
            rec = json.loads(p.stdout.readline())
            raw.append(dict(rep=rep, label=label, arm=arm, **rec))
        print(f"rep {rep} {label} done", flush=True)
for p in procs.values():
    p.stdin.close(); p.wait()
json.dump(raw, open(os.path.join(outdir, "raw.json"), "w"), indent=0)

def sel(label, arm, key):
    return [r[key] for r in raw if r["label"] == label and r["arm"] == arm]

def exact(label, arm, key):
    v = sorted(set(sel(label, arm, key)))
    return "/".join(repr(x) for x in v)

lines = ["| scenario | tree | CPU ms median (min-max) | solver evals | simulate steps | objective |",
         "|---|---|---|---|---|---|"]
med = {}
for label in LABELS:
    for arm in ARMS:
        c = sel(label, arm, "cpu_ms")
        med[label, arm] = st.median(c)
        lines.append(f"| {label} | {arm} | {st.median(c):.1f} ({min(c):.1f}-{max(c):.1f}) | "
                     f"{exact(label, arm, 'evals')} | {exact(label, arm, 'steps')} | {exact(label, arm, 'objective')} |")
pairs = [("head", "main"), ("head", "before"), ("main2", "main")]
ratio = ["| scenario | head/main | head/before | null main2/main |", "|---|---|---|---|"]
for label in LABELS:
    ratio.append(f"| {label} | " + " | ".join(f"{med[label, a] / med[label, b]:.3f}" for a, b in pairs) + " |")
worst = []
for a, b in pairs:
    rs = {l: med[l, a] / med[l, b] for l in LABELS}
    hi, lo = max(rs, key=rs.get), min(rs, key=rs.get)
    gm = st.geometric_mean(rs.values())
    worst.append(f"- {a}/{b}: worst {rs[hi]:.3f} ({hi}); best {rs[lo]:.3f} ({lo}); geometric mean {gm:.3f}")
import numpy, scipy
meta = f"python {platform.python_version()}, numpy {numpy.__version__}, scipy {scipy.__version__}, OPENBLAS_CORETYPE=Haswell, one thread, {os.cpu_count()} CPUs, {REPS} repeats"
open(os.path.join(outdir, "tables.md"), "w").write(
    meta + "\n\n## Ratios of median CPU\n\n" + "\n".join(ratio) + "\n\n" + "\n".join(worst)
    + "\n\n## Per scenario and tree\n\n" + "\n".join(lines) + "\n")
print("finished", flush=True)
