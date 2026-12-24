# #4918 composed record, draft (parts filled so far)

head=459a8346896673f7eb0c73476d1fce1da76ff1b0
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
merged-tree=2c60a02876e517c5e303e756b08d475a06b79a90

## Carried records: merged tree and the files that differ from the final tree (2c60a02876)

- 663c82dd, merged tree 0c1dc111a8: tests/closures.json; tests/closures_recorded/tests/{entities,env_drift,features_cycle,features_dhw,structure}.py.json; tests/entities.py; tests/nightly_ha.py; one new row under tests/mutation_ledger/killed_by/climate.py/ (hvac_action GUARD_OFF 681831dd).
- f2d49502, merged tree 183636d7d3: the same without the ledger row.
- d7753c6b, merged tree a42a99660f: tests/closures.json and the five recorded files.
- No file under custom_components/ or tools/ differs.
- By tests/closures.json at 459a8346, the scripts whose closure reads a changed file are class_ratchet, config_flow_steps, debug_collect, doc_claims, entities and harness_headers. Every other script's closure reads none of the changed files.

## Parts

part a: 3f37294afc (at d7753c6b, shard 1/6) FAIL, tests/stress.py only, named below; structure, class_ratchet, policy_lint, brief_lint, closure no-copies rc=0. Carry: stress reads none of the changed files; class_ratchet is run again at 459a8346 (part f line).
part c: 3773ca5294 (at 459a8346) PASS, tests/features.py rc=0, 6488 checks.
part d: 712ce1c213 (at 663c82dd, shard 4/6) 10 scripts rc=0, run.sh rc=0; its record's verdict reads NOT RUN because the gate scoped tests/layout.py out. Carry: none of its scripts reads a changed file.
part g: 203927bdbe (at 663c82dd, shard 5/6) PASS, 15 scripts rc=0. Carry: config_flow_steps, debug_collect, doc_claims and harness_headers read a changed file and are run again; the others read none.
part h: 271b56490b (at f2d49502, shard 6/6) PASS, run.sh rc=0. Carry: class_ratchet reads a changed file and is run again; the others read none.

tests/layout.py was scoped out in the shard boxes (no file of its three-file closure is changed by the batch); it ran by itself at 459a8346 (9a4dd977eb, rc=0).

## Run at 459a8346 besides the parts

- 6f04dd1da7: mutation table rc=0 (524 unpinned, 536 at the base; empty pool, no added-site count printed), wave-script steps rc=0, fold_ledger check rc=0.
- 9a4dd977eb: harness_headers rc=0, layout rc=0, policy_lint rc=0.
- dd662048e1: config_flow_steps rc=0, env_drift --all rc=0, comment_ratchet rc=0.
- GitHub, concluded at 459a8346: nightly-ha floor and stable, typing, briefs, browser, wave-script, closure-scope, budget-raise-gate, CodeQL: success.

## Records that ran the branch head alone, not the merge with main

3773ca5294 (features), dd662048e1 (config_flow_steps, env_drift --all, comment_ratchet) and 9a4dd977eb (harness_headers, layout, policy_lint) name tree 92f60494c8, which is 459a8346's own tree, not the merged 2c60a02876. main holds 17 files that head does not (the v11.0.8 stamp and delivery rows). By tests/closures.json, features (the card script), env_drift (VERSION, manifest.json, both claim files) and harness_headers (VERSION, manifest.json, the card script, round-4 claim files) read some of them; config_flow_steps and layout read none. These three results do not stand for the merge; GitHub's fast shards, which run on the merge commit, answer them: harness_headers ran green in shard 2/4 (job 159769092803); features and env_drift are in shard 3/4 (job 159769092747), not concluded at this writing.

GitHub fast shards on the merge commit of 459a8346, concluded green: 2/4 (job 159769092803; class_ratchet, harness_headers, layout among them) and 4/4 (job 159769092676; config_flow_steps, debug_collect, doc_claims among them).

## Blocked

459a8346 does not merge: tests/closures_recorded/tests/structure.py.json records 145.1 s (cf0348b4), over gate_lock's 69 s, which fails one entities.py check (box 8ab89466, 1 of 3335). The next head changes that line.

## Named reds

- tests/stress.py (part a; both logs on ciproxy/4918-d7753c6b-p-a): winter/tariff+cycle and winter/tariff+pv+cycle over their time budgets; light_new/winter over only in one of two runs at the same head (the lone run), plan unmoved, a time budget on a shared machine; the three "covers at least 15 of 20 families" checks at 14, because the batch plans six families differently from its merge base (shoulder/cycle, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle). A fifth red in one shard run at 663c82dd, log not kept, not seen again in two runs.
- governance / policy-docs, step 12: the job runs main's copy of the checker, which gets its census for the two rows from this same pull request; it passes from the push that lands it. Proof at 663c82dd (main's copy refuses exactly dead_class_constants and dead_nested_functions; the batch's copy passes whole), confirmed by a second seat; carries, no file under tools/policy, the budgets or tests/structure.py differs. At 459a8346 on GitHub (job 159768326991) step 12 is the only failed step, with those two REFUSED lines; the only step not run is the node post-step, so none is run by hand.

## Still without a result

- part b, tests/entities.py, at the next head.
- part e and part i, instrument self-tests.
- part f, closures.
- coverage.
