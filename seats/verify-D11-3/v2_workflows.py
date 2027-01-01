"""V2 (own) harness for D11-s7-01, -03, -04, -05. Run from $HOME/audit-r13-D11-s7:  python3 v2_workflows.py {nightly|record|union}
nightly (01): metric = lanes whose inputs moved and that have not run by the end of night N, under real crash kinds, over three nights:
   night 1 decide crashes; night 2 same sha; night 3 a later sha. Step texts come from nightly.yml, run with GitHub's default `bash -e`.
record (04): metric = 1 when the disposition step is continue-on-error and the report text it writes on a failed step says the job fails.
union (03, 05): metric = detectors whose exit status or FAIL rows differ from the null tree's. Tree `jobs`: the six required jobs' run steps are
   `true` and their action steps gone. Tree `copies`: my own four faults (not the finder's) in all four inline approver copies at once.
   Each detector runs in a clone of its own, JOBS (4) at a time; null = the same detectors on an unedited clone.
"""
import glob, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
import yaml
SRC = pathlib.Path.cwd(); B = pathlib.Path(tempfile.mkdtemp(prefix="v2wf-")); WF = ".github/workflows/"
ENV = dict(os.environ, PYTHONPATH="tests/hastub", GITHUB_TOKEN="", GH_TOKEN="", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
def clone(n):
    t = B/n; subprocess.run(["git", "clone", "-q", "--shared", str(SRC), str(t)], check=True, stderr=subprocess.DEVNULL)
    subprocess.run(["git", "remote", "set-url", "origin", "https://github.com/tvofi/heatpump_optimizer"], cwd=t); return t
def step(wf, job, name):
    return next(s for s in yaml.safe_load((SRC/WF/wf).read_text())["jobs"][job]["steps"] if s.get("name") == name)
def nightly():
    LANES = ["mutation-nightly", "mutation-ledger", "slow", "setup-outcomes", "nightly-ha"]; OUTK = dict(zip(LANES, ["mutation_nightly", "mutation_ledger", "slow", "setup_outcomes", "ha"]))
    dec = step("nightly.yml", "nightly-gate", "Decide the lanes")["run"]; rec = step("nightly.yml", "nightly-gate-record", "Record the lanes this run proved green")["run"]
    ver = sys.argv[2:] and sys.argv[2] or ""
    for kind in ("sigkill", "bad closures.json in the tree", "none"):
        t = clone("n" + kind[:3]); rt = t.parent/(t.name + "-rt"); (rt/"nightly-gate").mkdir(parents=True)
        g = lambda *a: subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x", *a], cwd=t, capture_output=True, text=True).stdout.strip()
        old = g("rev-parse", "HEAD")
        for f in ("custom_components/heatpump_optimizer/optimizer.py", "tests/entities.py", "tests/mutation.py", "tests/setup_outcomes.py", "tests/nightly_ha.py"):
            if (t/f).exists(): (t/f).write_text((t/f).read_text() + "\n# moved\n")
        keep = (t/"tests/closures.json").read_text()
        if kind.startswith("bad"): (t/"tests/closures.json").write_text("{")
        g("commit", "-qam", "move"); sha1 = g("rev-parse", "HEAD"); out_rows = []
        arms = ["stable", "floor"]
        lanes = LANES[:4] + [f"nightly-ha ({a})" for a in arms]
        import importlib.util as iu
        sp = iu.spec_from_file_location("ng", t/"tools/ci/nightly_gate.py"); ng = iu.module_from_spec(sp); sys.modules["ng"] = ng; sp.loader.exec_module(ng)
        (rt/"nightly-gate/record.json").write_text(json.dumps({"sha": old, "ha": "2026.12.1", "lanes": {l: {"sha": old, "run": "1"} for l in ng.LANES}}))
        for night in (1, 2, 3):
            if night == 3:
                (t/"tests/closures.json").write_text(keep); (t/"README.md").write_text((t/"README.md").read_text() + "\nx\n"); g("commit", "-qam", "later")
            sha = g("rev-parse", "HEAD"); go = rt/"out"; go.write_text(""); sm = rt/"sum"; sm.write_text("")
            e = dict(ENV, RUNNER_TEMP=str(rt), GITHUB_OUTPUT=str(go), GITHUB_STEP_SUMMARY=str(sm), GITHUB_SHA=sha, HA_VERSION="2026.12.1", FORCED="false", GITHUB_RUN_ID=str(100+night))
            bind = rt/"bin"; bind.mkdir(exist_ok=True); sh = bind/"python3"
            if kind == "sigkill" and night == 1: sh.write_text("#!/bin/bash\nkill -9 $$\n"); sh.chmod(0o755); e["PATH"] = f"{bind}:{e['PATH']}"
            elif sh.exists(): sh.unlink()
            p = subprocess.run(["bash", "-e", "-c", dec], cwd=t, env=e, capture_output=True, text=True); e["PATH"] = ENV["PATH"]
            o = dict(l.split("=", 1) for l in go.read_text().splitlines() if "=" in l); ran = [l for l in LANES if o.get(OUTK[l]) == "true"]
            r = {"nightly-gate": "success" if p.returncode == 0 else "failure", **{l: "success" if l in ran else "skipped" for l in LANES}}
            r["mutation-ledger-plan"] = r["mutation-ledger-push"] = r["mutation-ledger"]
            wrote = False
            shutil.rmtree(rt/"nightly-gate-new", ignore_errors=True)
            q = subprocess.run(["bash", "-e", "-c", rec], cwd=t, env=dict(e, NEEDS=json.dumps({k: {"result": v} for k, v in r.items()}), HA_IMAGES=o.get("ha_images", "")), capture_output=True, text=True)
            f = rt/"nightly-gate-new/record.json"
            if f.exists(): shutil.copy(f, rt/"nightly-gate/record.json"); wrote = True
            out_rows.append(f"night{night}: gate={r['nightly-gate']} lanes_run={len(ran)} of {len(LANES)} unchanged={'UNCHANGED' in p.stdout} record_written={wrote}")
        print(f"01 crash={kind!r}: " + " | ".join(out_rows), flush=True)
def record():
    js = yaml.safe_load((SRC/WF/"governance.yml").read_text())["jobs"]["record"]["steps"]; ref = next(s for s in js if s.get("id") == "refusal"); rp = next(s for s in js if s.get("name", "").startswith("Report the refusal"))
    for oc in ("failure", "success"):
        (B/"s").write_text(""); (B/"record.txt").write_text("x\n")
        subprocess.run(["bash", "-e", "-c", rp["run"]], env=dict(ENV, RUNNER_TEMP=str(B), GITHUB_STEP_SUMMARY=str(B/"s"), REFUSAL_OUTCOME=oc), capture_output=True)
        s = (B/"s").read_text(); print(f"04 refusal={oc}: coe={ref.get('continue-on-error')} says_fails={'REFUSED fails this job' in s} headline={s.splitlines()[0]!r}")
    print(f"RESULT false_red_claims={int(ref.get('continue-on-error') is True and 'REFUSED fails this job' in s)} count")
JOBS6 = [("arch-score.yml", "arch-score"), ("hassfest.yml", "hassfest"), ("tests.yml", "browser"), ("tests.yml", "briefs"), ("tests.yml", "typing"), ("validate.yml", "validate-hacs")]
CHK = {"arch-score": "Score the change, and refuse an unexplained rise", "hassfest": "Run Hassfest", "browser": "Run the layout lane", "briefs": "Lint every wave roster's citations",
 "typing": "Run the ruler and ratchet its three numbers", "validate-hacs": "HACS validation"}
def empty_job(t, wf, job):
    if sys.argv[2:] == ["tests"]:   # the check step alone, checkout and light-decision steps kept
        f = t/WF/wf; ls = f.read_text().split("\n"); a = next(i for i, l in enumerate(ls) if l.strip() == f"- name: {CHK[job]}")
        b = next((i for i in range(a+1, len(ls)) if re.match(r"      - |  [\w-]+:|      #", ls[i])), len(ls)); f.write_text("\n".join(ls[:a+1] + [l for l in ls[a+1:b] if l.startswith("        if: ")] + ["        run: 'true'", ""] + ls[b:])); yaml.safe_load(f.read_text()); return
    f = t/WF/wf; ls = f.read_text().split("\n"); a = ls.index(f"  {job}:"); b = next((i for i in range(a+1, len(ls)) if re.match(r"  [\w-]+:", ls[i])), len(ls))
    s = next(i for i in range(a, b) if ls[i] == "    steps:"); f.write_text("\n".join(ls[:s+1] + ["      - run: 'true'", ""] + ls[b:])); yaml.safe_load(f.read_text())
FA = [('if r["head_sha"] == sys.argv[1]', 'if r["head_sha"] != sys.argv[1]'), ('curl -fsS -X POST -H @"$tok_h"', 'curl -fsS -X PUT -H @"$tok_h"'), ('"alg":"RS256"', '"alg":"HS256"'), ('$((now - 60))', '$((now + 60))')]
def copies(t):
    n = 0
    for wf, cnt in (("tests.yml", 3), ("merge-main.yml", 1)):
        f = t/WF/wf; s = f.read_text()
        for a, b in FA: k = s.count(a); n += k; s = s.replace(a, b); print(f"   planted {k} of {cnt} {a[:40]!r} in {wf}")
        f.write_text(s)
def union():
    dets = [["node", "tools/policy/policy_lint.mjs"], ["node", "tools/policy/field_coverage.mjs"], ["python3", "-I", "tools/policy/agreement_py.py", "--run"]]
    skip = {"features.py", "stress.py", "rolling.py", "backtest.py", "optimality.py", "golden.py", "env_drift.py", "mutation.py", "run.py", "closure.py"}
    dets += [["python3", str(f.relative_to(SRC))] for f in sorted((SRC/"tests").glob("*.py")) if f.name not in skip and "workflows" in f.read_text() and "__main__" not in f.read_text()]
    dets += [["python3", "-I", str(f.relative_to(SRC)), "--self-test"] for d in ("tools/ci", "tools/pr", "tools/audit/seat") for f in sorted((SRC/d).glob("*.py")) if "workflows" in f.read_text() and "--self-test" in f.read_text()]
    if sys.argv[2:] == ["tests"]:   # the light test scripts the __main__ filter above leaves out; entities.py is s7_entities.py, arch_score.py is v2_archscore_pin.py
        dets = [["python3", "tests/" + n] for n in ("ci_ratchet.py", "doc_claims.py", "lane_skip.py")]
    print("detectors:", " ; ".join(" ".join(d) for d in dets), flush=True); res = {}
    def one(x):
        tree, i = x; d = dets[i]; t = clone(f"{tree}{i}")
        if tree == "jobs": [empty_job(t, *j) for j in JOBS6]
        if tree == "copies": copies(t)
        if tree != "null": subprocess.run("git -c user.name=x -c user.email=x@x commit -qam edit", shell=True, cwd=t)
        s = time.time()
        try: p = subprocess.run(d, cwd=t, env=ENV, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=3000); rc, o = p.returncode, p.stdout + p.stderr
        except subprocess.TimeoutExpired: rc, o = "timeout", ""
        res[x] = (rc, {re.sub(r"\d+(\.\d+)?s\b", "", l).strip()[:230] for l in o.splitlines() if re.match(r"\s*(FAIL|not ok|ERROR|DIVERGENT|BLIND|DEAD|REFUSED)", l)}); shutil.rmtree(t)
        print(f"   {tree} {' '.join(d)} rc={rc} {time.time()-s:.0f}s", flush=True)
    order = sorted(((tr, i) for i in range(len(dets)) for tr in ("null", "jobs", "copies")), key=lambda x: "entities" not in " ".join(dets[x[1]]))
    with ThreadPoolExecutor(int(os.environ.get("JOBS", 4))) as ex: list(ex.map(one, order))
    for tree in ("jobs", "copies"):
        red = [(i, res[tree, i][0], sorted(res[tree, i][1] - res["null", i][1])) for i in range(len(dets)) if res[tree, i][0] != res["null", i][0] or res[tree, i][1] - res["null", i][1]]
        for i, rc, rows in red: print(f"NOTICED {tree} by {' '.join(dets[i])} rc {res['null', i][0]}->{rc}"); [print("      +", r) for r in rows[:12]]
        print(f"RESULT {tree}_detectors_noticing={len(red)} of {len(dets)} count")
{"nightly": nightly, "record": record, "union": union}[sys.argv[1]](); shutil.rmtree(B)
print(f"RESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}")
