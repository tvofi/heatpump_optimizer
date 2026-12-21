Fix review: merge 3fa62434a29811741e37e495961045ca9c05f380
Note: head-moved: refs/pull/4810/head advanced to 5c5391b4f1ebef3ed64fb46101c59ab3c4c050fe (ci: merge main, merging 4072139c8cb1f05cfc2ace301f30505fb5439fb0 / PR #4812); merge-tree output matches 5c5391b4f1^{tree} (LEDGER-MERGE resolved tests/structure_budgets.json), and tools/audit/seat/review_carry.py 3fa62434a29811741e37e495961045ca9c05f380 5c5391b4f1ebef3ed64fb46101c59ab3c4c050fe --main refs/remotes/origin/main outputs CARRY.
Note: ci-pending: 3fa62434a29811741e37e495961045ca9c05f380 has no check-runs (superseded by 5c5391b4f1ebef3ed64fb46101c59ab3c4c050fe, where prelude and cancel-superseded were queued at read time; Dependabot auto-merge reported startup_failure on 3fa62434a29811741e37e495961045ca9c05f380).
Note: red-check: on prior head 4c7418a5b6ef654ce57844de85cb0af535814604, tests / fast (3.14, 4/4) (job 157157317436) failed only the 12 dev/audit/rounds/round4/D6/claims.py checks fixed at 3fa62434a29811741e37e495961045ca9c05f380; tests / replay (job 157157317542) failed 1 of 225 checks (synthetic-dhw-only.json cpu_ratio 2.383 over budget 2.274 on re-measure); governance / env-matrix (job 157155452447) failed since-ref empty-window check on merged PR #4795; tests / nightly-status (job 157155451899) reported prior main dispatch 50715060230 at 924c213.
Note: harness-headers-cpu-bound: local tests/harness_headers.py passed 111 of 112 checks (all 14 dev/audit/rounds/round4/D6/claims.py checks passed, cpu=5.2s of 60s bound); the sole local failure was dev/audit/rounds/round4/D7/sysid_estimator_frontier.py cpu=241.9s vs 240s (50% headroom of 480s bound), untouched by PR #4810, with exit 0 and all RESULT checks matching header.
Note: pr-body-red-checks: PR #4810 body ## Red checks still attributes 0fb23b749921d5eaeb5a161235e48d43770d2905's coverage-ratchet failure to pre-existing modules; tests / coverage and tests / coverage-ratchet passed on 4c7418a5b6ef654ce57844de85cb0af535814604 after Round 2 updated tests/features.py.
Note: local-origin-main-ref: refs/heads/origin/main in the review clone points to 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2 while refs/remotes/origin/main points to 31b63d0796e6b83e789fcedcfc744ad2de0c8125 (matching remote refs/heads/main); merge-base with both is 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2.

Round: 3
PR: #4810 (fix/r12-seam-dead-state)
Head: 3fa62434a29811741e37e495961045ca9c05f380
Previous head: 4c7418a5b6ef654ce57844de85cb0af535814604
Merge-base: 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2
Remote main: 31b63d0796e6b83e789fcedcfc744ad2de0c8125 (role contract delta empty)
Issue: #4674

Delta verification (4c7418a5b6ef654ce57844de85cb0af535814604...3fa62434a29811741e37e495961045ca9c05f380):
- `06169bdc30` merges `origin/main` (`80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`) into `4c7418a5b6ef654ce57844de85cb0af535814604`; `git merge-tree --write-tree` matches `06169bdc30^{tree}` (`CLEAN_MATCH`, `evidence/delta_and_merges.txt`).
- `3fa62434a29811741e37e495961045ca9c05f380` changes 1 line in `dev/audit/rounds/round4/D6/claims.py:623`: `for _step in OPTIONS._MENU_LABELS:` -> `for _step in [p.step for p in config_flow._OPTION_PAGES]:`.
- Parity confirmed against merge-base `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`, where `_MENU_LABELS = {page.step: page.label for page in _OPTION_PAGES}`; `HEAD` has 29 unique `_OPTION_PAGES` steps (0 duplicates).
- Scan of `dev/audit/rounds/round4/D6/*.py` (`REGISTER_DIRS`) found zero remaining references to any deleted symbol (`D6_SCAN_CLEAN=True`, `evidence/parity_and_carry.txt`).
- Role contract diff (`git diff 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2...31b63d0796e6b83e789fcedcfc744ad2de0c8125 -- dev/governance/roles/`): empty.

Checks run at 3fa62434a29811741e37e495961045ca9c05f380:
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`: exit 0 (`claims_extracted=125`, `claims_checked=125`, `claims_true=123`, `claims_false=0`, `claims_stale=0`, `claims_unverifiable=2`; `arch_modules_on_disk=129`, `arch_map_listed=129`, `arch_map_missing=0`, `arch_map_phantom=0`, `ha_importers_unnamed=0`, `config_defaults_compared=104`, `config_ranges_compared=110`; `evidence/claims_py.txt`).
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: 111 of 112 checks passed; all 14 `dev/audit/rounds/round4/D6/claims.py` checks passed (`cpu=5.2s of the 60s bound`); sole failure `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` CPU headroom (`cpu=241.9s against 240s`, exit 0, all RESULT checks matched; `evidence/harness_headers.txt`).
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`, 21 metrics at budget, `recorded_at 8178ae9f363a`; `evidence/local_checks.txt`).
- `python3 tests/env_drift.py --claims-only 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`: exit 0 (`claims hygiene: 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2 ok`; `evidence/local_checks.txt`).
- `python3 tools/audit/seat/ref_privacy.py --check --ref HEAD`: exit 0 (`34 file(s) with a push site, 13 guarded, 145 line(s) added since 80bd02f88e8a judged, 0 refused`; `evidence/local_checks.txt`).
- `python3 tests/closure.py no-copies`: exit 0 (`closure: no test file defines a symbol production also defines`; `evidence/local_checks.txt`).
- `python3 dev/audit/harnesses/features_freeze.py --check`: exit 0 (`FEATURES FREEZE: HOLDS (0 refusal(s))`; `evidence/parity_and_carry.txt`).
- Untouched relative to merge-base `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`: `VERSION` (`11.0.0`), `custom_components/heatpump_optimizer/manifest.json` (`11.0.0`), `RELEASE_NOTES.md` (`## v11.0.0`), `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt` (`evidence/delta_and_merges.txt`, `evidence/parity_and_carry.txt`).
- `git merge-tree --write-tree refs/remotes/origin/main HEAD` (`31b63d0796e6b83e789fcedcfc744ad2de0c8125`): exit 0 (`LEDGER-MERGE: resolved tests/structure_budgets.json`, tree `dec6106e7e811dd948f5a18c2b1cc13c27b0e7b85d68c2`; `evidence/local_checks.txt`).
- `git merge-tree --write-tree 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2 HEAD`: exit 0 (tree `a33795dc30ab1aae3ef1c86f37ae36a0b77d8f0f`; `evidence/local_checks.txt`).

RESULT claims_extracted=125
RESULT claims_checked=125
RESULT claims_true=123
RESULT claims_false=0
RESULT claims_stale=0
RESULT claims_unverifiable=2
RESULT structure_ratchet=PASS
RESULT env_drift_claims_only=PASS
RESULT ref_privacy_check=PASS
RESULT closure_no_copies=PASS
RESULT merge_tree_origin_main=CLEAN
RESULT review_carry_to_5c5391b4=CARRY

Fix review: merge 3fa62434a29811741e37e495961045ca9c05f380
