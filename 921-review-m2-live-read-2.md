Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-m2-live-read-2

Model: opus because it is the last review of a control-loop change before it merges tonight.
Decision: `Fix review: merge 9d8268147f09bd81193a81fa91d125c9e2050c68` for pull request 5031, or the finding that blocks it. The merge waits for this alone.

You are an independent fix reviewer (dev/governance/roles/fix-review.md at main); you wrote none of it. tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Head 9d8268147f09bd81193a81fa91d125c9e2050c68 on refs/heads/fix/r12-late-repairs; base main dfbf802919.
Read already, by others: everything up to e1c44daaab8359cb07bae88178453401a8c0e618 (approved, f72a15060f on refs/heads/probe/pre-t-review-m2-verdict) and e1c44daaab..36ae0e8c42 (4bdeefb8f5df on refs/heads/probe/pre-t-review-m2-live-read, one finding: a list or dict in a sensor slot raised in every cycle).
Your part: `git diff 36ae0e8c423f4a55ff16ad208d3355561f0e00c8 9d8268147f09bd81193a81fa91d125c9e2050c68`.
1. Is the finding cured? Replay it with the earlier reviewer's harness in its ref, at the old and at the new head: list, dict, number, None, empty text and a set entity in each of the four slots, combi flag on and off, a flag that changes between two reads inside one minute. A missing or misread sensor must lead to the safe side, never to a stale value kept.
2. Null control: with ordinary text ids the plan and the writes are the same at both heads.
3. The four mutation-ledger files: apply each named fault yourself and see tests/guard_pins.py go red.
4. guard_pins, cycle_lane, features_actuation, structure, comment_ratchet at the head, side by side.
5. The pull request's body against the head: is any stated fact wrong?
RESULT.md on refs/heads/probe/pre-t-review-m2-live-read-2: exactly `Fix review: merge 9d8268147f09bd81193a81fa91d125c9e2050c68` as its first line when it stands (INCOMPLETE until done), or `Fix review: changes needed <sha>`; say that the rest is covered by the two earlier verdicts. 25 minutes.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-m2-live-read-2`