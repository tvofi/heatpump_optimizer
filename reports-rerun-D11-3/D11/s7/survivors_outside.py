#!/usr/bin/env python3
"""D11-s7: are the refusals a tool's own self-test misses held by any other check? All of them deleted at once.

metric: `outside_noticed` = checks outside the tool (self-tests that run or import it, the workflow checks of
        tests/entities.py, or the whole of it with --full) that go red with every surviving site of results.tsv deleted.
        0 means no site is held there; --tool narrows a red to one tool.
hooks:  the surviving sites of results.tsv
command: python3 dev/audit/rounds/round13/D11/s7/survivors_outside.py [--full] [--tool PATH ...]
null control: --none (no site deleted): every check green.
expected: REPORT.md, exact; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux
"""
import concurrent.futures as cf, os, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mechanisms as M
H = "dev/audit/rounds/round13/D11/s7"; A = sys.argv; py = sys.executable
tools = [A[i+1] for i, x in enumerate(A) if x == "--tool"]
surv = {l.split("\t")[0] for l in open(H + "/results.tsv") if l.split("\t")[2] == "survived"}
by = {}
for s in M.sites():
    k = f"{s[0]}:{s[1]}:{s[2]}"
    if k in surv and (not tools or s[0] in tools) and "--none" not in A: by.setdefault(s[0], []).append(s[1:])
t = tempfile.mkdtemp(prefix="d11s7so-")
subprocess.run(["git", "worktree", "add", "-q", "--detach", "--no-checkout", t + "/t", "HEAD"], check=True)
subprocess.run(f"tar -cf - --exclude=./.git . | tar -xf - -C {t}/t", shell=True, check=True)
subprocess.run(["git", "-C", t + "/t", "reset", "-q"], check=True)
for p, S in by.items():
    L = open(p, encoding="utf-8").read().splitlines(keepends=True)
    for l, c, el, ec, k in sorted(S, reverse=True):
        if p.endswith(".py"):
            e = [x.encode() for x in L]; L[l-1:el] = [e[l-1][:c].decode() + "pass" + e[el-1][ec:].decode()]
        else: L[l-1] = L[l-1][:c] + (":" if k == "die" else f"{k} 0") + L[l-1][ec:]
    open(f"{t}/t/{p}", "w", encoding="utf-8").write("".join(L))
    r = subprocess.run([py, "-m", "py_compile", f"{t}/t/{p}"] if p.endswith(".py") else ["bash", "-n", f"{t}/t/{p}"], capture_output=True, text=True)
    if r.returncode: print("does not parse together:", p, r.stderr[-200:])
CTL = ["bash tools/audit/seat/body_patch.sh --self-test", "bash tools/audit/seat/open_pr.sh --self-test", "bash tools/audit/seat/update_pr.sh --self-test",
       f"{py} -I tools/policy/agreement_py.py --out $TMPDIR/ag.json && node tools/policy/agreement.mjs --py-json $TMPDIR/ag.json",
       f"{py} -I tools/audit/seat/selftest_absorb.py --self-test", f"{py} tools/audit/seat/batch_build_selftest.py",
       f"KNOWN={H}/known_taint.txt {py} {H}/ent_slice.py --taint '\\.github/|_workflow_job\\(|tools/(ci|pr)/' 25500"]
if "--full" in A: CTL = [f"{py} tests/entities.py"]
def one(c):
    p = subprocess.run(c, shell=True, cwd=t + "/t", env=dict(os.environ, PYTHONPATH="tests/hastub", TMPDIR=t), capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL)
    return c, p.returncode, [x.strip()[:200] for x in p.stdout.splitlines() if re.match(r"\s*FAIL (?!(a\d+|hb|pub):)|\d+ of \d+ .*FAILED|ALL \d+ ", x)], (p.stdout + p.stderr).strip().splitlines()[-1:]
with cf.ThreadPoolExecutor(3) as ex: R = list(ex.map(one, CTL))
subprocess.run(["git", "worktree", "remove", "--force", t + "/t"]); shutil.rmtree(t, ignore_errors=True)
for c, rc, bad, tail in R: print(f"{'red  ' if rc else 'green'} {re.sub(r'(/[^ ]*)+/', '', c)[:90]} | {bad[:20]} | {str(tail)[:160]}")
print(f"RESULT sites_deleted={sum(map(len, by.values()))} sites\nRESULT outside_noticed={sum(bool(r[1]) for r in R)} checks")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
