Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# brc-combi-outcomes

Model: opus because it decides whether a house runs out of hot water or a test house is wrong; two models have to be told apart.
Decision: whether the big batch may merge tonight with its combi houses. This is the last open product question: publish the answer to part 1 as soon as you have it.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Head: a924c3d201867e011103d85e1d71e06a612e1f5f on refs/heads/handoff-wip/r12-brc-on-m2-final. No pull request. Interpreter: /opt/hpo/venv-ci/bin/python with PYTHONPATH=tests/hastub.
The find: 95b836df7beedf96c5c601dac79cff91c499609a on refs/heads/probe/pre-t-brc-last-five. `tests/setup_outcomes.py --curated-only` drives the combi houses since their fixtures answer `combi_store`, and four of 30 miss hot water: internal_coil 1.1 h, tank_in_tank 1.1 h, hybrid 0.87 h, external_station 1.08 h. tests/house_plant.py (Plant.__init__) sizes a combi store from `buffer_tank_volume` alone and leaves out `dhw_tank_volume`; with it (ev/probe3.py) hybrid falls to 0.27 h, uniform to 0.13, without the second source to 0.77.
Against it stands the engine review 6f79c7c950 (probe/pre-t-review-brc4-engine-948da55b): four days driven with its own plant, combi houses miss 0.04 to 0.10 K h.
1. Which is wrong, plan or test plant? The plant must be the house the setup describes: store volume as the entry's own migration and thermal_model read it, layers, exchange, tap temperature, the threshold of a missed hour. Compare the two plants on one house and one day, step by step, and name the first step where they part. Then the same four houses at v11.3.5 with the setup a user had there: what did they miss then?
2. If the plant is wrong: repair it so that it follows the product's own reading of the setup (one source, no second formula), and show that a planted fault in the plan (a charge left out) still turns the house red.
3. If the plan is wrong: the smallest cure in the production code, with a pin red before and green after, no limit moved, and the 18 scenarios' cost before and after. Say plainly what it changes: two reviewers must read it.
4. Never loosen the threshold to get green. Then whole: setup_outcomes (self-test and --curated-only), guard_pins, features_dhw, features_model, side by side.
Your result refs are exactly refs/heads/handoff-wip/r12-brc-combi-outcomes and refs/heads/probe/pre-t-brc-combi-outcomes (RESULT.md, first line INCOMPLETE until done; checkpoint every 20 minutes).


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `brc-combi-outcomes`