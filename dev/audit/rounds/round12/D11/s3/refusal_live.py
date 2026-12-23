#!/usr/bin/env python3
"""Does an instrument's own control go red when one of its refusals is emptied?

metric: refusal sites (refusal_sites.py) whose emptied form leaves the row's own control at exit 0, per row
count key: file:line of a refusal statement; a site counts as live when the control exits non-zero on its emptied form
run:    python3 dev/audit/rounds/round12/D11/s3/refusal_live.py --clone <throwaway clone> [--only <file>[:line]] [--jobs 4] --out <json>
expect: the survivors named in results.json, exact; the identity arm (a trailing comment) stays green on every row
baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce   machine: linux x86_64, 4 cpu
Each run sees a fresh overlay of the clone in its own mount, pid and network namespace (box.sh): read-only root, no network, no
credentials. Needs root for unshare. An emptied refusal in a tool that pushes or merges is never run outside that box.
"""
import argparse, concurrent.futures as cf, json, os, resource, shutil, subprocess, sys, tempfile, time
from pathlib import Path
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v, "1")
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import refusal_sites as RS
SPECIAL = {  # a row whose control is not `<file> --self-test`
  "tools/pr/gh_comment.py": ["python3", "tools/pr/gh_comment.py", "self-test"],
  "tools/pr/app_mint.sh": ["bash", "tools/pr/app_push.sh", "--self-test"],
  "tools/ci/sweep_selftest.py": ["python3", "tools/ci/sweep.py", "--self-test"],
  "tools/ci/selftest_step.sh": ["python3", "tools/ci/selftest_scope.py", "--self-test"],
  "tools/policy/render_md.mjs": ["node", "tests/md_tables.mjs", "--self-test"],
  "tools/policy/check-wave-script.mjs": ["node", "tools/policy/check-wave-script.mjs"],
  "tools/policy/policy_lint_envmatrix.mjs": ["node", "tools/policy/policy_lint_envmatrix.mjs", ".", "/tmp/envm"],
}
SLOW_S, SLOW_CAP = 60, 10  # a control slower than SLOW_S runs SLOW_CAP evenly spaced sites, not all; the row's `sites` says how many it has
def control(f):
    return SPECIAL.get(f) or [{"py": "python3", "sh": "bash", "mjs": "node"}[f.rsplit(".", 1)[1]], f, "--self-test"]
def run(clone, f, text, limit):
    d = tempfile.mkdtemp(prefix="rl-")
    try:
        if text is not None:
            p = Path(d, f); p.parent.mkdir(parents=True); p.write_text(text, encoding="utf-8"); shutil.copymode(Path(clone, f), p)
            chk = {"py": [sys.executable, "-c", "import ast,sys;ast.parse(open(sys.argv[1]).read())"], "sh": ["bash", "-n"], "mjs": ["node", "--check"]}[f.rsplit(".", 1)[1]]
            if subprocess.run([*chk, str(p)], capture_output=True).returncode: return "invalid", 0, ""
        t = time.time()
        r = subprocess.run(["bash", str(HERE / "box.sh"), d if text is not None else "-", str(limit), *control(f)], capture_output=True, text=True, errors="replace", env={**os.environ, "CLONE": str(clone)})
        return r.returncode, round(time.time() - t, 1), (r.stdout[-300:] + "|ERR|" + r.stderr[-300:])
    finally: shutil.rmtree(d, ignore_errors=True)
def main():
    a = argparse.ArgumentParser(); a.add_argument("--clone", required=True); a.add_argument("--only", action="append"); a.add_argument("--rows"); a.add_argument("--functions", action="store_true", help="empty whole functions, for rows with no refusal statement"); a.add_argument("--jobs", type=int, default=4); a.add_argument("--out", required=True); a = a.parse_args()
    files = [x.split(":")[0] for x in a.only] if a.only else Path(a.rows).read_text().split()
    lines = {int(x.split(":")[1]) for x in a.only or [] if ":" in x}
    done = {}
    if Path(a.out).exists(): done = {(d["file"], d["line"], d["n"]): d for d in json.loads(Path(a.out).read_text())}
    res = list(done.values()); ex = cf.ThreadPoolExecutor(a.jobs)
    def base(f):
        if (f, 0, 0) in done: return done[(f, 0, 0)]
        src = Path(a.clone, f).read_text(encoding="utf-8"); c = "//" if f.endswith("mjs") else "#"
        rc, s, tail = run(a.clone, f, src + ("" if src.endswith("\n") else "\n") + f"{c} identity arm\n", 900)
        return dict(file=f, line=0, n=0, fn="", kind="identity", rc=rc, s=s, tail=tail)
    def one(f, i, st, lim):
        rc, s, tail = run(a.clone, f, st[5], lim)
        return dict(file=f, line=st[0], n=i, fn=st[1], kind=st[2], text=st[4], rc=rc, s=s, tail=tail)
    def save(): Path(a.out + ".tmp").write_text(json.dumps(res, indent=0)); os.replace(a.out + ".tmp", a.out)
    jobs = []
    for b in ex.map(base, files):
        f = b["file"]
        if (f, 0, 0) not in done: res.append(b); done[(f, 0, 0)] = b
        if b["rc"] != 0: print(f"SKIP {f}: control is not green unmodified (rc {b['rc']})", flush=True); continue
        al = [(i, st) for i, st in enumerate(RS.fn_sites(Path(a.clone, f).read_text()) if a.functions else RS.sites(str(Path(a.clone, f)))) if not st[3]]; b["sites"] = len(al)
        if b["s"] > SLOW_S and len(al) > SLOW_CAP and not lines: al = [al[j * len(al) // SLOW_CAP] for j in range(SLOW_CAP)]
        for i, st in al:
            if (lines and st[0] not in lines) or (f, st[0], i) in done: continue
            jobs.append((b["s"], f, i, st, max(60, int(b["s"] * 4))))
    save(); jobs.sort(key=lambda j: j[0]); print("jobs", len(jobs), "est_s", round(sum(j[0] for j in jobs) / a.jobs), flush=True)
    n = 0
    for fu in cf.as_completed([ex.submit(one, *j[1:]) for j in jobs]):
        res.append(fu.result()); n += 1
        if n % 20 == 0: save(); print("done", n, flush=True)
    save()
    m = [r for r in res if r["n"] or r["line"]]; surv = [r for r in m if r["rc"] == 0]
    print(f"RESULT refusal_sites={len(m)} count\nRESULT refusals_without_live_control={len(surv)} count\nRESULT rows_with_one={len({r['file'] for r in surv})} count")
    ru = resource.getrusage(resource.RUSAGE_SELF); pc = time.process_time()
    print(f"RESULT thread_factor=1.0 ratio\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={ru.ru_nswap} count")
main()
