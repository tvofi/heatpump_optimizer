Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are the design reviewer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/design-review.md; read it, CLAUDE.md and designer.md. PRODUCTION group R12-MOVE-M1-INPUT-BOUNDARY. You are not the note's author. Review the architect note on the branch design/m1-input-boundary at exactly bbd54dbc (full SHA by ls-remote). Re-verify its findings against origin/main; check the combination matrix across supported setups with its null control. The designer built 4 findings and names D1-s3-05, D1-s3-08, D1-s3-77, D1-s3-83 as unbuilt for lack of text (check whether the published texts now hold them), and leaves a decision on the roster row's files. Finding texts: design-input/r12-finding-texts f6b271e8. Design review only; write no production code.
Publish verdict.md (first line `Design review: approve <head40>` or `Design review: revise <head40> <class>: <why>`) and ev/ (exactly one head file, ev/HEAD.txt) as a new commit on refs/heads/design-verdict/r12-m1-input-boundary. Push nothing else, open nothing, then end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `designreview-m1-input-boundary`