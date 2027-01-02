Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# land-r13-card-python-test
Model: sonnet because it completes a body to a check that says yes or no and changes no code.
Decision: whether the reviewed card test can open its pull request.

The commit `b5e500ff45aba882c2a448da6e68a95e387a5326` (`refs/heads/handoff-wip/r13-card-python-test`) has the verdict `Fix review: merge` (`RESULT.md` on `refs/heads/probe/pre-t-review-r13-card-python-test`). Its builder's `BODY.md` and `RESULT.md` are on `refs/heads/probe/pre-t-build-r13-card-python-test`.

1. Do not change the commit, production code or tests. If `prepr.sh` asks for pins (`tests/mutation_table.py --scope changed --base <merge base> --pin-killed`, then `--max 0`), commit the pins alone on top and name the new commit; a site that survives is reported, not repaired.
2. Correct the body: `## Head` names the commit, the review's wording note is applied, each note that stays open is one line with its destination. The review names `R12-SIMPLIFY-P17` for two; that group is closed, so write `Carry: R13-CARD-HOUSE` for all of them.
3. The quiet-mode step stays 0.01, because of issue 3783; the body says so in one line. No closing keyword beside any issue number.
4. Write `TITLE.txt`: one plain line, `test(card): ...` or `fix(card): ...` as the diff deserves.
5. End when `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh BODY.md` prints rc=0.

On `refs/heads/probe/pre-t-land-r13-card-python-test`: `RESULT.md` (first line INCOMPLETE until done, then `Land done: <40-hex>`), `BODY.md`, `TITLE.txt`. If you made a commit, push it to `refs/heads/handoff-wip/r13-card-python-test-2`. No pull request, no comment, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `card-python-land`