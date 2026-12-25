# #4918 composed record at ba761dca

head=ba761dca0eb1a6d86cfaad6dbaa9696eb397ae89
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
merged-tree=c2b68eec994c677ff1027237deba74a3b0c75262
VERDICT: FAIL

The one red among the parts is tests/stress.py, named below. Parts run at an earlier head of this branch are carried by the closure rule; each names its head.

## Parts

part a: 3f37294afc FAIL tests/stress.py only, named below (at d7753c6b merged with main, shard 1/6); structure, class_ratchet, policy_lint, brief_lint, closure no-copies rc=0.
part b: 9c748657f7 PASS (at ba761dca merged with main): tests/entities.py whole, run.sh not involved, rc=0.
part c: GitHub job 159769092747 PASS (fast 3/4 on the merge commit of 459a8346): features and env_drift among its scripts.
part d: 712ce1c213 PASS (at 663c82dd, shard 4/6): 10 scripts rc=0, run.sh rc=0; tests/layout.py, scoped out there, ran green in GitHub fast 2/4 job 159769092803.
part e: ab88be88 PASS (at 459a8346): instrument self-tests; GitHub job 159768326956 green on the merge commit of 459a8346.
part f: 8a25e2f711 PASS (at ba761dca merged with main): closures, a full recording, the closure check over every script and no-copies, each rc=0.
part g: 203927bdbe PASS (at 663c82dd, shard 5/6): 15 scripts rc=0, run.sh rc=0.
part h: 271b56490b PASS (at f2d49502, shard 6/6): run.sh rc=0.
part i: ab88be88 PASS (at 459a8346): instrument self-tests, the same box and GitHub job as part e, one sweep.

## Run at ba761dca merged with main

- entities rc=0 (9c748657f7)
- class_ratchet rc=0 (7c527f5d6c)
- doc_claims rc=0 (7c527f5d6c)
- harness_headers rc=0 (7c527f5d6c)

## Carried steps of required checks

- coverage rc=0 (GitHub job 159769092654, merge commit of 459a8346)
- coverage-ratchet rc=0 (GitHub job 159797058628, merge commit of 459a8346)
- env-matrix rc=0 (GitHub job 159768327069, merge commit of 459a8346)
- arch-instrument rc=0 (GitHub job 159769092642, merge commit of 459a8346)
- wave-script rc=0 (box 6f04dd1da7 at 459a8346; GitHub job 159768327033 green)
- mutation rc=0 (box 6f04dd1da7 at 459a8346: 524 unpinned, 536 at the base)
- typing rc=0 (GitHub job 159769092666, merge commit of 459a8346)

## Why each carries

Files that differ from the final tree c2b68eec, by record: 663c82dd (tree 0c1dc111a8): tests/closures.json, five files under tests/closures_recorded/ (entities, env_drift, features_cycle, features_dhw, structure), tests/entities.py, tests/nightly_ha.py, one ledger row under tests/mutation_ledger/killed_by/climate.py/. f2d49502 (183636d7d3): the same without the row. d7753c6b (a42a99660f): closures.json, the five recorded files, tests/entities.py. 459a8346 (2c60a02876): tests/entities.py, one line. No file under custom_components/ or tools/ differs.

By tests/closures.json the scripts that read a changed file are class_ratchet, config_flow_steps, debug_collect, doc_claims, entities and harness_headers. Of these, entities, class_ratchet, doc_claims and harness_headers read tests/entities.py and ran again at ba761dca. config_flow_steps and debug_collect read nightly_ha.py, which is unchanged since d7753c6b; both ran green in GitHub fast 4/4 job 159769092676 on the merge commit of 459a8346. structure.py passed in GitHub fast 1/4 job 159769092698 on the merge commit of 459a8346. Every other script's closure reads none of the changed files.

## Named reds

- tests/stress.py (both logs on ciproxy/4918-d7753c6b-p-a): winter/tariff+cycle and winter/tariff+pv+cycle over their time budgets; light_new/winter over only in one of two runs at the same head (the lone run), plan unmoved, a time budget on a shared machine; the three "covers at least 15 of 20 families" checks at 14, because the batch plans six families differently from its merge base (shoulder/cycle, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle). A fifth red in one shard run at 663c82dd, log not kept, not seen again in two runs.
- governance / policy-docs, step 12: the job runs main's copy of the checker, which gets its census for the two rows from this same pull request; it passes from the push that lands it. Proof at 663c82dd confirmed by a second seat; carries, no file under tools/policy, the budgets or tests/structure.py differs. At 459a8346 step 12 was the only failed step (job 159768326991).
- tests / replay (not a required check): install-away.json loop_cpu_ratio 0.2539 over 0.2503 at 459a8346, on a runner about twice as fast as the earlier green one; no product file or replay.py differs. Follow-up: the batch against its base on one runner, under R12-LEDGERED-SURVIVORS.

batch_tree_check is not used for this one: it takes only records made at the final head.
