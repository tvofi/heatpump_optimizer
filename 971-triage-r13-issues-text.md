Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# triage-r13-issues-text

Model: opus because deciding whether a type of bug is gone is judgement, and a wrong close hides it from the round's planner.
Decision: the owner's order of 31 December: "close those already delivered and keep those that should go to the round 13 architect planner".

tvofi/heatpump_optimizer, full history with tags; CLAUDE.md, dev/governance/rules/delivery-status-tracking.md and finding-propagation.md at main. Two other seats have the other issues; yours are only these, each named with its roster group (dev/programme/rosters/wave-r13-groups.json at refs/heads/handoff/audit-r13-roster):
- R12-TEXT-comments-tooling [in-review] [4397, 4396, 4392, 4391, 4390, 4386, 4385, 4383, 4382]
- R12-TEXT-dev-docs [not-started] [4607, 4543, 4541, 4539, 4538]
- R12-TEXT-product-strings [not-started] [4545, 4544, 4531, 4423]
- R12-TEXT-comments-tests [not-started] [4395, 4394, 4393, 4384]
- R12-TEXT-verify-dev [not-started] [4980, 4979, 4978]
- R12-TEXT-comments-production [not-started] [4389, 4388, 4387]
- R12-TEXT-tests-readme [in-progress] [4540]
- R12-TEXT-card [not-started] [4527]
- R12-TEXT-verify-docs [not-started] [4379]
On 30 December 13 issues were reopened because they had been closed without their work done. So the default is: keep.
For each issue read its body and every comment, the group's brief, resume and carries, the merged pull requests that name it, and the code at origin/main. One verdict each:
- DELIVERED: what the issue asks for is on main and in v12.0.0 (tag v12.0.0) or merged since. For a class issue that means every named instance is repaired AND the check that keeps the class out is on main and goes red on a planted instance: plant it and run it. Give the pull request, the release, the command and its output.
- DUPLICATE of #N: the same class or defect filed twice (rounds 11 and 12 both filed classes). Name the one to keep and every instance only the other holds, so nothing is lost.
- OBSOLETE: what it is about no longer exists; the commit that removed it.
- KEEP: one line for the architect planner: what is left, measured now, how large (S, M, L), and what of it is already done.
Then attack your own DELIVERED, DUPLICATE and OBSOLETE rows once more as if somebody else had written them; a row that does not hold is KEEP. Unsure is KEEP.
Write nothing on GitHub: no close, comment or edit; the lead closes. An issue with a security or privacy point: write only its number and "for the owner".
On refs/heads/probe/pre-t-triage-r13-issues-text: RESULT.md (first line `Triage: <n> delivered, <n> duplicate, <n> obsolete, <n> keep` once done, INCOMPLETE until then; then the rows, closing ones first with their evidence) and TRIAGE.json, a list of {"issue", "verdict", "group", "duplicate_of", "pull_requests", "release", "closing_comment", "left", "size"}; closing_comment is the plain text to post at the close, no keyword that closes another issue, no attribution line. Push after every ten issues.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `triage-r13-issues-text`