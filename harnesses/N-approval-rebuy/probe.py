"""Probe for N-approval-rebuy: tools/policy/budget_raise_gate.py:approval judges
an owner approval only by commit_id == head; it takes no diff, so a head that
differs from the approved one only by a merge of main is refused.
Command: PYTHONPATH=tests/hastub python3 harnesses/N-approval-rebuy/probe.py --repo .
"""
import argparse, os, sys
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="."); a = ap.parse_args()
sys.path.insert(0, os.path.join(os.path.abspath(a.repo), "tools", "policy"))
import budget_raise_gate as g
H0, H1 = "a" * 40, "b" * 40
owner = {"login": g.OWNER_LOGIN, "id": g.OWNER_ID, "type": g.OWNER_TYPE}
rv = [{"id": 1, "user": owner, "state": "APPROVED", "commit_id": H0, "body": "lgtm"}]
same = g.approval(rv, H0)
moved = g.approval(rv, H1)
print("AT-HEAD", same)
print("MOVED  ", moved)
print(f"RESULT approved_at_reviewed_head={int(same[0])} approved_after_diff_identical_move={int(moved[0])}")
