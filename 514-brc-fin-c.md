Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# brc-fin-c

Decision: whether the big batch may merge at a924c3d201867e011103d85e1d71e06a612e1f5f.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Head: a924c3d201867e011103d85e1d71e06a612e1f5f on refs/heads/handoff-wip/r12-brc-on-m2-final. No repair, no pull request, no push to any ref but refs/heads/probe/pre-t-brc-fin-c. Publish a checkpoint every 15 minutes, and a red at once; the first line of RESULT.md is INCOMPLETE until you are done.
Check the head out in a clean tree of its own, GOLDEN_MODE=drift, GOLDEN_REF=$(git merge-base origin/main a924c3d201867e011103d85e1d71e06a612e1f5f).
Interpreter: /opt/hpo/venv-ci/bin/python with PYTHONPATH=tests/hastub from the checkout root (install nothing, do not use venv-ha), PYTHONDONTWRITEBYTECODE=1, one BLAS thread per script. A ModuleNotFoundError means that your setup is wrong: correct it, do not report it as a result and do not stop.
Run whole every other script that ./tests/run.sh runs in full mode, four at a time, each with its own output file, except tests/stress.py and features.py, features_plan.py, guard_pins.py, class_ratchet.py, structure.py, cycle_lane.py, entities.py, features_model.py, features_dhw.py, features_actuation.py, features_surface.py, features_inputs.py, config_flow_steps.py, optimality.py, harness_headers.py, which other boxes run. Then tests/env_drift.py --all against origin/main and its claims mode, the lints of tools/policy (policy_lint.mjs, brief_lint.mjs), tests/closure.py check and canonical, tests/typing_ruler.py --mypy if the pinned mypy is there, and the self-tests of every tool file the difference to origin/main touches.
RESULT.md: a table with script, exact rc (never through a pipe), last line, number of checks, seconds; then every FAIL line in full and the last five lines of every traceback. A script that ends before its closing line is named "stops after N checks". Run each red script once more alone, and once at origin/main dfbf802919, and say for every FAIL whether it is there too. Say what was not run. No folder names of the machine in the report.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `brc-fin-c`