Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# repair-r13-numpy-pins
Model: sonnet because the reviewer named the fault and a command that judges the repair.
Decision: whether the numpy typing repair can go to its delta review.

Base commit: 4ee90bafc7b884d12eed9d67ecac354da34f4f5d (fetch it from origin; it re-spells nine typed lines for the numpy bump of pull request 5056). Its review (`RESULT.md` on `refs/heads/probe/pre-t-review-r13-numpy-typing`, perhaps still INCOMPLETE: read its newest state at your start and again before you finish) says: types and values hold, but eight pins under `tests/mutation_ledger/killed_by/` name the old lines, and `tests/mutation_table.py --scope changed` exits 1.

1. Reproduce: `python3 tests/mutation_table.py --scope changed --base $(git merge-base origin/main 4ee90bafc7b884d12eed9d67ecac354da34f4f5d) --max 0` fails at the commit.
2. Delete the eight stale pins; run the same with `--pin-killed`; commit the new pins and a lowered budget if the tool asks for one. Every new pin must come from a run that killed the mutant. A survivor: name it, do not triage it.
3. Repair whatever else the review lists as blocking by then, nothing more. Production lines change only if the review asks.
4. Prove: step 1's command accepts the head; `python3 tests/structure.py`; mypy as the review ran it; `git merge-tree --write-tree origin/main HEAD` is clean.

On `refs/heads/probe/pre-t-repair-r13-numpy-pins`: `RESULT.md` (first line INCOMPLETE until done, then `Fix done: <40-hex>`), `BODY.md` passing `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh BODY.md`, `TITLE.txt`. The commits on `refs/heads/handoff-wip/r13-numpy-typing-2`. No pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `repair-r13-numpy-pins`