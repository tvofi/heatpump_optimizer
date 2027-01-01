Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-tank-recovery-4
Model: opus because it judges a control rule and the physics of a tank estimate against the model.
Decision: whether `29ea5a44fd0ffb1d2d9e30649e387238424d36a6` may be opened as a pull request and merged.

You are the fix reviewer (`dev/governance/roles/fix-review.md`), from a detached worktree at that commit. You wrote none of it.
- The change: repair of issue #4749, `refs/heads/handoff-wip/r13-tank-recovery-3`, one commit on top of `ae08b9aed9934a351fa8264578bcf7c3612053a9`. The builder's result: `refs/heads/probe/pre-t-fix-r13-tank-recovery-3` (`cdf92a3283`).
- The review before this one: `refs/heads/probe/pre-t-review-r13-tank-recovery-3` (`4e43fd6b37`), blocked on one point, the power in the estimate.

Review the delta `ae08b9aed9..29ea5a44fd` in full and say of the blocking point: closed or open, with your own run and your own houses. Then:
1. `long_uni` still comes back 0.5 C under its need, and the builder names another cause: `solve_bands` gives the hot-water draws back when the reheat starts, not when people return. Is that cause right? If so it is a finding with its own destination, not a block of this change, unless this change made it worse than main.
2. Three houses are slightly colder than main or the base, each well above its need. Is one of them near its need in any setup of the matrix?
3. The upper bound of the estimate's test fell from 40 to 35 percent. Does a wrong divisor still pass?
4. Null control: a house with no holiday and no away period plans the same as main.
5. Merge the commit with `origin/main` and run the tests the diff selects there.

`RESULT.md` on `refs/heads/probe/pre-t-review-r13-tank-recovery-4`, first line INCOMPLETE until done, then `Fix review: merge <40-hex>` or `Fix review: blocked <40-hex> <class>`; then the blocking points, the notes with their `Carry:` markers, and the commands. State what you did not run. Push nothing else, open no pull request, write no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `tank-recovery-4`