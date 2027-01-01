Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# r13-derived-done-4

Model: sonnet because the reviewer wrote out the repair, with a tested patch and its fixtures.
Decision: the rule for a finished group is ready for its last look.

tvofi/heatpump_optimizer, full history; read dev/governance/roles/fixer.md at main. Start from 7bd0663738878fcb7050eecd8ee77c709d2cd305 (refs/heads/handoff-wip/r13-derived-done-3), push to refs/heads/handoff-wip/r13-derived-done-4. The review: refs/heads/probe/pre-t-review-r13-derived-done-3, RESULT.md, with the tested replacement for `reduced_roster` and its fixtures at the end.
1. C2: that replacement and its fixtures. All five rows of the review's table are tests: the reduced roster answers as the whole one does.
2. Run the comparison on 3000 random rosters yourself, with a seed in the report: 0 differences in both directions, and the count at 7bd0663738 beside it as the null control.
3. `instruments/roster_edit.py.md` names both cases for `mark-carry`, as `roster_lib.py.md` does.
4. Take the new condition away once: red. The self-tests of the changed files and of their callers, structure.py and policy_lint.mjs with --budgets: rc 0, but for T5 and W11 as the review describes them.
Nothing else changes. RESULT.md on refs/heads/probe/pre-t-build-r13-derived-done-4, first line INCOMPLETE until done, then the head in 40 characters and a table (item, commit, test, red without it). No pull request; nothing merges before v12.0.0.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `build-r13-derived-done-4`