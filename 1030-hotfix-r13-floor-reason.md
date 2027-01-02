Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# hotfix-r13-floor-reason
Model: opus because it carries a solver's reason to the user in three layers.
Decision: whether the repair is ready for its fix review and then for a hotfix release.

You are the fixer (`dev/governance/roles/fixer.md`). Base: origin/main (pull request 5063 changes the card and may merge first: start from main, and name any overlap). The issue is #5066, read it first.

1. First a failing test: a house with a lower limit of 19.5, a comfort target of 21 and a humidity that lifts the mold guard's floor to the target; the reason's floor must name the mold guard and the configured limit, and the card's sentence must say so. Null controls: guard off; a floor raised by the forecast margin; by the room lift; by two at once (the one that sets the limit is named); a zone group with its own limits.
2. Repair: one source of truth. The source of a raised floor comes from the arrays the solve used (`comfort_floor.raised_floor` and its callers), never recomputed in the card or the payload. Keep old payload fields; new ones are additive and described wherever the payload's fields are declared.
3. The card: one plain sentence, for example "its limit is 21 °C now: the mold guard has raised it from 19.5 °C". Every language file the card or integration has. Look at the other places that show a raised limit (the narrative, comfort_floor and room_floor labels, notifications, the what-if view) and repair the ones that mislead.
4. `tests/structure.py`, card tests, golden checks and the scoped gate green; mutation proof (pin the killed sites); no budget raise. A changed card golden is claimed with its reason; no plan value may change.

Result on `refs/heads/probe/pre-t-hotfix-r13-floor-reason`: `RESULT.md` (first line INCOMPLETE until done, then `Fix done: <40-hex>`), `BODY.md` passing `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh BODY.md` (one line `Closes #5066`), `TITLE.txt`. The commit on `refs/heads/handoff-wip/r13-hotfix-floor-reason`. Save and push after each step. Other jobs repair `pump_arbiter.py`, `solve_pipeline.py` and `dhw_planner.py`: do not touch them. No pull request, no comment, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `hotfix-floor-reason`