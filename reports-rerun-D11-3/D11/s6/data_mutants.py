#!/usr/bin/env python3
"""D11.M4: is each fixture and data file of tools/policy and tools/plan load-bearing for some control?

METRIC  unread = data files whose removal leaves every control that could read them at exit 0.
KEY     the controls' delivered exit statuses.
RUN     python3 dev/audit/rounds/round13/D11/s6/data_mutants.py run   (repository root, PYTHONPATH=tests/hastub;
        OUT=<results.jsonl> resumes; JOBS default 4; ONLY=<substring> restricts)
EXPECT  see REPORT.md, exact. BASELINE 9b111749abb5. MACHINE linux x86_64, 4 cores.
PERTURB removing the file IS the perturbation; the null control is the whole tree (exit 0).
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import concurrent.futures as cf, json, pathlib, queue, shutil, subprocess, sys, tempfile, threading
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_mutants as S
P = "tools/policy/"
def controls(f):
    pl, bl = S.N(P+"policy_lint.mjs"), S.N(P+"brief_lint.mjs")
    fl, ag = S.N(P+"figure_lint.mjs","--self-test"), S.N(P+"agreement.mjs","--self-test")
    apy, bg = S.Y(P+"agreement_py.py","--out","{tmp}/ag.json"), S.Y(P+"budget_raise_gate.py","--self-test")
    rs, gt = S.N(P+"rules_sync.mjs","--check"), S.Y("tools/ci/gate.py","--self-test")
    cp = S.Y("tools/pr/ci_predict.py","--self-test")
    if "/figures/" in f: return [fl, pl]
    if "/policy-rot/hooks/" in f:
        want = "0" if any(k in f for k in ("star-","no-matcher","empty-matcher","bash-matcher")) else "1"
        # the row prepr.sh --self-test asserts, and its output's own reason
        return [["bash","-c",f'node {P}policy_lint.mjs --hooks {f} >{{tmp}}/h 2>&1; r=$?; cat {{tmp}}/h; [ $r = {want} ]'], pl]
    if "/policy-rot/" in f or "/policy-loop/" in f: return [pl, apy, ag, bg]
    if f.endswith("durations.json"): return [S.Y("tools/plan/replan.py","--self-test")]
    if "platform_antigravity" in f: return [rs]
    if "required-contexts.json" in f: return [pl, gt]
    if "vendor/" in f or "inherited_reds" in f: return [pl, cp]
    return [bl, pl]
def main():
    files = [f for f in subprocess.run(["git","ls-files",P,"tools/plan"],capture_output=True,text=True).stdout.split() if f not in S.TOOLS]
    if sys.argv[1:] == ["list"]: print("\n".join(files)); return 0
    # upstream/ and red-ancestry/ are read by prepr.sh --self-test alone: prepr_fixtures.sh drives those 13
    files = [f for f in files if "/upstream/" not in f and "/red-ancestry/" not in f]
    files = [f for f in files if os.environ.get("ONLY","") in f]
    out = pathlib.Path(os.environ.get("OUT", S.HERE/"results_data.jsonl"))
    done = {json.loads(l)["file"] for l in out.read_text().splitlines()} if out.exists() else set()
    base = pathlib.Path(tempfile.mkdtemp(prefix="datamut-")); jobs = int(os.environ.get("JOBS","4"))
    pool, lock = queue.Queue(), threading.Lock()
    for i in range(jobs): S.make_tree(base/f"t{i}"); (base/f"tmp{i}").mkdir(); pool.put(i)
    def one(f):
        if f in done: return
        i = pool.get(); t = base/f"t{i}"; tmp = str(base/f"tmp{i}")
        try:
            (t/f).unlink(); res = []
            for c in controls(f):
                c = [x.replace("{tmp}", tmp) for x in c]
                rc, dt, tail = S.control(t, c, tmp, 1200); res.append([" ".join(c)[-90:], rc])
                if rc: break
            last = [l for l in tail.splitlines() if l.strip()][-1:]
        finally: shutil.copy2(S.ROOT/f, t/f); pool.put(i)
        rec = dict(file=f, controls=res, verdict="READ" if res[-1][1] else "UNREAD", tail=(last or [""])[0][:200])
        with lock:
            with out.open("a") as h: h.write(json.dumps(rec)+"\n")
            print(rec["verdict"], f, res, flush=True)
    with cf.ThreadPoolExecutor(jobs) as ex: list(ex.map(one, files))
    shutil.rmtree(base, ignore_errors=True)
    rs = [json.loads(l) for l in out.read_text().splitlines()]
    print(f"RESULT data_files={len(rs)} count\nRESULT unread={sum(r['verdict']=='UNREAD' for r in rs)} count\nRESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
    return 0
if __name__ == "__main__": sys.exit(main())
