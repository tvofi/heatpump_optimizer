Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# build-r13-derived-done-2

Model: opus because one rule must hold for every reader, and an error reads unfinished work as finished.
Decision: is the rule for finished groups ready to merge after v12.0.0?

You are a fixer (dev/governance/roles/fixer.md at main). tvofi/heatpump_optimizer, full history. Build on cbb8ba20643d44a5ae7fc987263977e7d053bbcd (refs/heads/handoff-wip/r13-derived-done; its report is fef53619c5, RESULT.md). The independent review that blocked it is RESULT.md at 9276c97e28282ee75f7ed8cecab0098b00176ab8 (refs/heads/probe/pre-t-review-r13-derived-done): read it whole and repair B1 to B5, each with a test that is red before.
1. B1, B2: one predicate for every reader. `replan.dependency_graph` and `roster_lib.discharged` may not outvote `done_why`; closeout, orchestrator_tick at a ref, beat_jobs and a roster copy under another name go through the same loader. Follow the readers the review found and did not follow (sweep_gantt, group_costs --roster, brief_lint.mjs, round_metrics). A test drives each on one derived roster.
2. B3: `mark-carry` may replace an implemented mark whose sha is not on main; one operation records a group's own commit where it has no carry. No text of a carry may be lost. Correct the instrument page.
3. B4: ask git once for all marks; the finished roster (156 groups, 317 carries) loads in under 2 s, measured warm and cold, with the same answers as the slow way on every group.
4. B5: the first six rows get a test each.
5. Dismissed and moved carries: build the review's advice as one condition in `done_why`: dismissed with a reason counts, moved counts where the destination exists and holds the text, and both only beside at least one implemented carry. Mark it in the report as `pending owner confirmation`, and show the change of answers it makes on the real rosters; the real rosters of ev/test_real.py must still read open.
6. Readers in a shallow clone print one line that done could not be checked. The page says what the touch test proves: that a commit is near the work, not that it is the work.
7. Rosters up to round 12 read exactly as before. Self-tests of the changed files and their callers side by side; budgets untouched; simplest code that holds.
Push to refs/heads/handoff-wip/r13-derived-done-2; RESULT.md on refs/heads/probe/pre-t-build-r13-derived-done-2 (that ref, or nobody sees it), first line INCOMPLETE until done, then `Fix done: <sha40>`. No pull request; nothing of round 13 merges before v12.0.0.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `build-r13-derived-done-2`