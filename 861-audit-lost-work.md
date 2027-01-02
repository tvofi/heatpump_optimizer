Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Model: opus because deciding whether a rewritten piece replaces a lost one is a judgement no test makes.
Decision: whether any work on these branches goes into merge 2 or to round 13 as a carry, before v12.0.0 is tagged.

# audit-lost-work: which leftover branches hold work that never shipped

Repository tvofi/heatpump_optimizer. Read only; push only your result to probe/pre-t-audit-lost-work (RESULT.md first line `DONE` or `INCOMPLETE`).
Run `git fetch --unshallow --tags origin` first. Compare with main 5f85c2f174 and with the running merges: handoff/r12-brc-engine-fixes, handoff-wip/r12-late-repairs, handoff-wip/r12-cloud-m2-joined*, handoff/r12-safety-s0, handoff/r12-m4-records.

Branches (all under handoff/), with the number of their own added lines found in none of those trees:
r12-carry-learned-survivors 95 (config_flow_steps.py 50, structure.py 38, block_duty.py 7), r12-pr4958-p3-complete 241, r12-pr4958-r4 554, r12-owner-disinfection-cycle-ready 1023, r12-owner-emitter-p3-r1 2580, r12-batch-t-r5-pinned 707, r12-batch-v-strings 641, r12-batch-v-docs-r3 524, r12-batch-s 158, fix-r12-pr4953-r3 1857, r12-pr4965-r4 45, r12-batch-4782 187, r12-simplify-p09-shortfall 20.

For each branch: read its commit messages and the missing hunks, and say for each separate piece of work one of: SHIPPED (name main's commit or the function that does it now), REPLACED (name what replaced it and why that is enough), LOST (nothing on main or in the running merges does it). A line that only moved or was reworded is SHIPPED. For a LOST piece give: what it does, the files, the group or pull request it belonged to, whether it is product code, test or text, and whether it still applies cleanly to main (`git cherry-pick -n` in a scratch worktree). Start with r12-carry-learned-survivors, then r12-pr4958-*.

Report: one table (branch, piece, verdict, evidence), then the LOST pieces in full. No attribution lines, no machine names or home paths in anything pushed. Push an interim result every 20 minutes. End after 90 minutes at most.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `audit-lost-work`