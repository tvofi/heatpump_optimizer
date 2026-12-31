Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# brc-hot-water-hold

Model: opus because it changes the solver's hot-water rule and the plans have to be judged.
Decision: the last program change of the big batch before it merges; without it one kind of house gets colder hot water than in v11.3.5.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Interpreter /opt/hpo/venv-ci/bin/python, PYTHONPATH=tests/hastub from the checkout root; install nothing. No pull request.
Base: the newest head of refs/heads/handoff-wip/r12-brc-last-five that carries the settled-bend commit (it stands on 6b919c7866); if that commit is not there yet, start from 6b919c78661a6a579706242e817748b8000ab7a9 and rebase onto it when it lands.
The finding (73201b28350e074302940fbed5d55c03859b3c3f on refs/heads/probe/pre-t-review-brc4-engine-948da55b, point 1, out/cure_tolerance.diff): hold_to_the_hour in dhw_charges.py refuses a charge when any later step ends more than 0.001 K further under its need. House 111 (wood tank, heating tank, hot-water tank of its own, outlet limit 50 C) misses 4.59 K against 2.55 K in v11.3.5; with the planner's own SHORTFALL_K, 0.05 K, it misses 0.35 K and pays less.
1. Judge the cure first: is one shared tolerance the right rule, or does it only fit this house? What stops many small losses of 0.05 K from adding up over the charges of one solve? A cumulative bound against the start of the walk is better than a bigger number if that is the risk. Smallest change that is right, no special case; module_excess_loc has eight lines of room and no more.
2. Red before, green after: a check in tests/features_dhw.py that drives house 111's kind through the real solve (never the inner function alone) and dies with the old tolerance.
3. Nobody worse: the reviewer's 240 random houses, the 18 scenarios, the six cells of the layered store, one to three zones, every kind of store, at least three price seeds; per house missed kelvin (worst and sum), money at equal hot water, evaluations; against 948da55b12, main dfbf802919 and v11.3.5. Any house that misses more hot water than v11.3.5 by over 0.1 K is named at the top.
4. Speed: evaluations of the 54 scenarios against 948da55b12; the seven with a fixed limit stay under it.
5. Whole: features_dhw, features_plan, features_model, guard_pins, physics_metamorphic, optimality, structure, comment_ratchet, env_drift --all with the claims of 3d54748ca9 (repair a claimed figure only where a plan moved, and say which).
Work in parallel; first figures within 40 minutes. Your result refs are exactly refs/heads/handoff-wip/r12-brc-hot-water-hold and refs/heads/probe/pre-t-brc-hot-water-hold (RESULT.md, first line INCOMPLETE until done).


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `brc-hot-water-hold`