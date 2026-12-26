Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. PRODUCTION group R12-SEAM-actuation-lifecycle (size M).
BASE AND STACK: batch C's trial head holding cycle-lifecycle (69b0f0a4) plus actuation-release-F (15307de9520035025aa92764b0a1b3a810a91974), once the batch seat names that joined head on refs/heads/handoff-wip/r12-batch-c-next. Until then start from refs/heads/handoff/r12-fix-cycle-lifecycle at 69b0f0a4b9fc8551d477d361d73d33ec1c6b091d and read actuation-release-F's diff (refs/heads/handoff/r12-fix-actuation-release-f at 15307de9520035025aa92764b0a1b3a810a91974) before changing a file it touches; merge the joined head when it stands. Say `stacked on <head>` in the body. Do not wait for main. Issue #3796 belongs to this group.
Carry the D12 combination matrix (the supported setups, with a null control). Re-verify every finding at your base; one that does not reproduce is closed with the number.
Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first. No budget is raised without stopping and saying so. Push to refs/heads/handoff/r12-fix-actuation-lifecycle and the body with tools/audit/seat/body_push.sh. Open and edit no pull request. Post DONE with the head40 and end.

## Roster brief
The dhw_disinfection_switch_lost repair is deleted when it clears, and an unreadable duty-switch record warns once. Prework: prework/r12/4464 (no STATUS line) is re-verified before use. 2 issues (0 merged in), 2 finding ids, size M; class tags N-log-flood, N-uncleared-issue. Plan: ADR-R12-008 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md at 7f2d990df5 (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut. Prework branches: prework/r12/4464 (no STATUS line); a READY branch is the fixer's starting point (ADR-R12-020), re-based and re-verified at the R12 baseline; a branch with no STATUS line is read as an unreviewed delta. Plan move of 2026-12-23: #4478 and #4462 are in R12-SEAM-cycle-lifecycle, and this group merges after it.

## Files
["custom_components/heatpump_optimizer/early_cutoff.py", "custom_components/heatpump_optimizer/circulation.py", "custom_components/heatpump_optimizer/coordinator.py", "custom_components/heatpump_optimizer/heat_curve.py", "custom_components/heatpump_optimizer/off_restore.py", "custom_components/heatpump_optimizer/pump_arbiter.py", "tests/features_actuation.py", "custom_components/heatpump_optimizer/arbiter_record.py", "custom_components/heatpump_optimizer/legionella.py", "custom_components/heatpump_optimizer/disinfection.py", "tests/features.py", "custom_components/heatpump_optimizer/duty_switch.py"]

## Carries and other row fields
{
 "issues": [
  3796,
  4464,
  4485
 ],
 "findings": [
  "D1-k1-1",
  "D10-k1-4",
  "D10-k2-2",
  "D1-k2-6"
 ]
}
{
 "stage": "not-started",
 "branch": null,
 "commit": null,
 "last_step": null,
 "next_step": "re-verify each issue at the R12 baseline (REVERIFY.tsv), then fixer after the plan review and the owner's approval",
 "note": "pre-finder draft (plan/r12); not on dev/programme/rosters/ until the round-11 stamp (decision 0016)"
}

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-actuation-lifecycle`