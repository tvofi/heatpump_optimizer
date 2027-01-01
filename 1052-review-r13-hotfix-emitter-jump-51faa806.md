Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-hotfix-emitter-jump-51faa806
Model: opus because it judges whether surviving mutants are harmless, on code an opus seat wrote.
Decision: whether pull request fix/r13-hotfix-emitter-jump (#5067) may merge at 51faa806ace7283fed1ef5d0ad53b10b0d581cd1.

You are the fix reviewer (`dev/governance/roles/fix-review.md`), for a difference only. The review at `refs/heads/probe/pre-t-review-r13-hotfix-emitter-jump-a5fa9adf` says merge at a5fa9adf3dba1f848e66fa7f399e08e002a861b0. Since then one commit, 51faa806ace7283fed1ef5d0ad53b10b0d581cd1 on `refs/heads/handoff-wip/r13-hotfix-emitter-jump`.
1. `git diff --stat a5fa9adf3dba1f848e66fa7f399e08e002a861b0 51faa806ace7283fed1ef5d0ad53b10b0d581cd1`: test ledger files only, nothing under `custom_components/`, no script under `tests/`, no budget. Anything else: request_changes.
2. Four survivors are triaged there. For each: read the mutated line, its reason, and try one input of your own that would show a difference in a learned value or in the record written. A reason that does not hold is a block, with the input.
3. Pins: `python3 tests/mutation_table.py --scope changed --base $(git merge-base origin/main 51faa806ace7283fed1ef5d0ad53b10b0d581cd1) --max 0` passes. Apply three pinned mutants of your choice and see their named scripts fail.
4. `BODY.md` on `refs/heads/probe/pre-t-hotfix-r13-emitter-jump` describes this head and states the reviewer's note N1 (water hotter than assumed reads low).
Do not run the whole gate again: the code is the reviewed one. Long scripts in the background. Aim at 30 minutes.

Result: `RESULT.md` on `refs/heads/probe/pre-t-review-r13-hotfix-emitter-jump-51faa806`, its first line exactly `Fix review: merge 51faa806ace7283fed1ef5d0ad53b10b0d581cd1` or `Fix review: request_changes 51faa806ace7283fed1ef5d0ad53b10b0d581cd1 <slug>`; every note ends with `Carry: R13-HOTFIX-LIVE-1`, `Carry: #<issue>` or `Carry: dismissed: <reason>`.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-hotfix-emitter-jump-51faa806`