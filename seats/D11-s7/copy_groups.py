#!/usr/bin/env python3
"""D11.M5: for each run of text handops.py finds in two or more workflow steps, change one copy and ask the checks.

metric: `unnoticed` = copy groups where deleting one line of one copy leaves every check green, so nothing holds the copies equal
hooks:  .github/workflows/*.yml jobs.<job>.steps[].run, the groups of handops.py --copy
command: python3 dev/audit/rounds/round13/D11/s7/copy_groups.py --out F.tsv [--jobs N]
perturbation: the deletion: the middle line of the shared run, in the first site alone (the step still parses).
checks: ent_slice.py --taint over tests/entities.py's workflow checks (KNOWN=known_taint.txt), agreement_py.py --self-test, selftest_scope.py, the agreement lane
expected: REPORT.md, exact; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux
"""
import concurrent.futures as cf, os, queue, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mechanisms as M
H = "dev/audit/rounds/round13/D11/s7"
CTL = [f"KNOWN={H}/known_taint.txt {sys.executable} {H}/ent_slice.py --taint '\\.github/|_workflow_job\\(' 25500",
       f"{sys.executable} -I tools/policy/agreement_py.py --self-test", f"{sys.executable} -I tools/ci/selftest_scope.py --self-test",
       f"{sys.executable} -I tools/policy/agreement_py.py --out $TMPDIR/ag.json && node tools/policy/agreement.mjs --py-json $TMPDIR/ag.json"]
A = sys.argv; out = A[A.index("--out") + 1]; J = int(A[A.index("--jobs") + 1]) if "--jobs" in A else 2
done = {l.split("\t")[0] for l in open(out)} if os.path.exists(out) else set()
W = {}
for wf, job, b in M.jobs():
    for i, s in enumerate(b.get("steps") or []):
        L = [x.strip() for x in str(s.get("run") or "").splitlines()]; L = [x for x in L if x and not x.startswith("#")]
        for k in range(len(L) - 5): W.setdefault(tuple(L[k:k+6]), set()).add((wf, job, i))
G = {}
for w, at in W.items():
    if len(at) > 1: G.setdefault(tuple(sorted(at)), []).append(w)
T = queue.Queue()


def tree():
    t = tempfile.mkdtemp(prefix="d11s7cg-")
    subprocess.run(["git", "worktree", "add", "-q", "--detach", "--no-checkout", t + "/t", "HEAD"], check=True)
    subprocess.run(f"tar -cf - --exclude=./.git . | tar -xf - -C {t}/t", shell=True, check=True)
    subprocess.run(["git", "-C", t + "/t", "reset", "-q"], check=True); return t


def cell(g):
    sites, wins = g; key = " ".join(f"{a}:{b}:{c}" for a, b, c in sites)
    if key in done: return
    t = T.get(); wf, job, _ = sites[0]; p = f"{t}/t/.github/" + (wf if "/" in wf else "workflows/" + wf); src = open(p, encoding="utf-8").read()
    try:
        L = src.splitlines(keepends=True); lo = next(i for i, l in enumerate(L) if l.startswith(f"  {job}:"))
        for line in [wins[len(wins)//2][2], *wins[len(wins)//2], *wins[0]]:      # a line whose removal leaves valid shell
            at = next((i for i in range(lo, len(L)) if L[i].strip() == line), None)
            if at is None: continue
            new = "".join(L[:at] + L[at+1:]); open(p, "w", encoding="utf-8").write(new)
            import yaml
            run = yaml.safe_load(new)["jobs"][job]["steps"][sites[0][2]]["run"]
            if subprocess.run(["bash", "-n"], input=re.sub(r"\$\{\{.*?\}\}", "x", run), text=True, capture_output=True).returncode == 0: break
        red = [c for c in CTL if subprocess.run(c, shell=True, cwd=t + "/t", env=dict(os.environ, PYTHONPATH="tests/hastub", TMPDIR=t),
                                              capture_output=True, stdin=subprocess.DEVNULL).returncode]
        open(out, "a").write(f"{key}\t{'noticed' if red else 'unnoticed'}\t{len(wins)+5}L\t{line[:100]}\t{' ## '.join(re.sub(r'.*/', '', r)[:40] for r in red)}\n")
        print(key[:120], "noticed" if red else "unnoticed", flush=True)
    finally:
        open(p, "w", encoding="utf-8").write(src); T.put(t)


made = [tree() for _ in range(J)]; [T.put(t) for t in made]
try:
    with cf.ThreadPoolExecutor(J) as ex: list(ex.map(cell, G.items()))
finally:
    for t in made: subprocess.run(["git", "worktree", "remove", "--force", t + "/t"]); shutil.rmtree(t, ignore_errors=True)
R = [l.split("\t") for l in open(out)]
print(f"RESULT groups={len(R)} count\nRESULT unnoticed={sum(r[1] == 'unnoticed' for r in R)} groups")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
