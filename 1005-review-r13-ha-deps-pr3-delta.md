Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-ha-deps-pr3-delta

Model: opus because it is a review of an opus-written change.
Decision: whether PR 5048 may merge at its present head.

tvofi/heatpump_optimizer, full history. Contract: dev/governance/roles/fix-review.md. PR 5048, head 52fc2a7f859a692e43a772f2a32c690f269c1718. It was reviewed `merge` at bafd9cb66cd229cf78d7c6b12f09ba438298e110 (refs/heads/probe/pre-t-review-r13-ha-deps-pr3b), then main 112bd310b5 was merged in. `tools/audit/seat/review_carry.py bafd9cb66c 52fc2a7f85` answers FRESH-REVIEW, because the branch's own diff became smaller when PR 5041 landed a part of it. Review the delta only, not the whole change:
1. Build the merge of bafd9cb66c and 112bd310b5 yourself, with and without this repository's merge drivers: is its tree that of 52fc2a7f85?
2. What left the branch's own diff: is every line of it on main through 5041 (merge f0bc7a277d) or another named merge, and is none lost or doubled? Compare per file.
3. What main brought since 718a1296a7 (5037, 5039, 5041 and others): does any of it change what the reviewed change relies on (locks, pins, tests/typing_budgets.json, workflows, custom_components)? Run the scripts such a file reaches, no others.
4. The earlier review's notes N1 and N2: still notes at this head?
No whole gate, no mutation run: GitHub runs them at this head. Aim for under 20 minutes.
RESULT.md on refs/heads/probe/pre-t-review-r13-ha-deps-pr3-delta, first line `Fix review: merge 52fc2a7f859a692e43a772f2a32c690f269c1718` or `Fix review: blocked 52fc2a7f859a692e43a772f2a32c690f269c1718 <class>: <reason>`. No comment on GitHub, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-ha-deps-pr3-delta`