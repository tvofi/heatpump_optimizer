Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-gate-1b-4

Model: opus because it goes on with an opus review of a repair to merge machinery.
Decision: whether the gate 1b change may open as a pull request.

You go on as the fix reviewer (dev/governance/roles/fix-review.md at main) of tvofi/heatpump_optimizer, detached worktree, delta only.
- Earlier verdict: request_changes on refs/heads/probe/pre-t-review-r13-gate-1b-2 (RESULT.md, points T1, T2, N7 and the notes).
- Repaired head: 4a46bc9b7c29496f5265834c49b9b8882b1ab7f8 on refs/heads/handoff-wip/r13-gate-1b-4, one commit on ece06625818b6ac1cb14f3886a2c6616140e952d. Builder's record: RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-repair-r13-gate-1b-4.
1. Read `git diff ece06625818 4a46bc9b7c2` whole. T1, T2, N7: met? Run the two new self-tests against the old line too: red there, green here.
2. The same loop was put into governance.yml's record step without a run in Actions: does it behave the same there (shell, `set -e`, pipefail, a last line without a newline)? Run that step's text in bash.
3. N7 has no self-test case: does that leave a guard nobody checks? Say block or note, with the reason.
4. The self-tests the builder did not run, if the diff reaches them: run them, in the background, in parts side by side.
5. BODY.md against fix-review.md and the template: notes only.
RESULT.md on refs/heads/probe/pre-t-review-r13-gate-1b-4, first line INCOMPLETE until done, then `Fix review: merge <40-hex>` or `Fix review: request_changes <40-hex> <reason>`; one line per point with what settles it. Facts about code, tests and tools only. No comment on GitHub, no push to the branch.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-gate-1b-4`