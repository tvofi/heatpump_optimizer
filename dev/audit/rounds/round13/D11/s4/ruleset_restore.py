#!/usr/bin/env python3
"""D11-s4 M4: what agy_cloud_admin_merge.py reports when it leaves main's ruleset disabled.

Metric: runs of `main()` that end with the (stubbed) ruleset's enforcement not `active`
while the process status is 0 and stdout says `restored to active`, of 2 failing arms
(the restore PUT answers an error; the restore PUT answers 0 but does not take).
No network: `run_fn` of tools/audit/seat/agy_cloud_admin_merge.py:run_admin_merge is a stub; the four
pre-condition readers are patched to pass, because the claim is about steps 6 and 7.
Run from the repository root (PYTHONPATH=tests/hastub): python3 dev/audit/rounds/round13/D11/s4/ruleset_restore.py
Expected (exact): silent_unprotected=2, null=0, perturbed=0, sigterm_left_disabled=1.  Baseline 9b111749abb5; 4-core cloud box.
Perturbation: a copy that raises SystemExit when the restore or its verification fails -> 2 goes to 0.
"""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import contextlib, functools, importlib.util, io, json, pathlib, signal, subprocess, sys, tempfile
from unittest import mock
T = pathlib.Path("tools/audit/seat/agy_cloud_admin_merge.py").resolve(); HEAD = "a" * 40
def load(path):
    sys.path.insert(0, str(T.parent)); s = importlib.util.spec_from_file_location("aam_" + path.stem.strip("."), path)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def drive(mod, arm, statefile=None):
    rs = {"id": 1, "name": "main-protect-checks", "target": "branch", "enforcement": "active", "conditions": {}, "rules": [], "bypass_actors": []}
    def run_fn(argv, cwd=None, stdin=None):
        if argv[:3] == ["gh", "pr", "view"]:
            return 0, json.dumps(dict(number=1, title="Fix x", body="", headRefOid=HEAD, state="OPEN", isDraft=False, mergeStateStatus="CLEAN")), ""
        if any("preflight.sh" in a for a in argv): return 0, "  clean    no refusal\n", ""
        if "PUT" in argv:
            want = json.loads(stdin)["enforcement"]
            if want == "active" and arm == "put_fails": return 1, "", "HTTP 502"
            if not (want == "active" and arm == "put_no_effect"): rs["enforcement"] = want
            if statefile: pathlib.Path(statefile).write_text(rs["enforcement"])
            return 0, json.dumps(rs), ""
        if argv[:2] == ["gh", "api"]: return 0, json.dumps(rs), ""
        if argv[:3] == ["gh", "pr", "merge"] and arm == "sigterm": os.kill(os.getpid(), signal.SIGTERM)
        return 0, "", ""
    verdict = dict(ci_source="ciproxy", receipt_ref="r", receipt_head=HEAD, carried_from=None)
    out, err = io.StringIO(), io.StringIO()
    with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
         mock.patch.multiple(mod, fetch_main=lambda *a, **k: None, verify_verdict=lambda *a, **k: HEAD,
             classify_ciproxy_merge=lambda *a, **k: verdict, require_state_dir=lambda p: pathlib.Path(t), resolve_repo_dir=lambda a, b: pathlib.Path(t),
             check_reviews=lambda *a, **k: dict(approvals_at_head=["x"], owner_approval=True, code_owned=[]),
             run_admin_merge=functools.partial(mod.run_admin_merge, run_fn=run_fn)), \
         mock.patch.object(sys, "argv", ["x", "--pr", "1", "--head", HEAD]):
        try: rc = mod.main()
        except SystemExit as e: rc = e.code if isinstance(e.code, int) else 1
    said = f"restored to active" in out.getvalue()
    return rc, rs["enforcement"], said, err.getvalue().strip().split("\n")[0][:90]
if len(sys.argv) > 1: drive(load(T), "sigterm", sys.argv[1]); sys.exit(0)
def count(mod, label):
    n = 0
    for arm in ("put_fails", "put_no_effect"):
        rc, enf, said, err = drive(mod, arm); print(label, arm, "exit", rc, "enforcement", enf, "says-restored", said, "|", err)
        n += rc == 0 and enf != "active" and said
    return n
M = load(T); rc, enf, said, _ = drive(M, "none"); print("null exit", rc, enf, said); null = int(rc == 0 and enf != "active")
n = count(M, "shipped")
src = T.read_text(); old = "    if merge_err is not None:\n"; assert src.count(old) == 1
c = T.with_name(".d11s4_aam.py")
try:
    c.write_text(src.replace(old, '    if orig_enforcement != "disabled" and (rc_res != 0 or rc_chk != 0 or json.loads(chk_raw).get("enforcement") != orig_enforcement):\n        raise SystemExit("RULESET NOT RESTORED")\n' + old))
    p = count(load(c), "perturbed")
finally: c.unlink(missing_ok=True)
with tempfile.TemporaryDirectory() as t:
    f = os.path.join(t, "s"); k = subprocess.run([sys.executable, __file__, f]); left = open(f).read(); print("sigterm during the merge call: status", k.returncode, "enforcement", left)
print(f"RESULT silent_unprotected={n} count\nRESULT null={null} count\nRESULT perturbed={p} count\nRESULT sigterm_left_disabled={int(left == 'disabled')} count")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
