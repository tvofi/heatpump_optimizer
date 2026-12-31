Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-finder-scope-4

Model: opus because two sonnet repairs of this change were blocked, each with a new way to lose a report.
Decision: every finder's report of round 13 is kept and every uncovered step stays visible; the change opens right after v12.0.0.

tvofi/heatpump_optimizer, full history; read dev/governance/roles/fixer.md at main. Start from e35d7973eee35effbc4091704addd801722c95fb (refs/heads/handoff-wip/r13-finder-scope-3); push to refs/heads/handoff-wip/r13-finder-scope-4. The review: refs/heads/probe/pre-t-review-r13-finder-scope-4, RESULT.md, with its harness and trial patch.
tvofi's ruling, 2026-12-31: "All finders, in every round, should always cover the full universe of that dimension. Rerunning on old ground can find new bugs".
1. Blockers 1 to 3, from the trial patch. Principle: a report that came in is never thrown away; what is wrong with it keeps its seat open. Universe 0 is listed as open, but for a step whose enumerator prints 0 for that seat (read from the enumerator, not from a list of step names).
2. No earlier finding leaves a box branch by a relaunch: checked in the driver, not asked of the seat.
3. The closing check compares with the ledger's own steps and with every dimension that is not owner-only.
4. The orchestrator's decision on the review's three questions, from the ruling: (1) D15 owes every bundle in the register, older ones too; (2) a round with no bundle at all leaves D15 open with that reason, and closing then needs the reason accepted by name in the closing call, never 0 of 0; (3) round 12 stays outside the closing check, since it was trimmed by tvofi's own order.
5. Notes B, C and D. Note A: keep the removal; this opens after pull request 5035 has landed.
6. Your harness: fake seats over the committed workflow, every report shape (whole, short, closed and unfinished, universe 0, counts that do not close, none) times (first launch, retry, deferred, relaunch, twin). In no cell is a returned finding absent from intake, and in no cell is uncovered ground absent from `open` or `missing`. The table goes in the report, with the same table at e35d7973ee as the control.
7. The two pinned cases in check-wave-script change with the repair; new cases for each blocker, red without it. The self-tests of the changed files, entities.py, policy_lint with --budgets, rules_sync --check, brief_lint: rc 0 on the head merged with refs/heads/handoff-wip/r12-m4-ready.
RESULT.md on refs/heads/probe/pre-t-fix-r13-finder-scope-4, first line INCOMPLETE until done, then `Fix done: <head in 40>`. No pull request, no attribution lines, no finder is run.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-finder-scope-4`