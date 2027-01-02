Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-gate-1b-design-2
Model: opus because the design decides what may merge.
Decision: whether step 1b of R13-GATE-writer-reviewer goes to its fixer.

You are the design reviewer (`dev/governance/roles/design-review.md`), not the designer. The note is `DESIGN.md` at `099ac6131426e10b9c76e8e4b10d0e54195f29ae` on `refs/heads/handoff-wip/r13-gate-1b-design-2`, one commit on `e9ebd5e29cb86f346ad2287b4f2987fbf4f24f22`. The first review is `RESULT.md` on `refs/heads/probe/pre-t-review-r13-gate-1b-design`: six blocking points and notes a to g. The designer's table of answers is on `refs/heads/probe/pre-t-design-r13-gate-1b-2`.

Review the delta: is each of the six points answered by the note itself, in the code as it is on main? Run the 22 cases and the first review's 15 sequences on the new spike. Try to break what is new: the answer `helper`, the base name with either `tvofi` or `hpo-fixer` through `update_pr.sh`, a tool that sets a seat's name without the hash. Do not reopen a point that was settled unless the delta changed it. Settled by the orchestrator under mandate 7995383668: the hash may stand in the git name; the three calls that refuse come with the second pull request; whether a helper's review counts is the owner's, later.

`RESULT.md` on `refs/heads/probe/pre-t-review-r13-gate-1b-design-2`, first line INCOMPLETE until done, then `Design review: approve <40-hex>` or `Design review: revise <40-hex> <class>`; the points, what you ran, what you did not. No other push, no pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `gate-1b-design-2`