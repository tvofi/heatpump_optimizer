Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# m2-suite-d

Decision: whether the late-repairs merge may land at 9e0e1697e44ccbc84a8b5af4095840bd53213c43.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Head: 9e0e1697e44ccbc84a8b5af4095840bd53213c43 on refs/heads/handoff-wip/r12-m2-three-reds. No repair, no pull request, no push to any ref but refs/heads/probe/pre-t-m2-suite-d. Publish a checkpoint every 15 minutes; the first line of RESULT.md is INCOMPLETE until you are done.
Check the head out in a clean tree of its own, GOLDEN_MODE=drift, GOLDEN_REF=$(git merge-base origin/main 9e0e1697e44ccbc84a8b5af4095840bd53213c43).
Interpreter: /opt/hpo/venv-ci/bin/python with PYTHONPATH=tests/hastub from the checkout root (tests/hastub is the tree's own stand-in for homeassistant; install nothing, do not use venv-ha), PYTHONDONTWRITEBYTECODE=1, one BLAS thread per script. If a script ends on ModuleNotFoundError your setup is wrong: correct it, do not report it as a result and do not stop.
Run whole, side by side, each with its own output file: tests/features_surface.py, tests/config_flow_steps.py, tests/features_model.py, tests/features_dhw.py, tests/features_actuation.py, tests/features_inputs.py, tests/optimality.py, four at a time; then tests/mutation_table.py --scope changed against origin/main with --max 0.
RESULT.md: a table with script, exact rc (never through a pipe), last line, number of checks, seconds; then every FAIL line in full and the last five lines of every traceback. A script that ends before its closing line is named "stops after N checks". Run each red script once more alone, and once at origin/main dfbf802919, and say for every FAIL whether it is there too. Say what was not run.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `m2-suite-d`