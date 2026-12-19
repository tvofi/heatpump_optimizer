"""Harness: agy_cloud_admin_merge.run_admin_merge with a stubbed gh/git (nothing leaves the box).
Arms: receipt Status PASS/FAIL/WIP x a GitHub rollup carrying a red required check named in the receipt.
RESULT <arm> ruleset_disabled=<n> merges=<n>  (key: the stub's count of `gh api -X PUT ... disabled` and `gh pr merge` calls)."""
import importlib.util, json, sys, tempfile, io, contextlib
from pathlib import Path
spec = importlib.util.spec_from_file_location("acam", "tools/audit/seat/agy_cloud_admin_merge.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
head = "a" * 40
def runner_for(receipt_status, rollup, state="OPEN", live_head=head):
    rs = {"id": 1, "name": "main-protect-checks", "target": "branch", "enforcement": "active", "conditions": {}, "rules": [], "bypass_actors": []}
    c = {"disabled": 0, "merge": 0}
    def run(argv, cwd=None, stdin=None):
        if argv[:3] == ["gh", "pr", "view"]:
            return 0, json.dumps({"number": 7, "title": "t", "body": "", "headRefOid": live_head, "state": state, "isDraft": False,
                                  "mergeStateStatus": "BLOCKED", "statusCheckRollup": rollup}), ""
        if "ls-remote" in argv: return 0, "b" * 40 + "\tref\n", ""
        if "fetch" in argv: return 0, "", ""
        if "show" in argv and any(":VERDICT.md" in a for a in argv): return 0, f"Fix review: merge {head}\n", ""
        if "show" in argv and any(":CI-RECEIPT.md" in a for a in argv):
            return 0, f"PR: #7\nHead: {head}\nStatus: {receipt_status}\nChecks: pr-contract\n", ""
        if any("preflight.sh" in a for a in argv): return 0, "  clean\n", ""
        if argv[:4] == ["gh", "api", "-X", "PUT"]:
            e = json.loads(stdin)["enforcement"]; c["disabled"] += e == "disabled"; rs["enforcement"] = e; return 0, json.dumps(rs), ""
        if argv[:2] == ["gh", "api"]: return 0, json.dumps(rs), ""
        if argv[:3] == ["gh", "pr", "merge"]: c["merge"] += 1; return 0, "merged", ""
        if any("postmerge.py" in a for a in argv): return 0, "", ""
        return 1, "", "unexpected"
    return run, c
red = [{"name": "pr-contract", "status": "COMPLETED", "conclusion": "FAILURE"}]
with tempfile.TemporaryDirectory() as td:
    for arm, kw in (("receipt PASS, required check pr-contract FAILURE on GitHub", dict(receipt_status="PASS", rollup=red)),
                    ("receipt Status FAIL", dict(receipt_status="FAIL", rollup=[])),
                    ("PR state CLOSED", dict(receipt_status="PASS", rollup=[], state="CLOSED")),
                    ("live head differs from --head", dict(receipt_status="PASS", rollup=[], live_head="d" * 40))):
        run, c = runner_for(**kw)
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                M.run_admin_merge("o/r", 7, head, 1, [], Path(td), Path(td), run_fn=run)
            out = "returned"
        except SystemExit as e:
            out = str(e)[:70]
        print(f"RESULT {arm}: ruleset_disabled={c['disabled']} merges={c['merge']} ({out})")
