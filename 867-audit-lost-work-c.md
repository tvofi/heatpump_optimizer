Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Model: opus because deciding whether a rewritten piece replaces a lost one is a judgement no test makes.
Decision: whether any work on these six older branches goes into merge 2 or to round 13 as a carry, before v12.0.0 is tagged.

# audit-lost-work-c: which of six older handoff branches hold work that never shipped

Repository tvofi/heatpump_optimizer. Read only; push only your result to probe/pre-t-audit-lost-work-c (RESULT.md first line `DONE` or `INCOMPLETE`).
Run `git fetch --unshallow --tags origin` first. Compare with main 5f85c2f174 and with the running merges: handoff/r12-brc-engine-fixes, handoff-wip/r12-brc-ckpt2, handoff-wip/r12-late-repairs, handoff/r12-safety-s0, handoff/r12-m4-records.
Two earlier jobs cover 55 other branches; their results are probe/pre-t-audit-lost-work at 6c1a43fc8a and probe/pre-t-audit-lost-work-b at 07978f01e7. Do not repeat them; a piece they already name needs only its number.

For each branch: list its own added lines (three-dot against main, without tests/mutation_ledger/, tests/golden/, tests/closures*, dev/audit/rounds/) that are on none of the trees above, read those hunks with the commit messages, and say per piece of work SHIPPED (name the commit or function), REPLACED (by what, and why that is enough) or LOST. For a LOST piece give: what it does, files, the group or pull request, product code, test or text, and whether it applies cleanly to main. For a check that kills a mutant, show on main whether the mutant lives without it (tests/mutation_table.py or tools/audit/seat/mutant_run.py).

Branches:
handoff/fix/r12-seam-inputs-guards (one commit: the kw_overflow test of #4503)
handoff/r12-batch-i2-simplify-r2 (three commits; four wood_share sites)
handoff/r12-fix-config-validation-p3 (one commit: the setup currency check's sensors)
handoff/r12-one-engine-cpu (five commits)
handoff/r12-one-engine-final-r3, -r4 and -r5 (stacked; list each piece once)

An id named in a branch without a section in the register stays an open carry: name it as unbuilt, nothing more.
Report: one table (branch, piece, verdict, evidence), then the LOST pieces in full. No attribution lines, no machine names or home paths in anything pushed. Push an interim result every 15 minutes. End after 60 minutes at most.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `what six older branches hold that never shipped`