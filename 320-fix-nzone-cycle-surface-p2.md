Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. PRODUCTION group R12-NZONE-CYCLE-SURFACE (critical path), part 2 only: room heat sources per group (room_source.py, entry_config.py and, in optimizer.py, `_horizon_weather` and `_day_mean_weather` only).
Design: design.md on refs/heads/design/r12-nzone-cycle-surface at 75477dff66721b2a4c3c1d412eeb45c464e00539 (approved; design-verdict/r12-nzone-cycle-surface, whose conditions and notes bind you). Read the Shape rows for your three files, the Parts table and the Carries section.
BASE AND STACK: the solver's join with batches C and D, refs/heads/handoff-wip/r12-batch-d-solver at 7d56e142ed1eede075662b3d722d5e32974c5243. Say `stacked on <head>`. Do not wait for main. structure.py, the test scripts and the goldens have not been read at that base yet: read structure and score there before your change. It holds no coordinator.py slot: you change NO line of coordinator.py; stop and say so if one is needed.
CONFLICTS with open work: R12-NZONE-CONFIG-FLOW (claimed today) offers the group ids in the room-source select and edits strings.json and the translations: keep a union, and you land before its select. Parts 1 and 3 of this group are not yours.
What holds: a source names a group's id; `upper` and `lower` are the first and second group; `both`, or an id that is gone, goes by floor area; the failing test goes through `optimize()` with three groups and with one, and its null is two floors with a source upstairs, equal to the bit; one-zone and two-zone setups behave as today; the D12 combination matrix; tests/structure.py and the architecture score before and after in the body.
Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first. No budget is raised without stopping and saying so. Publish refs/heads/handoff/r12-fix-nzone-cycle-surface-p2 with its handoff-body ref. Open and edit no pull request. Heartbeat and checkpoint as the comms text says. Post DONE with the head40 and end.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-nzone-cycle-surface-p2`