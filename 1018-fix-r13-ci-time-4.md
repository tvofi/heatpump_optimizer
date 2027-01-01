Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-ci-time-4
Model: opus because the repair needs judgement: what a lane may conclude about the whole.
Decision: whether `tools/ci/blocks.py` can carry a split test script without hiding a red.

You are the fixer (`dev/governance/roles/fixer.md`) of group R13-OWNER-CI-TIME. Start from 12b9456800e8289e0aa52a8afc2672ef95ec4d27 and the review that blocks it: RESULT.md and harness/ on refs/heads/probe/pre-t-review-r13-ci-time-3 (e7190a89ba). Read it whole first.
1. **Split off what is ready.** The three notes of the earlier review are closed correctly and may merge alone. Put those commits, without `blocks.py`, on refs/heads/handoff-wip/r13-ci-time-notes from current main, with BODY.md and TITLE.txt on your return ref.
2. **Repair `blocks.py`** on refs/heads/handoff-wip/r13-ci-time-4, a failing test first for each of the five findings: a side effect an edited statement leaves outside the script; lost check lines after an edit; state kept inside a repository module; a receipt that names tree, recording and options, and a `join` that refuses mixed ones; a selftest that kills the reviewer's 16 surviving mutants or says per mutant why it changes nothing.
3. **The rule the design must hold:** lanes and `join` are green only if the whole script would be green. Where the program cannot know, it refuses and the script runs whole. Prefer that refusal over more special cases. If the refusal then costs so much that splitting an edited script saves no time, measure that and say so: it is a valid result, and the group drops this part.
4. Prove it with the reviewer's own case (`features_plan.py`, the watchdog constant), with the null control of the unedited script, and with ten planted faults of different kinds in three scripts: whole red, lanes red, 10 of 10.
5. Report the time won, in minutes, per script, for an edited and an unedited script.
`RESULT.md` on refs/heads/probe/pre-t-fix-r13-ci-time-4: first line `Fix done: <40-hex head>` or `Fix stopped: <why>`, then both heads, the evidence and what is not covered. No pull request; the orchestrator opens it.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `build`