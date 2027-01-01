Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# repair-r13-four-small-ledger
Model: sonnet because the repair is spelled out and a script judges it.
Decision: whether the reviewed change of four small faults can be opened as a pull request.

Commit 19c40b7126bc0add9fa9bcfa375561e59991ea34 (branch handoff-wip/prework-r13-two-rules-and-bad-input) has a `merge` review. `tools/pr/prepr.sh` refuses it for its mutation ledger: 6 stale pins in `inputs.py` (`read_flow_kg_s`, `read_power_kw`, `read_state_power_kw`; `STALE PIN ... disposition names no site`) and 10 added sites without a pin (`coordinator.py` 3319, `dhw_schedule.py` 375, `inputs.py` 326, 1448, 1451, 1460, 1475).

1. Branch `handoff-wip/r13-four-small-faults-pins` from that commit, main merged in if it does not merge clean (no other change of code).
2. Bring the ledger up to date with the tree's own commands (`tests/mutation_table.py`: read its help; `--scope changed --base <merge base> --pin-killed`, then `--max 0`). A stale pin goes only where its line is gone or changed by this change. Never pin a site no test kills: report it as a survivor with the test that is missing, and write that test if it is a plain one (at most 20 lines each); behaviour of production code stays as reviewed.
3. Body: take BODY.md and TITLE.txt from `probe/pre-t-bodies-r13-after-pin`, folder `four-small-faults`. New head under `## Head`. A section headed exactly `## Unpinned sites` only if some remain, one line each with key and disposition. Name `mutation` under `## Red checks` and say what the cheaper detector is (prepr's step ci predict, run before the handoff).
4. Run `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh` on the branch with that body until rc 0; list every remaining line that is not ok.
5. `git diff --stat 19c40b7126..HEAD -- custom_components` must be empty apart from a merge of main; print it.

Publish on refs/heads/probe/pre-t-repair-r13-four-small-ledger: RESULT.md (first line `Fix done: <40-hex>`), BODY.md, TITLE.txt, the prepr log's summary. No pull request.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `repair-r13-four-small-ledger`