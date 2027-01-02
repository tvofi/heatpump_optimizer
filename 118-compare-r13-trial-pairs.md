Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# compare-r13-trial-pairs
Model: sonnet because the figures exist and the rule was fixed before the runs.
Decision: whether round 13 builds small tool changes by the fixed script or by single seats.

Five pairs of small changes were built two ways. Script half: refs/heads/probe/pre-t-run-r13-trial-pairs-script (RESULT.md, tokens.tsv, count.py). Seat half: refs/heads/probe/pre-t-trial-seat-{compact-state-dir,plan-score-diff,probe-log-line,plan-replan,lint-brief-symbols}, and the review of each at refs/heads/probe/pre-t-review-trial-<same id>. A missing ref is at refs/tags/archive/ with the same path.
The rule, fixed before the runs: the script wins if the median over the pairs of script/seat is under 0.80 on time or on tokens, the other is at most 1.00, and it leaves no more later faults. Null control: the same table with the halves swapped must not also win.
1. Pair the changes as the script half's RESULT.md says. For each pair: wall time from first action to accepted body, and tokens, the four kinds apart (input, cache written, cache read, output). Count author, review and the lead's share on BOTH sides. Where one side did not record a share, write `not recorded` and give the comparison with and without that share; never fill it in.
2. Median ratios, and the smallest and largest pair. Five pairs are few: say what one pair more or less would change.
3. Faults: what the merge gate would send back on each side, one line each.
4. The verdict by the rule: `script`, `seat` or `not decided`, and what would decide it.
RESULT.md on refs/heads/probe/pre-t-compare-r13-trial-pairs, at most 60 lines, first line `Trial: <script|seat|not decided>, time ratio <x>, token ratio <y>`. The script that computes the table beside it. Change nothing else.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `study`