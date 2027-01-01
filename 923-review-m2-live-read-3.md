Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-m2-live-read-3

Model: opus because it is the verdict a merge of control-loop code rests on.
Decision: `Fix review: merge 4f332347cfb971b818a61a9c5ac0eb1744405e26` for pull request 5031, or what blocks it.

You are an independent fix reviewer (dev/governance/roles/fix-review.md at main); you wrote none of it. tvofi/heatpump_optimizer, full history. Head 4f332347cfb971b818a61a9c5ac0eb1744405e26 on refs/heads/handoff-wip/r12-m2-three-reds; base main dfbf802919. Approved already: 9d8268147f09bd81193a81fa91d125c9e2050c68 (29a60cf40fe93e0e7a4da36f51c107429cccc070 on refs/heads/probe/pre-t-review-m2-live-read-2).
Read only `git diff 9d8268147f09bd81193a81fa91d125c9e2050c68 4f332347cfb971b818a61a9c5ac0eb1744405e26`: a method renamed from `read` to `at`, its one call, two ledger rows. Reason: tests/entities.py reads every `read(...)` call as an input of the Health card and was red.
1. Is it a rename and nothing else; is any caller or test left with the old name?
2. Whole, side by side: tests/entities.py (some 20 to 40 minutes; full history and origin/main fetched), guard_pins, cycle_lane, structure, comment_ratchet, features_actuation; and tests/mutation_table.py --scope changed --base <merge base> --max 0.
3. If entities.py shows any other red, name it with its cause: that is what this look is for.
RESULT.md on refs/heads/probe/pre-t-review-m2-live-read-3: `Fix review: merge 4f332347cfb971b818a61a9c5ac0eb1744405e26` as its first line when it stands (INCOMPLETE until done); say that the rest is covered by the earlier verdicts.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-m2-live-read-3`