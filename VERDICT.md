Fix review: merge 3d198e82409a4298ae50f4a0cec80006f777d780

bus-nonce: e1b03be957403b6d38365bd0ca2f7c2e

## Block

none

## Findings

none

## Evidence

- Round 3, a delta review (fix-review.md step 12) over the round-2 merge verdict `Fix review: merge 87b5ab3778df64dedc774634aa974986a3cbfd1a` (Block: none, Findings: none). `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty. `review_carry.py` prints `FRESH-REVIEW` over 6 branch-only commits (`c6aa39125`, `037a117ad`, `abcddcff6`, `de5d1d029`, `b0906b327`, `3d198e824`).
- Production delta: none. `process_plant.py`, `services.py`, `services.yaml`, and `www/heatpump-optimizer-card.js` are byte-identical between `87b5ab3778` and `3d198e8240`; `strings.json` and `translations/*.json` carry only `origin/main` edits (`{external_offer}` removal in `scenario_savings`). Because no `custom_components/` line changed on this branch, review scope does not widen past the delta.
- Delta commits inspected:
  - `c6aa39125` / `037a117ad` / `b0906b327`: merges #4333 (`0965c05c02`, now an ancestor of `origin/main`) and `origin/main` (`13ff53f9b9`). The 7 `tests/mutation_ledger/killed_by/flow_lift.py/` pins match `origin/main` (0-line three-dot diff).
  - `abcddcff6`: drops `tests/mutation_ledger/killed_by/services.py/handle_apply_topology.{BOOLOP,GUARD_OFF}.422679de.json`, whose guard (`if plumbing and key != valve_store.PLUMBING_LAYOUT:`) moved into `_refuse_plumbing`, where all 3 sites are pinned (`640b7b03` BOOLOP/GUARD_OFF, `9205411f` GUARD_OFF). Confirmed in CI `tests / mutation` (job 156591734742): `594 unpinned site(s) of 10706 candidate sites ... the ledger agrees with the deterministic inventory`, `PIN RE-VERIFICATION: 2 reproduced, 0 not reproduced, 4 not re-verified`, `MUTATION TABLE PASSED`.
  - `3d198e824` (`ci: re-record closures`, bot): adds `"tests/plant_cells.py"` to `closures["tests/class_ratchet.py"]` in `tests/closures.json` (required by `tests/class_ratchet.py`, newly merged from `origin/main`) and updates recorded runtimes in three `tests/closures_recorded/` JSON files (`rc: 0`). Earned, not gamed (step 14).
- Hygiene and mergeability (steps 4, 5, 13): `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/claimed_drift.txt` are untouched three-dot (0 paths). `tests/golden/card_claimed_drift.txt` carries `claims-for: 10.4.22` matching `VERSION`. `python3 tests/env_drift.py --claims-only origin/main` prints `claims hygiene: origin/main ok`. `git merge-tree --write-tree origin/main 3d198e82409a4298ae50f4a0cec80006f777d780` exits 0 (`LEDGER-MERGE: resolved tests/closures.json`).
- Scoped local runs at `3d198e82409a4298ae50f4a0cec80006f777d780` (evidence in `evidence/delta_checks.txt`):
  - `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 842 FEATURE CHECKS (surface) PASSED`.
  - `PYTHONPATH=tests/hastub python3 tests/plant_cells.py`: 954 cells.
  - `PYTHONPATH=tests/hastub python3 tests/plan_view.py`: `plan reason codes, price provenance and slot energy OK`.
  - `node tests/card.mjs`: `ALL CARD CHECKS PASSED`.
  - `node tests/card_drift.mjs origin/main`: `card_drift: 49 state(s) moved and claimed, 1 identical`.
  - `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 476 checks PASSED`.
  - `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
  - `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- Live head and CI (steps 11, 12): `gh pr view 4359` confirms head `3d198e82409a4298ae50f4a0cec80006f777d780` (`OPEN`). `merge_train.py classify 3d198e82409a4298ae50f4a0cec80006f777d780 --pr 4359` prints `GREEN 3d198e82409a4298ae50f4a0cec80006f777d780 pending: none red: none`. Every owed check (`gate`, `pr-contract`, `budget-raise-gate`, `arch-score`, `tests / mutation`, `tests / closures`, `tests / closure-scope`, `tests / coverage`, `tests / coverage-ratchet`, `tests / fast (3.14, 1..4/4)`, `tests / browser`, `tests / typing`, `tests / briefs`, `tests / arch-instrument`, `governance/*`, `codeql/*`, `hassfest`, `validate-hacs`) is `success`. Only non-owed `tests / nightly-status` (outside `merge_train.py owed-reds`) is `failure`.

RESULT round=3
RESULT head=3d198e82409a4298ae50f4a0cec80006f777d780
RESULT production_delta_files=0
RESULT features_surface_passed=842
RESULT doc_claims_passed=476
RESULT card_drift_moved_claimed=49
RESULT card_drift_identical=1
RESULT owed_reds=0
