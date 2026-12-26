Fix review: merge cdaeb4177763778e7c8b862500200e83d39277a0
pending-ci: gate

Delta review (round 1) of `refs/heads/handoff-wip/r12-batch-tools-2` at head `cdaeb4177763778e7c8b862500200e83d39277a0` against base `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`), from a detached full (non-shallow) checkout. Only the 3 `NEEDS-REVIEW` commits were reviewed; the 4 verdicted members (`202f187b`, `30d0087e`, `c9110dfb`, `c8b3cb4a`) already passed `batch_build.py check`.

## Reviewed commits

1. `b42056ea7e64bbd5c5b64c5b435c15ec55ce8288`: adds 5 lines to `dev/programme/RULINGS.md` (lines 557-561) recording the owner's 2026-12-26 ruling on batch D2 verbatim with parenthetical orchestrator reading. File is classified inert (`closure.is_inert == True`) and is not policy (`CLAUDE.md`). No host paths, opinions, or policy edits.
2. `21c6d55bef9ac89d06971e157bbc7f08c8f5f348`: merges `c8b3cb4a9fdd0a003dc1cb71701b70428279814a` into `c56d30d3f0` (merge base `bb113e71a625d0147772f1ef50977e09192b802e`, `v11.3.0`).
   - `custom_components/heatpump_optimizer/store.py` is identical to `c8b3cb4a9f`.
   - `custom_components/heatpump_optimizer/store_schema.py` differs from `c8b3cb4a9f` by exactly 1 line at line 561, porting `"idle"` into `"log/#/planned"` (`choices=("dhw", "space", "both", "idle")`). Confirmed against `bb113e71..c56d30d3 -- store.py` (which held only that 1-line change) and verified at runtime: `store_schema.admitted("pump_duty", {"log": [{"planned": "idle"}]})` is `True`, `off_domain("hpo_pump_duty", {"log": [{"planned": "idle"}]})` is `[]`, and `"bogus"` yields `["log/0/planned"]`.
   - Of the 16 other overlap files between `bb113e71..c56d30d3` and `bb113e71..c8b3cb4a`, 15 match `git merge-file` byte-for-byte (`accuracy.py`, `coordinator.py`, `debugger.py`, `ledger.py`, `payload.py`, `docs/architecture.md`, `tests/closures.json`, `tests/debug_collect.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/features.py`, `tests/features_inputs.py`, `tests/features_model.py`, `tests/features_surface.py`, `tools/ci/selftest_closures.json`); `tests/structure_budgets.json` resolves `module_excess_loc` to `19719` (`19791 + (19720 - 19791) + (19790 - 19791)`), matching `tests/structure.py` (`19719 <= 19719`).
   - `dev/governance/dimensions/D15.md` line 24 updates `store.DOMAINS` to `store_schema.DOMAINS` (`store._sanitize` remains in `store.py`). Identical to `c8b3cb4a9f`; mandate `7995383668` is recorded as current in `dev/programme/RULINGS.md:27` (scope `all`).
   - Unmerged ancestor `bee65f63dc89236c981610813abc9e9b350405c3` (P05): zero conflict markers across `custom_components/`, `dev/`, `docs/`, `tests/`, `tools/`; merges `f44e9d070e` and `b16bd07d40` carry clean release metadata and claims (`VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, and `tests/golden/card_claimed_drift.txt` are byte-identical between `d8f38327b872` and `cdaeb4177763`). All removals in `2e1b06b0c7` (`worker_pipe.py` `REPLY_FRAME_MAX_BYTES` and non-descriptor arms, 92 lines in `tests/worker_deadlines.py`, `store.py` `_incomplete` / `Domain.required` / CSV `_bound_epoch` / `_LEARNER_SENSORS` / `_log_off_domain`) match `handoff-body/r12-simplify-p05` (`3ba1dd71c3`) and its `Fix review: merge` verdict on `refs/heads/probe/pre-simplify-p05-bee65f63-local` (`954075d98e`), and `c8b3cb4a9f` carries `Fix review: merge` on `refs/heads/probe/pre-move-m7-store-schema-c8b3cb4a-local` (`46d8493ca8`).
   - `DOMAINS` key comparison (`c56d30d3:store.py` vs `cdaeb417:store_schema.py` + `store.py`): only `draw/map_rows/start_min` left (moved to `draw_range._stored_map(data, now_min)` by P05); zero keys added.
3. `cdaeb4177763778e7c8b862500200e83d39277a0`: 100% rename `RESULT.md` -> `dev/audit/rca/R12-combi-plan-faults.md` (14,958 bytes, byte-equal to `21c6d55bef9a:RESULT.md`). `RESULT.md` is absent at repo root. `closure.is_inert("RESULT.md")` is `False`; `closure.is_inert("dev/audit/rca/R12-combi-plan-faults.md")` is `True`.

## Checks run (exact exit codes)

- `python3 tests/structure.py`: exit `0` (`STRUCTURE RATCHET PASSED`; `module_excess_loc 19719 <= 19719`, `seam_cut_total 400 <= 400`, all 25 budget metrics `ok`)
- `python3 tools/audit/check_scopes.py --repo .`: exit `0` (`ref=cdaeb4177763778e7c8b862500200e83d39277a0 seats=81`, `ok coverage tracked=23606 in_universe=2178 excluded=21428 unclassified=0`, `ok harness citations: 0`)
- `python3 tests/mutation_table.py --base d8f38327b872 --max 0`: exit `0` (`405 unpinned site(s) of 11735 candidate sites, 405 at the ratchet base d8f38327b87267b91f14ac81d5583ce166e986e0`; `MUTATION TABLE PASSED (empty pool)`)
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: exit `-1` (600 s timeout). Chained after `structure.py` and `check_scopes.py` it reached the `gate_lock` self-test; run standalone it reached the `nightly_ha` synthetic self-test block (`FAIL a13:currency`) with no unexpected failure observed. The diff against `d8f38327b872` changes 3 lines in `tests/entities.py` (`store_schema` import at line 1738, passed before `a3:roster`; `release_speed` import and `self_test() == 0` check, passed standalone below). Completion belongs to CI (`pending-ci: gate`).
- `PYTHONPATH=tests/hastub python3 tools/audit/operation_runner.py verify`:
  - without `--ledger`: exit `2` (`--ledger` is required)
  - `--ledger dev/audit/rounds/round12/product-reads/operation-symbols.json`: exit `0` (`VERIFIED dev/audit/rounds/round12/product-reads/operation-symbols.json sites=44`)
- `python3 -I tools/ci/selftest_scope.py select --base d8f38327b872`: exit `0` (`MODE: FULL -- every step runs (a gate file changed: ['.github/workflows/governance.yml', 'tools/ci/selftest_closures.json'])`; 145 gated steps; 65 steps also match the 100 non-gate changed files)
- `python3 -I tools/ci/selftest_scope.py static`: exit `0` (`145 gated step(s), 0 problem(s)`)
- Fast selftests run:
  - `python3 tools/audit/seat/batch_build_selftest.py`: exit `0` (`141 checks, 0 failed`)
  - `python3 tools/audit/seat/selftest_wiring.py --self-test`: exit `0` (`51 checks, 0 failed`)
  - `python3 -I tools/audit/seat/selftest_wiring.py --check`: exit `0` (`183 self-testing, 183 wired, 0 unwired`, `0 index gap(s)`)
  - `python3 -I tools/replay/release_speed.py --self-test`: exit `0` (`13 passed, 0 failed`)
  - `node tools/policy/rules_sync.mjs --check`: exit `0` (`RULES-SYNC ok`)
  - `python3 -I tools/audit/seat/loop_ledger.py --self-test`: exit `143` (SIGTERM timeout; left to CI `instrument-self-tests`)
- Additional checks:
  - `python3 tools/audit/enumerate.py d1-stores`: exit `0` (23 stores)
  - `git merge-tree --write-tree origin/main cdaeb4177763778e7c8b862500200e83d39277a0`: exit `0` (`6bba1af06406a533eb35d5a152ffef0946a1273a`)
  - `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/`: empty
  - `python3 -I tools/audit/seat/ref_privacy.py body-lines` on the diffs of `RULINGS.md`, `R12-combi-plan-faults.md`, `D15.md`: exit `0`

## Notes (non-blocking)

- Note: policy-gate: `dev/governance/dimensions/D15.md` line 24 changes `store.DOMAINS` to `store_schema.DOMAINS` (approved under mandate `7995383668`, scope `all`, per dispatch; `CLAUDE.md` requires owner approving review before merging policy paths).
  Carry: dismissed: mandate recorded in `RULINGS.md:27`; owner review gate applies at merge.
- Note: entities-timeout: `tests/entities.py` hit the 600 s tool timeout on this host (no unexpected failure seen before `a13:currency` synthetic self-test); `loop_ledger.py --self-test` hit exit `143`.
  Carry: dismissed: `pending-ci: gate`.
- Note: stale-text: 9 non-executed string literals under `tests/` still mention `store.DOMAINS`, matching M7 verdict note 1.
  Carry: dismissed: check-description and docstring strings only.
- Note: billed-total-str: `ledger.billed_total({"spot": "sek"})` raises `TypeError` on a bare string if called bypassing `store_schema.admitted` (pre-existing P05 edge case; `store_schema.admitted` rejects bare strings for receipt lines).
  Carry: dismissed: outside delta scope.
- Note: dispatch-template: the wrapper header listed fixer/handoff refs; the task section specifies verdict push to `refs/heads/probe/pre-batch-tools-2-cdaeb417-local`, which is the only ref pushed.
  Carry: dismissed: dispatch wrapper artifact.

## Not checked here

- Full `tests/entities.py` completion, `loop_ledger.py --self-test` completion, full `instrument-self-tests` (145 steps), and the full CI gate / mutation suite (`pending-ci: gate`).
- The 4 previously verdicted batch members were not re-reviewed beyond verifying the merge resolutions and P05 ancestor checks requested above.
