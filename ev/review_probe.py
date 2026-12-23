"""Reviewer's probe: which owner-account approvals two readers accept, in <tree>.
A = agy_cloud_admin_merge.check_reviews on a code-owned path; B = budget_raise_gate.approval."""
import datetime, importlib.util, json, sys
from pathlib import Path
tree = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(tree / "tests"))
def load(n, p):
    s = importlib.util.spec_from_file_location(n, tree / p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
a, g = load("agy", "tools/audit/seat/agy_cloud_admin_merge.py"), load("brg", "tools/policy/budget_raise_gate.py")
H, OLD = "a" * 40, "e" * 40
own = {"login": "tvofi", "id": 70032254, "type": "User"}
U = "https://api.github.com/repos/tvofi/heatpump_optimizer/issues/3394"
def m(cid, scope="all", until="2027-01-15T06:14Z", extra=""):
    t = "2026-12-16T06:14:04Z"
    return {"id": cid, "user": own, "issue_url": U, "created_at": t, "updated_at": t,
            "body": f"MANDATE: agents may approve as tvofi, scope {scope}, from 2026-12-16T06:14Z until {until}{extra}"}
M = {9000001: m(9000001), 9000002: m(9000002, until="2026-12-20T00:00Z"), 9000003: m(9000003, scope="code-owned"),
     9000004: m(9000004, scope="budget-raise"), 9000005: m(9000005), 9000006: m(9000006, extra="\nPosted by the round-11 orchestrator.")}
T = list(M.values()) + [{"id": 1, "user": own, "body": "revoked: mandate 9000005"}]
def rv(cid, commit=H, state="APPROVED"):
    return {"id": 7, "user": own, "state": state, "commit_id": commit, "submitted_at": "2026-12-23T17:00:00Z",
            "body": f"Approved by a seat under mandate {cid}." if cid else "ok"}
cases = {"null_owner_plain": [rv(None)], "null_mandate_all": [rv(9000001)], "expired": [rv(9000002)],
         "scope_code_owned": [rv(9000003)], "scope_budget_raise": [rv(9000004)], "revoked": [rv(9000005)],
         "agent_posted_grant": [rv(9000006)], "no_such_mandate": [rv(9999999)], "agent_no_citation": [{**rv(1), "body": "Approved by a seat."}],
         "head_moved_after_approval": [rv(9000001, OLD)], "owner_head_moved": [rv(None, OLD)],
         "owner_changes_then_mandated": [rv(None, state="CHANGES_REQUESTED"), rv(9000001)]}
for n, rs in cases.items():
    def run(argv, cwd=None, stdin=None):
        c = " ".join(argv)
        if "/reviews" in c: return 0, json.dumps(rs), ""
        if "/files" in c: return 0, json.dumps([{"filename": "CLAUDE.md"}]), ""
        if "/issues/comments/" in c:
            cid = int(c.split("/issues/comments/")[1].split()[0].split("?")[0])
            return (0, json.dumps(M[cid]), "") if cid in M else (1, "", "404")
        if "/comments" in c: return 0, json.dumps(T), ""
        return 0, "/CLAUDE.md @tvofi\n", ""
    if hasattr(a, "check_reviews"):
        try: a.check_reviews("tvofi/heatpump_optimizer", 1, H, tree, run_fn=run); A = "ADMITTED"
        except SystemExit as e: A = "REFUSED"
    else: A = "NO-CHECK"
    ok, why = g.approval(rs, H, lambda cid: (M.get(cid), T))
    print(f"{n}: admin_merge={A} raise_gate={'ADMITTED' if ok else 'REFUSED'} | {why[:170]}")
