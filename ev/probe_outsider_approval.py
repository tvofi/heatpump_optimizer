"""Reviewer's probe (not the finder's): check_reviews at the head tree, stubbed gh/git.
usage: probe_outsider_approval.py <tree>"""
import importlib.util, json, sys
from pathlib import Path
T = Path(sys.argv[1]); H = "a" * 40
s = importlib.util.spec_from_file_location("m", T / "tools/audit/seat/agy_cloud_admin_merge.py")
m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
def go(label, reviews, files=("tools/audit/seat/example.py",)):
    def run(argv, cwd=None, stdin=None):
        c = " ".join(argv)
        if "/reviews" in c: return 0, json.dumps(reviews), ""
        if "/files" in c: return 0, json.dumps([{"filename": f} for f in files]), ""
        return 0, "/CLAUDE.md @tvofi\n", ""
    try:
        r = m.check_reviews("o/r", 1, H, T, run_fn=run); print(f"RESULT {label}=ADMITTED {r['approvals_at_head']}")
    except SystemExit as e: print(f"RESULT {label}=REFUSED ({str(e)[24:110]})")
rv = lambda login, i, assoc, typ="User", st="APPROVED": {"user": {"login": login, "id": i, "type": typ}, "author_association": assoc, "state": st, "commit_id": H}
go("null_no_review", [])
go("null_approver_app", [rv("hpo-approver[bot]", 330097732, "NONE", "Bot")])
go("outsider_association_NONE", [rv("outsider", 2, "NONE")])
go("outsider_first_time_contributor", [rv("outsider", 2, "FIRST_TIME_CONTRIBUTOR")])
go("outsider_only_code_owned_path", [rv("outsider", 2, "NONE")], ("CLAUDE.md",))
