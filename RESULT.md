# #4920 composed record at 2dd2457e

head=2dd2457ef404e99734d8e8520c008e2f644f97ae
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
tree=1d05b6e11c41625567cc429f7e09a26b5edccd8f
VERDICT: PASS

## Parts

part a: PASS (this head and a077656d): class_ratchet rc=0 (cardbatch-2dd2457e-three cb8f718d64); doc_claims rc=0 (cardbatch-2dd2457e-three cb8f718d64); harness_headers rc=0 (cardbatch-a077656d-short 54cbc71880) (class_ratchet and doc_claims at this head, harness_headers at a077656d). structure and no-copies with the fast shards, policy_lint with policy-docs.
part b: PASS (at this head): entities rc=0 (cardbatch-2dd2457e-three cb8f718d64).
part c: PASS (carried from eb4b1b79): features and env_drift, GitHub job 159932715372 (fast 3/4).
part d: PASS (carried from eb4b1b79): GitHub jobs 159932715327 (fast 1/4), 159932715356 (fast 2/4), 159932715295 (fast 4/4).
part e: PASS (carried from eb4b1b79): instrument self-tests, GitHub job 159932229198.
part f: PASS (from a077656d): closure_derive rc=0 (all 40 recordings of GitHub job 159968141731 at a077656d ended exit 0); closure_check rc=0 (closure.py check --partial over those 40 recordings at this tree, the four missing inert_reads added).
part g: PASS (carried from a077656d): card rc=0 (cardbatch-a077656d-short 54cbc71880); card_drift rc=0 (cardbatch-a077656d-short 54cbc71880); plan_view rc=0 (cardbatch-a077656d-short 54cbc71880); browser rc=0 (GitHub job 159968141706, this head).
part h: PASS (carried from a077656d): arch_score rc=0 (cardbatch-a077656d-short 54cbc71880); arch_score_head rc=0 (cardbatch-a077656d-short 54cbc71880).
part i: PASS (carried from eb4b1b79): instrument self-tests; parts e and i are one sweep, GitHub job 159932229198.

## Carried steps of required checks

- coverage rc=0 (GitHub job 159968141673 at a077656d)
- coverage-ratchet rc=0 (GitHub job 159968141673 at a077656d)
- env-matrix rc=0 (GitHub job 159967383013, at a077656d)
- wave-script rc=0 (GitHub job 159967383069, at a077656d)
- policy-docs rc=0 (GitHub job 159967383124, at a077656d)
- typing rc=0 (GitHub job 159968141695, at a077656d)
- briefs rc=0 (GitHub job 159967382914, at a077656d)
- arch-instrument rc=0 (at a077656d: arch_score rc=0 (cardbatch-a077656d-short 54cbc71880); arch_score_head rc=0 (cardbatch-a077656d-short 54cbc71880))
- structure rc=0 (GitHub job 159932715356 at eb4b1b79, in fast 2/4)
- policy_lint rc=0 (the policy-docs line above)
- mutation rc=0 (a1aa at a077656d: mutation_table --scope changed --base 88b4b398 --max 0, empty pool, MUTATION TABLE PASSED; 474 unpinned, cap 779; no mutant run; the new commit changes no production file)

## Outside the required checks

- tests / replay at a077656d, job 159968141684: install-away.json loop_cpu_ratio 0.2731, budget 0.2503.
- tests / nightly-status, job 159967382920: reads main's scheduled nightly, not this head.

## Why each carried part carries

This head is a077656d plus one commit that changes tests/closures.json (four inert_reads entries for tests/doc_claims.py) and tests/closure.py (the same four names in INERT_EXCEPT). By tests/closures.json only class_ratchet, doc_claims and entities read either file; they ran again at this head, above. closures at a077656d failed on exactly those four entries, which this head adds.

From the tree the eb4b1b79 jobs tested to a077656d's tree, 15 files changed (the merge of 88b4b398 and one hunk in tests/card.mjs); every script reading one of them ran again at a077656d or is one of the three above. No file under custom_components/ changed.
