Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-headers-machine-speed

Model: opus because it judges whether a changed time limit can hide a real slowdown.
Decision: may the limit of `tests/harness_headers.py` follow the machine's measured speed (fix-review.md; verdict line first). It is urgent: this limit turned two pull requests red three times today on slow test machines.

tvofi/heatpump_optimizer, full history. Independent review of refs/heads/handoff-wip/r13-headers-machine-speed at 0edfebe9de8dd5ea08636970ed8f422d0fd0b600 (base main 9fdad610b6; main is now 112bd310b5). Read dev/governance/roles/fix-review.md and dev/governance/rules/{defect-root-cause,gate-scoping}.md; the builder's result is refs/heads/probe/pre-t-fix-r13-headers-machine-speed; use your own harness.
1. What real slowdown did the old fixed limit catch, and does the new one still catch it? Plant growth of the frontier of 1.25, 1.5 and 2 times and read each verdict at the speeds of the machine classes in the logs. The builder states openly that 1.5 times passes on some classes; so did it before on the fast ones. Say whether anything is lost against today, and whether another test holds the same growth (tests/stress.py, the solver call counts).
2. Can the speed probe itself be fooled: a probe that fails, reads zero, very high, is missing, is taken while the machine is busy, or is set by the environment of a pull request? Each must fail safe.
3. The three red logs of today (jobs 164051108675 in run 52971666786 and the first attempts in runs 52973856367 and 52971666786): what would this head have said?
4. The join with main and with refs/heads/deps/r13-ha-types-3 (`git merge-tree --write-tree`); the wiring tables of the joined tree; budgets.
RESULT.md and the harness on refs/heads/probe/pre-t-review-r13-headers-machine-speed; first line INCOMPLETE until done, then `Fix review: merge <40-hex>` or `Fix review: blocked <40-hex>`. A blocking point needs a case that fails. No pull request, no attribution lines. Aim at 45 minutes; split long runs into parallel parts.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-headers-machine-speed`