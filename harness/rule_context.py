#!/usr/bin/env python3
"""Verifier D11-late, s2-04/06/07: print each cited statement with its surrounding text at a ref, so the divergence is read, not flagged.
Run: python3 rule_context.py --repo R --ref SHA"""
import argparse, re, subprocess
p = argparse.ArgumentParser(); [p.add_argument(x, required=True) for x in ("--repo", "--ref")]; a = p.parse_args()
D = "dev/governance/"
Q = [(D+"rules/defect-root-cause.md", "Only a red on a required"), (D+"rules/defect-root-cause.md", "an unanswered red is the"), (".claude/skills/steward/SKILL.md", "An unanswered one is a"), (D+"roles/orchestrator.md", "Any red check on the branch"), (D+"roles/fix-review.md", "root-cause-unanswered"),
 ("CLAUDE.md", "main-protect-checks"), (D+"decisions/0007-after-this-session-owner-approval-per-pull-request.md", "main-protect"),
 (D+"rules/delivery-status-tracking.md", "No seat writes a per-PR"), (D+"decisions/0015-the-architects-plan-seam-grouping-and-standing-seats.md", "A Delivery-status row is written"),
 (D+"decisions/0018-objective-function.md", "Status: "), ("dev/programme/HANDOVER.md", "`CADENCE`"), ("dev/programme/HANDOVER.md", "~/hpo-orch"), ("dev/programme/HANDOVER.md", "R10-RCA-SETPOINT-LATCH-DEADLOCK"),
 ("dev/programme/RULINGS.md", "The raise is ok, but"), ("dev/programme/RULINGS.md", "prototype local fixes"), ("dev/programme/RULINGS.md", "This file should be excluded")]
for f, s in Q:
    t = subprocess.run(["git", "-C", a.repo, "show", f"{a.ref}:{f}"], capture_output=True, text=True).stdout
    n = re.sub(r"\s+", " ", t); i = n.find(s); print(f"[{f.split('/')[-1][:30]}] n={n.count(s)}", "..." + n[max(0, i-260):i+330] if i >= 0 else "ABSENT")
print("RULINGS header:", re.sub(r"\s+", " ", subprocess.run(["git", "-C", a.repo, "show", f"{a.ref}:dev/programme/RULINGS.md"], capture_output=True, text=True).stdout)[:900])
