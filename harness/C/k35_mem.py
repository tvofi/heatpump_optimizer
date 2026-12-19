"""Verifier C, D9-k3-5: retained bytes per solve, own instrument, and stress's own memory probe.  cwd = tree root.
  python3 k35_mem.py slope LABEL WARM N      -> one interpreter; WARM untraced-free warm-up solves, then N solves; after
       each: gc.collect(); sample = sys.getallocatedblocks()-independent metric: tracemalloc current (started before warm-up)
       ... metric printed: least-squares slope of tracemalloc traced-current over the N measured solves, bytes/solve,
       and the endpoint difference (current[N]-current[0])/N.  (Own definition: tracemalloc runs over warm-up too, so the
       slope includes no start-up artefact of starting the tracer late.)
  python3 k35_mem.py probe LABEL DRAWS       -> stress._run_memory_probe(--memory-probe spec) DRAWS times from THIS tree
       (the gate's own entry point and env) plus one --memory-baseline, judged by stress.traced_fail_threshold /
       rss_attrib_fail_threshold against tests/stress_budgets.json.
"""
import os, sys, json, gc
root = os.getcwd()
for p in ("custom_components", "tests/hastub", "tests"):
    sys.path.insert(0, os.path.join(root, p))
args = sys.argv[1:]; sys.argv = [sys.argv[0]]
import tracemalloc, stress
combos = {c["label"]: {k: v for k, v in c.items() if k != "label"} for c in stress.sweep_combinations()}
label = args[1]; spec = combos[label]
if args[0] == "slope":
    warm, n = int(args[2]), int(args[3])
    tracemalloc.start()
    for _ in range(warm):
        stress.build_case(**spec)
    gc.collect(); cur = [tracemalloc.get_traced_memory()[0]]
    for i in range(n):
        stress.build_case(**spec); gc.collect(); cur.append(tracemalloc.get_traced_memory()[0])
    xs = list(range(len(cur))); mx = sum(xs)/len(xs); my = sum(cur)/len(cur)
    slope = sum((x-mx)*(y-my) for x, y in zip(xs, cur))/sum((x-mx)**2 for x in xs)
    h = len(cur)//2
    def sl(a, b):
        X = xs[a:b]; Y = cur[a:b]; mX = sum(X)/len(X); mY = sum(Y)/len(Y)
        return sum((x-mX)*(y-mY) for x, y in zip(X, Y))/sum((x-mX)**2 for x in X)
    print(f"RESULT slope label={label} warm={warm} n={n} slope_B_per_solve={slope:.1f} first_half={sl(0,h+1):.1f} second_half={sl(h,len(cur)):.1f} "
          f"endpoint={(cur[-1]-cur[0])/n:.1f} load1={os.getloadavg()[0]:.2f}")
else:
    draws = int(args[2]); env = stress._memory_probe_env()
    table = json.load(open("tests/stress_budgets.json")); row = table[label]
    base = float(stress._run_memory_probe(["--memory-baseline"], env)["rss_mb"])
    tt = stress.traced_fail_threshold(float(row["traced_peak_mb"])); rt = stress.rss_attrib_fail_threshold(float(row["rss_attrib_mb"]))
    out = []
    for _ in range(draws):
        p = stress._run_memory_probe(["--memory-probe", json.dumps(spec)], env)
        att = max(0.0, float(p["rss_mb"]) - base)
        v = [n for n, bad in (("rss_attrib", att > rt), ("traced", float(p["traced_mb"]) > tt)) if bad] or ["pass"]
        out.append((float(p["traced_mb"]), round(att, 1), "+".join(v)))
    print(f"RESULT probe label={label} thresholds traced>{tt:.3f} rss_attrib>{rt:.3f} baseline_rss={base} draws(traced,attrib,verdict)={out} load1={os.getloadavg()[0]:.2f}")
