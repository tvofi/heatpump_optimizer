#!/usr/bin/env python3
"""Verifier's own measure for D11-s1-04: a random sample of the 260 listed sites, each neutered my way.

Metric: of N sampled (seed 13) `uncovered` sites, how many leave `python3 <tool> --self-test` at exit 0 when the first
refusing statement in the `if` body is replaced by a no-op (the finder falsifies the test instead); how many of the sampled
sites judge an input by my reading is done by hand on the printed source. Control sample: judging sites the finder calls
covered (rc != 0 in refusals.jsonl), which must go red.
Run from the D11-s1 export:  PYTHONPATH=tests/hastub python3 ~/verify-D11-1/own_refusals.py [N] [M]
Files are only changed in clones under $TMPDIR. Expected: see REPORT.md.
"""
import ast, json, os, queue, random, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(".").resolve(); D = R / "dev/audit/rounds/round13/D11/s1"
N, M, J = int((sys.argv + ["60"])[1]), int((sys.argv + ["", "24"])[2] or 24) if len(sys.argv) > 2 else 24, 3
TMP = Path(tempfile.mkdtemp(prefix="v_ref_"))
secs = {json.loads(l)["tool"]: (json.loads(l)["rc"], json.loads(l)["secs"]) for l in open(D / "controls.jsonl")}
unc = [l.split()[0].rsplit(":", 1) for l in open(D / "uncovered.txt") if l.strip()]
unc = [(t, int(n)) for t, n in unc]
kills = sorted({(r["tool"], r["line"]) for r in map(json.loads, open(D / "refusals.jsonl")) if r["rc"] not in (0, None) and r["tool"].endswith(".py") and r["kind"] != "exit"})
fast = lambda s: s[0].endswith(".py") and secs.get(s[0], (1, 999))[0] == 0 and secs[s[0]][1] <= 25
rnd = random.Random(13)
us, ks = [s for s in unc if fast(s)], [s for s in kills if fast(s) and s not in set(unc)]
S = [("uncovered", *s) for s in rnd.sample(us, min(N, len(us)))] + [("covered", *s) for s in rnd.sample(ks, min(M, len(ks)))]
pool = queue.Queue()
for i in range(J):
    d = TMP / f"c{i}"; subprocess.run(["git", "clone", "-q", "--shared", str(R), str(d)], check=True); pool.put(d)
env = {k: v for k, v in os.environ.items() if k not in ("GH_TOKEN", "GITHUB_TOKEN") and not k.startswith("CLAUDE")}
env |= {"PYTHONPATH": "tests/hastub", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}


def refusing(n):
    if isinstance(n, (ast.Raise, ast.Return)):
        return True
    return isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)


def one(s):
    kind, t, line = s; d = pool.get()
    try:
        p = d / t; src = p.read_text(); L = src.splitlines(keepends=True)
        nodes = [n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.If) and n.lineno <= line <= n.body[-1].end_lineno]
        nodes = [n for n in nodes if n.lineno == line] or sorted(nodes, key=lambda n: -n.lineno)[:1]
        if not nodes:
            return (*s, "NOSITE", "")
        n = nodes[0]; b = next((x for x in reversed(n.body) if refusing(x)), n.body[-1])
        seg = "".join(L[n.lineno - 1:n.body[-1].end_lineno])[:330]
        sl, el = b.lineno - 1, b.end_lineno
        old = "".join(L[sl:el]); enc = L[sl].encode()
        L[sl:el] = [enc[:b.col_offset].decode() + "pass" + L[el - 1].encode()[b.end_col_offset:].decode()]
        p.write_text("".join(L))
        try:
            rc = subprocess.run(["python3", "-B", t, "--self-test"], cwd=d, env=env, capture_output=True, timeout=max(90, 6 * secs[t][1])).returncode
        except subprocess.TimeoutExpired:
            rc = 124
        p.write_text(src)
        return (*s, rc, seg)
    finally:
        subprocess.run(["git", "checkout", "-q", "."], cwd=d); subprocess.run(["git", "clean", "-fdq"], cwd=d); pool.put(d)


with ThreadPoolExecutor(J) as ex:
    out = list(ex.map(one, S))
for o in out:
    print(f"--- {o[0]} {o[1]}:{o[2]} rc={o[3]}\n{o[4].rstrip()}")
for k in ("uncovered", "covered"):
    r = [o[3] for o in out if o[0] == k]
    print(f"RESULT {k}_sampled={len(r)} count\nRESULT {k}_self_test_green={r.count(0)} count\nRESULT {k}_no_site={r.count('NOSITE')} count")
print(f"RESULT population_uncovered={len(unc)} eligible={len(us)}\nRESULT load1={os.getloadavg()[0]}\nRESULT thread_factor=1.0")
shutil.rmtree(TMP, ignore_errors=True)
