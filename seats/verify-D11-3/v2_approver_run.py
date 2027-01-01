"""V2/V3 (own), D11-s7-05 consequence. Run from $HOME/audit-r13-D11-s7:  python3 v2_approver_run.py
Metric: (copy, fault) cells in which the pushed head ends with no check run at all: the inline approve step is executed from tests.yml against a stub
API that answers as GitHub does (wrong path/verb 404, app JWT over 10 min refused, status and per_page honoured), then the job's own fallback
step's `if:` is evaluated. 'covered' = the step approved the CI run at the pushed SHA, or the fallback dispatches ci.yml.
Null: the unedited step approves it and the fallback stays off.
"""
import os, pathlib, subprocess, tempfile, yaml
W = yaml.safe_load(pathlib.Path(".github/workflows/tests.yml").read_text())["jobs"]; B = pathlib.Path(tempfile.mkdtemp(prefix="v2ap-"))
F = {"none": None, "finder approve URL": ('/approve"', '/aprove"'), "finder exp 5400": ("now + 540", "now + 5400"), "finder status": ("status=action_required", "status=completed"),
 "finder per_page": ("per_page=100", "per_page=1"), "finder runs URL": ("/actions/runs?branch", "/action/runs?branch"), "own sha test": ('if r["head_sha"] == sys', 'if r["head_sha"] != sys'),
 "own verb": ('curl -fsS -X POST -H @"$tok_h"', 'curl -fsS -X PUT -H @"$tok_h"'), "own alg": ("RS256", "HS256"), "own iat": ("now - 60", "now + 60")}
b = B/"bin"; b.mkdir(); (b/"sleep").write_text("#!/bin/bash\n"); (b/"curl").write_text('''#!/usr/bin/env python3
import sys, json, re, base64, time, os
a = sys.argv[1:]; url = next(x for x in a if x.startswith("https")); verb = a[a.index("-X")+1] if "-X" in a else "GET"; hdr = open(next(x for x in a if x.startswith("@"))[1:]).read().split()[-1]
def no(): sys.exit(22)
if "/app/" in url or url.endswith("/installation"):
    h, p, _ = hdr.split("."); d = lambda s: json.loads(base64.urlsafe_b64decode(s + "=" * (-len(s) % 4)))
    if d(h)["alg"] != "RS256" or d(p)["exp"] - time.time() > 600 or d(p)["iat"] > time.time() + 30: no()
    print(json.dumps({"id": 7, "token": "t"})); sys.exit()
if url.endswith("/installation/token"): sys.exit()
m = re.search(r"/repos/o/r/actions/runs/(\\d+)/approve$", url)
if m:
    if verb != "POST": no()
    open(os.environ["LOG"], "a").write(m[1] + "\\n"); sys.exit()
if "/repos/o/r/actions/runs?" not in url: no()
done = open(os.environ["LOG"]).read().split(); q = dict(x.split("=") for x in url.split("?")[1].split("&"))
held = [{"id": i, "name": n, "head_sha": s} for i, n, s in ((11, "Other", "a"*40), (12, "CI", "a"*40)) if str(i) not in done]
print(json.dumps({"workflow_runs": (held if q["status"] == "action_required" else [{"id": 9, "name": "CI", "head_sha": "b"*40}])[:int(q["per_page"])]}))
'''); [os.chmod(x, 0o755) for x in b.iterdir()]
pem = subprocess.run(["openssl", "genrsa", "2048"], capture_output=True, text=True).stdout; bare = 0; n = 0
for job in ("closures-autofix", "claims-autofix", "mutation-autofix"):
    st = W[job]["steps"]; ap = next(s for s in st if str(s.get("name", "")).startswith("Approve the runs")); fb = next(s for s in st if "Dispatch the umbrella" in str(s.get("name", "")))
    for name, f in F.items():
        t = ap["run"] if not f else ap["run"].replace(*f); assert not f or t != ap["run"]; rt = B/f"{job}{name}".replace(" ", "_"); rt.mkdir(); [(rt/x).write_text("") for x in ("o", "s", "l")]
        p = subprocess.run(["bash", "-e", "-c", t], env=dict(os.environ, PATH=f"{b}:{os.environ['PATH']}", RUNNER_TEMP=str(rt), GITHUB_OUTPUT=str(rt/"o"), GITHUB_STEP_SUMMARY=str(rt/"s"), LOG=str(rt/"l"), REPO="o/r", HEAD_REF="x", PUSH_SHA="a"*40, RUNS_PEM=pem, RUNS_APPID="1"), capture_output=True, text=True)
        ah = "approved_head=true" in (rt/"o").read_text(); ci = "12" in (rt/"l").read_text().split(); disp = eval(fb["if"].replace("!cancelled()", "True").replace("steps.push.outputs.token_push", "'true'").replace("steps.approve.outputs.approved_head", repr("true" if ah else "")).replace("&&", "and").replace("${{", "").replace("}}", ""))
        cov = ci or disp; n += f is not None; bare += not cov; print(f"{job:17} {name:20} step_rc={p.returncode} ci_run_approved={ci} fallback_dispatches={disp} -> {'covered' if cov else 'BARE'}")
print("fallback if:", fb["if"]); print(f"RESULT uncovered_cells={bare} of {n} count\nRESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}")
