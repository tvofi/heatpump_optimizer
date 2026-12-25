# #4920 composed record at a077656d

head=a077656d12704a9ab9fdadc1281d587965e509ce
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
tree=4aa3dd20d84eec6ab5cada35478b093953f45313
VERDICT: INCOMPLETE

## Parts

part a: PASS (at this head): class_ratchet rc=0 (cardbatch-a077656d-short 614126f740); doc_claims rc=0 (cardbatch-a077656d-short 614126f740); harness_headers rc=0 (cardbatch-a077656d-short 614126f740). structure and no-copies with the fast shards, policy_lint with policy-docs.
part b: PASS (at this head): entities rc=0 (cardbatch-a077656d-entities 17c3c2dcef).
part c: PASS (carried from eb4b1b79): features and env_drift, GitHub job 159932715372 (fast 3/4).
part d: PASS (carried from eb4b1b79): GitHub jobs 159932715327 (fast 1/4), 159932715356 (fast 2/4), 159932715295 (fast 4/4).
part e: PASS (carried from eb4b1b79): instrument self-tests, GitHub job 159932229198.
part f: INCOMPLETE (at this head): closure_derive without rc 0; closure_check without rc 0.
part g: PASS (at this head): card rc=0 (cardbatch-a077656d-short 614126f740); card_drift rc=0 (cardbatch-a077656d-short 614126f740); plan_view rc=0 (cardbatch-a077656d-short 614126f740); browser rc=0 (GitHub job 159968141706, this head).
part h: PASS (at this head): arch_score rc=0 (GitHub job 159968141682, tests / arch-instrument, this head); arch_score_head rc=0 (GitHub job 159968141682, tests / arch-instrument, this head).
part i: PASS (carried from eb4b1b79): instrument self-tests; parts e and i are one sweep, GitHub job 159932229198.

## Carried steps of required checks

- env-matrix rc=0 (GitHub job 159967383013, this head)
- wave-script rc=0 (GitHub job 159967383069, this head)
- policy-docs rc=0 (GitHub job 159967383124, this head)
- typing rc=0 (GitHub job 159968141695, this head)
- briefs rc=0 (GitHub job 159967382914, this head)
- arch-instrument rc=0 (arch_score rc=0 (GitHub job 159968141682, tests / arch-instrument, this head); arch_score_head rc=0 (GitHub job 159968141682, tests / arch-instrument, this head))
- structure rc=0 (GitHub job 159932715356 at eb4b1b79, in fast 2/4)
- policy_lint rc=0 (the policy-docs line above)
- mutation rc=0 (a1aa at this head: mutation_table --scope changed --base 88b4b398 --max 0, empty pool, MUTATION TABLE PASSED; 474 unpinned, cap 779; no mutant run)

## Outside the required checks, at this head

- tests / replay, job 159968141684: install-away.json loop_cpu_ratio 0.2731, budget 0.2503.
- tests / nightly-status, job 159967382920: reads main's scheduled nightly, not this head.

## Why each carried part carries

From the tree the eb4b1b79 jobs tested (eb4b1b79 merged with main 771c3df7) to this tree, 15 files changed: the merge of 88b4b398 (#4862: dev/programme/delivery/4862.md, tests/arch_score.py, tests/closure.py, tests/closures.json, tests/entities.py and nine files under tools/audit/archscore) and one hunk in tests/card.mjs. By tests/closures.json the scripts that read a changed file are arch_score, arch_score_head, card, card_drift, class_ratchet, doc_claims, entities and harness_headers; each ran again at this head, above. Every script in a carried part reads none of the changed files. No file under custom_components/ changed.
