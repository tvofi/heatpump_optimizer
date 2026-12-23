#!/usr/bin/env python3
"""D11.M3 duplication: one mandate stated in two or more policy files, and where the statements differ.

Metric: groups below (found by dup_units.py over 3082 units, each read at both ends) whose every quoted sentence is still in
its file; `divergent` groups are those whose statements give the seat different answers. Key: the quoted text, whitespace collapsed.
Hooks the files of the corpus of tools/policy/policy_lint.mjs --corpus-filter. Perturbation: --point GROUP replaces all but the
first statement by a pointer in memory: both counts fall by 1 for a divergent group.
Run (export root): python3 dev/audit/rounds/round12/D11/s2/divergent_rules.py [--point red-check]
"""
import envtail  # thread pin and the contract's tail lines
import argparse, pathlib, re
O = "dev/governance/roles/orchestrator.md"; F = "dev/governance/roles/fixer.md"; RC = "dev/governance/rules/defect-root-cause.md"
G = {
 "red-check": (True, "what an unanswered red check costs, and which reds owe an answer", [
   (RC, "Only a red on a required check is owed an answer"), (RC, "an unanswered red is the note"),
   (".claude/skills/steward/SKILL.md", "An unanswered one is a blocked verdict"), (O, "**Any red check on the branch is answered in the body**")]),
 "policy-rule-name": (True, "which ruleset carries the code-owner rule", [("CLAUDE.md", "`main-protect-checks`'s code-owner rule requires"),
   ("dev/governance/decisions/0007-after-this-session-owner-approval-per-pull-request.md", "`main-protect`'s code-owner rule requires")]),
 "delivery-row": (True, "whether a per-pull-request row is written", [("dev/governance/rules/delivery-status-tracking.md", "No seat writes a per-PR"),
   ("dev/governance/decisions/0015-the-architects-plan-seam-grouping-and-standing-seats.md", "A Delivery-status row is written per pull request at its merge")]),
 "conflict-by-merge": (False, "a conflict after the handoff", [(F, "is resolved by merge, never a re-cut"), (O, "is resolved by merge, never a re-cut")]),
 "gate-lease-queue": (False, "the lease's queue order", [("dev/governance/rules/gate-scoping.md", "a dead or expired ticket is skipped"), ("tests/README.md", "a dead or expired ticket is skipped")]),
 "file-or-fix": (False, "fix, verify, then file (recorded as deliberate in CLAUDE.md)", [("CLAUDE.md", "An issue is what you write when you cannot act"), (O, "An issue is what you write when you cannot act")]),
}
a = argparse.ArgumentParser(); a.add_argument("--point"); a = a.parse_args(); N = lambda s: re.sub(r"\s+", " ", s); d = k = 0
for g, (div, what, st) in G.items():
    have = [f for f, s in st if N(s) in N(pathlib.Path(f).read_text())]
    if g == a.point: have = have[:1]
    ok = len(set(have)) > 1 and len(have) == len(st); k += ok; d += ok and div
    print("INFO", g, "divergent" if div else "agree", ok, "|", what, "|", sorted(set(have)), "" if ok else [s for f, s in st if f not in have])
print(f"RESULT mandates_in_two_files={k} groups\nRESULT divergent={d} groups")
