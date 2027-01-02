Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Model: opus because deciding whether a rewritten piece replaces a lost one is a judgement no test makes.
Decision: whether any work on these older branches goes into merge 2 or to round 13 as a carry, before v12.0.0 is tagged.

# audit-lost-work-b: which older handoff branches hold work that never shipped

Repository tvofi/heatpump_optimizer. Read only; push only your result to probe/pre-t-audit-lost-work-b (RESULT.md first line `DONE` or `INCOMPLETE`).
Run `git fetch --unshallow --tags origin` first. Compare with main 5f85c2f174 and with the running merges: handoff/r12-brc-engine-fixes, handoff-wip/r12-late-repairs, handoff-wip/r12-cloud-m2-joined*, handoff/r12-safety-s0, handoff/r12-m4-records.
A sister job, audit-lost-work, covers 13 other branches; do not repeat them.

Start with handoff/r12-nightly-survivors-20261227: it says it kills and pins 3 nightly mutation survivors (07b78c43, ece1b506, 11527...). Two of them are still reported without a kill on main:
- repairs.py ScenarioExternalOfferRepairFlow._apply_connect CMP_BOUND ece1b506
- sysid.py _declared_night_halfwidth CLAMP_DROP 1152705b
and six more are reported too: dhw_planner.py DhwPlanner._repair_dhw_floor CMP_BOUND ac2aab74; fabric_learning.py fold_joint_heat_loss_and_gains CLAMP_DROP 45ad55d7; sysid.py _slab_drift_bias_halfwidth CLAMP_DROP c3677ae5, CMP_BOUND c3677ae5, GUARD_OFF a6c27bbb, GUARD_OFF de90014a.
Say for each of the eight whether main today has a test that kills it (run tests/mutation_table.py on those sites, or tools/audit/seat/mutant_run.py), and whether the branch's test cures it on main.

Then, for each branch below: list its own added lines (three-dot against main, without tests/mutation_ledger/, tests/golden/, tests/closures*, dev/audit/rounds/) that are on none of the trees above, read those hunks with the commit messages, and say per piece of work SHIPPED (name the commit or function), REPLACED (by what, and why that is enough) or LOST. For a LOST piece give: what it does, files, the group or pull request, product code, test or text, and whether it applies cleanly to main.

Branches:
handoff-body/r11-hotfix-nightly-2survivors-r2
handoff-body/r12-record-rulings
handoff/fix-r12-owner-setup-tests-p2
handoff/r12-batch-w-prep-r2
handoff/r12-fix-4880-stack
handoff/r12-fix-cycle-mean-draw-r2
handoff/r12-fix-m5-card-split-p4
handoff/r12-merge-4809
handoff/r12-move-m8
handoff/r12-one-engine-p2
handoff/r12-owner-card-modules
handoff/r12-owner-disinfection-cycle
handoff/r12-owner-power-switch-on-stop
handoff/r12-scopes-resplit-r2
handoff/r12-text-tests-readme
handoff-body/r12-batch-tools3
handoff/design-r12-owner-assistant-guide-figures
handoff/fix/r12-policy-ui-screenshot-review
handoff/r12-batch-w-records
handoff/r12-fix-actuation-feedback
handoff/r12-fix-m5-card-split-p2
handoff/r12-fix-nzone-schema-r2
handoff/r12-merge4-4908
handoff/r12-one-engine-p3
handoff/r12-owner-circulation-planning-p1-r2
handoff/r12-owner-emitter-p3
handoff/r12-owner-slow-device-fallback
handoff/r12-simplify-p09
handoff-body/r12-finder-cut-r2
handoff/fix-r12-owner-disinfection-cycle-r8
handoff/r12-batch-q-ag-r5-pins
handoff/r12-fix-4854-rebuild
handoff/r12-fix-cycle-mean-draw
handoff/r12-fix-m5-card-split-p3
handoff/r12-l1-partb
handoff/r12-move-m6-solve-frame
handoff/r12-nzone-card-docs
handoff/r12-owner-assistant-guide-p0
handoff/r12-owner-circulation-planning-p1-r3
handoff/r12-owner-night-minimum
handoff/r12-rulings-2
handoff/r12-simplify-p14

Report: one table (branch, piece, verdict, evidence), then the LOST pieces in full. No attribution lines, no machine names or home paths in anything pushed. Push an interim result every 20 minutes. End after 100 minutes at most.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `audit-lost-work-b`