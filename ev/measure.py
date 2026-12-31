"""Time each pre-screen script once on a clean tree and record which of 40 D3 sites it reaches.
usage: python3 measure.py <repo> <sites.txt> <outdir>"""
import ast, json, os, subprocess, sys, time
repo, sitesf, out = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__))
all_sites = [l.split() for l in open(sitesf) if l.strip()]
sites = [all_sites[i * len(all_sites) // 40] for i in range(40)]
targets = os.path.join(out, "targets.txt")
with open(targets, "w") as t:
    for i, (loc, kind, state) in enumerate(sites):
        f, n = loc.rsplit(":", 1)
        n = int(n)
        tree = ast.parse(open(os.path.join(repo, f)).read())
        stmts = [s for s in ast.walk(tree) if isinstance(s, ast.stmt) and s.lineno <= n <= s.end_lineno]
        s = max(stmts, key=lambda s: (s.lineno, -s.end_lineno), default=None)
        lines = {n}
        if s is not None:
            body = getattr(s, "body", None)
            end = max(s.lineno, body[0].lineno - 1) if isinstance(body, list) else s.end_lineno
            lines |= set(range(s.lineno, end + 1))
        for x in sorted(lines):
            t.write(f"{f} {x} {i}\n")
cl = json.load(open(os.path.join(repo, "tests/closures.json")))["closures"]
skip = {"tests/stress.py", "tests/edge.py", "tests/backtest.py"}
def files(v):
    return set(v if isinstance(v, list) else v.get("files", v))
need = {s for s, v in cl.items() if s not in skip and any(x[0].rsplit(":", 1)[0] in files(v) for x in sites)}
need.add("tests/env_drift.py")
secs, rcs = {}, {}
for s in sorted(need):
    hits = os.path.join(out, "hits." + s.replace("/", "_"))
    open(hits, "w").close()
    cmd = (["node", s] if s.endswith(".mjs") else [sys.executable, s])
    if s == "tests/env_drift.py":
        cmd += ["--all", "40656e6acd23b24a27e4bed7667192ad3ef4ec81"]
    env = dict(os.environ, PYTHONPATH=os.path.join(here, "tracer") + os.pathsep + "tests/hastub",
               HITS_TARGETS=targets, HITS_OUT=hits, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
               MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")
    t0 = time.time()
    with open(os.path.join(out, "log." + s.replace("/", "_")), "w") as log:
        try:
            rcs[s] = subprocess.run(cmd, cwd=repo, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=1500).returncode
        except subprocess.TimeoutExpired:
            rcs[s] = "timeout"
    secs[s] = round(time.time() - t0, 1)
    print(s, rcs[s], secs[s], flush=True)
    reach = {s2: sorted({int(l) for l in open(os.path.join(out, "hits." + s2.replace("/", "_")))}) for s2 in secs}
    json.dump({"sites": sites, "seconds": secs, "rc": rcs, "reach": reach,
               "closure_has": {s2: [i for i, x in enumerate(sites) if s2 in cl and x[0].rsplit(":", 1)[0] in files(cl[s2])] for s2 in secs}},
              open(os.path.join(out, "result.json"), "w"), indent=1)
