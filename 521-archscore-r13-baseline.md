Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# archscore-r13-baseline

Model: haiku because it runs two given commands and stores what they print.
Decision: round 13's baseline score, a condition for the finders. Urgent, about 25 minutes.

tvofi/heatpump_optimizer, full history. Tree a639bc9d88b98c987119ad7bdfc177822b78a46e (refs/heads/handoff-wip/r13-trial-baseline). Set up Python as .github/workflows/tests.yml does for the arch-instrument job. Side by side, each to its own log with exit status and seconds:
- `python3 tools/audit/archscore/calibrate.py`
- `python3 tools/audit/archscore/vector.py custom_components/heatpump_optimizer`
- `git rev-parse HEAD:custom_components HEAD:tools/audit/archscore HEAD:tests/structure.py`
If calibrate.py writes files into the tree, commit them nowhere: put the diff beside RESULT.md. If a command needs an argument or fails, give its last 40 lines, and read tools/audit/archscore/ABOUT.md for the right form.
RESULT.md, both logs whole and the vector as JSON on refs/heads/probe/pre-t-archscore-r13-baseline; first line INCOMPLETE until done, then `Archscore: calibrate <rc>, vector <rc> at a639bc9d88`. No pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `archscore-r13-baseline`