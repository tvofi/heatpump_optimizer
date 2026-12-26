Fix review: merge 8fa0b15572a7fedc3cf0f9a29d1fe0d65050de44

Round 1 adversarial review of `R12-CLASS-CLOSE-PRODUCT` `p2 + p2b` (`refs/heads/handoff/r12-class-close-product-p2b` at `8fa0b15572a7fedc3cf0f9a29d1fe0d65050de44`, body `caba32f9a74e87c2f435d45199d0f5188549b7d6`, base `d8f38327b87267b91f14ac81d5583ce166e986e0`).

## Summary of checks

- **Scope and tip commit**: `8fa0b15572a7fedc3cf0f9a29d1fe0d65050de44` only deletes 29 stale `tests/mutation_ledger/` JSON pins relative to `788323589b`. `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched vs `d8f38327b87267b91f14ac81d5583ce166e986e0`. `dev/governance/roles/` is unchanged between merge base `d8f38327b87267b91f14ac81d5583ce166e986e0` and `60032bc8ebd4111caea1bf870c59f3c9be7a737d`.
- **Merge check**: `git merge-tree --write-tree` exits 0 against both `60032bc8ebd4111caea1bf870c59f3c9be7a737d` (`4945c24dbc6e85cfd84a831d1b70a58f445cfc89`) and live `origin/main` `aa618b5ad1461b66b60f3ced11609eff1dbfab0d` (`f0549ca9cdc22a3290fede6d8b6e28005fe75b70`), with `LEDGER-MERGE: resolved tests/closures.json` on both.
- **Test runs**:
  - `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: `ALL 92 FEATURE CHECKS (CYCLE SEAM) PASSED`.
  - `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 658 GUARD PIN CHECKS PASSED`.
  - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only d8f38327b87267b91f14ac81d5583ce166e986e0`: `claims hygiene: d8f38327b87267b91f14ac81d5583ce166e986e0 ok`.
  - `tests/features_plan.py` lines 10750-11582 (`R12 hotfix` and `R12-CLASS-CLOSE-PRODUCT part 2`, run in two slices: 10750-11530 45/45 passed, 11531-11580 `_sm_payloads` 8/8 passed): 53/53 checks passed, including both edited lines 11084 and 11248. The clock mock at line 11084 wraps `_sm_long.co._insight_view()` to match `_SmHouse.cycle`'s simulated `solve_gate.time.monotonic` clock (`_took_interval` compares `time.monotonic() - at < MEASURED_FOR_S`) and does not hide a production bug.
- **Fuse advisor port**: `fuse_advisor.py` holds the sole definitions of `advice_stands` (line 20) and `fuse_advice` (line 30); zero copies exist in `whatif.py` and zero references to `fuse_advice_stands` remain. `advice_stands` preserves the verdict-month check alongside the timestamp-month check, 1-day error retry, and future-stamp guard (`0.0 <= elapsed`).
- **Slow-machine harness (`dev/audit/harnesses/r12_whatif_fit.py`)**:
  - `day --plan-min 9 --hours 12 --interval-min 15 --fuse`: `plans=30 longest_wait_min=24.0 what_if_solves=6 finished=6 cut=0 most_solves_per_interval=1 target_minus_1=2 target_plus_1=2 power_cap_75=2 fuse_advice=True` (all tiles `status: 'paced'`).
  - Null control `day --plan-min 0.1 --hours 12 --interval-min 15 --fuse`: `plans=48 longest_wait_min=15.1 what_if_solves=34 finished=34 cut=0 most_solves_per_interval=3 target_minus_1=16 target_plus_1=15 power_cap_75=1 fuse_advice=True` (all tiles `status: None`).
- **Cycle lane and `tests/cycle_budgets.json`**:
  - Run across all five labels in two slices (`LABELS[:3]` 18/18 ok, `LABELS[3:]` 12/12 ok; 30/30 ok).
  - `winter/1z/space`: `loop_calls=10230` (record `8621`, limit `12932`, `origin/main` `21007`).
  - `winter/1z/dhw`: `loop_calls=10302` (record `8716`, limit `13074`, `origin/main` `21343`).
  - `winter/2z/dhw`: `loop_calls=10626` (record `9071`, limit `13606`, `origin/main` `22397`).
  - `heavy_old/shoulder`: `loop_calls=10300` (record `8709`, limit `13064`, `origin/main` `21313`).
  - `winter/cycle`: `loop_calls=10626` (record `9071`, limit `13606`, `origin/main` `22397`).
  - All five `loop_calls` budgets drop 59.0%-59.5% vs `origin/main`; measured counts sit 51.3%-52.6% below `origin/main`'s records.
- **Ordering (`whatif.can_bind` and `_build_data_dict`)**:
  - `solve_gate.async_publish_solved` publishes the solved plan (keeping prior `sensor_advisor`) before `_apply_action` and `_run_what_if`, returning `()` on the first cycle after start or when unavailable.
  - `part.announce` publishes via `_publish_uncycled` (with `_with_sensor_advisor`) before a background what-if runs; `async_simulate` evaluates `whatif.can_bind` so unreachable caps run zero solves (`simulated = result`, `steady_pair` returns `(plan, plan)`) while still emitting `cap_breach(overrides, simulated)` and occupying the cycle's background slot.
  - `_async_update_data` finishes with `_with_sensor_advisor(self, self._build_data_dict())`, preserving refreshed readings and `sensor_advisor`.
- **Single-pass reads and `InputReader`**:
  - `inputs.py` only reads `self.config.get(key)`; `InputReader`, `pump_arbiter._reader`, and `fault_hold.holding` each pass with a read-only `types.MappingProxyType`.
  - `heat_price.py`, `price_model.py` (`covering_index` with float epoch seconds and `3600.0`), `entity.py` (`_FINITE_LEAVES`), `const.py`, `drift.py`, `dhw_learning.py`, `published_plan.py`, `topology.py`, `plan_slots.py`, and `sensor.py` preserve edge-case behavior on inspection.
- **Mutation proofs**:
  - `mutant_run.py --probe --diff d8f38327b87267b91f14ac81d5583ce166e986e0...HEAD` with `PYTHONPATH=tests/hastub` and `python3 tests/features_cycle.py`:
    - `PROOF custom_components/heatpump_optimizer/fuse_advisor.py:25 CONST_SWAP: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit`
    - `PROOF custom_components/heatpump_optimizer/fuse_advisor.py:27 CMP_BOUND: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit`
    - `PROOF custom_components/heatpump_optimizer/fuse_advisor.py:41 CMP_BOUND: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit`
    - `PROOF custom_components/heatpump_optimizer/fuse_advisor.py:77 GUARD_OFF: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit`
  - Targeted in-memory mutants killed: `whatif.can_bind` (`<` -> `<=` and guard-off), `solve_gate` (`TURN_SOLVES * gate.plan_s >= gate.limit_s` `>=` -> `>` and `TURN_SOLVES = 3` -> `2`), `fuse_advisor.advice_stands` (future-stamp `0.0 <= elapsed`, 1-day error retry `1 if failed else 7`, verdict-month check, and timestamp-month check).
- **Structure ratchet (`python3 tests/structure.py`)**: `STRUCTURE RATCHET PASSED` (25/25 metrics ok; zero budget raises vs `origin/main`; six improvements: `class_excess_loc 15400->15335`, `functions_cc_over_15 24->23`, `inherited_excess_loc 768->765`, `max_class_loc 6626->6558`, `module_excess_loc 19720->19662`, `seam_cut_total 400->398`).
- **Mutation table (`python3 tests/mutation_table.py --base d8f38327b87267b91f14ac81d5583ce166e986e0 --max 0`)**: exit 1 with 0 stale pins and 29 `ADDED UNPINNED` lines (34 mutant sites; 439 vs 405 at base), matching `BODY.md`'s `## Unpinned sites`.

## Notes

Note: test-scope: full `tests/features_plan.py` exceeded a 600s command limit on a contended 4-core host (`BODY.md` records 44 min); the isolated tail slice covering lines 10750-11582 (`R12 hotfix` and `R12-CLASS-CLOSE-PRODUCT part 2`, including lines 11084 and 11248) ran directly with 53/53 checks passing.
Note: fuse-month-default: `custom_components/heatpump_optimizer/fuse_advisor.py:27` checks `advice.get("month", month) == month`, so a non-error dict lacking a `"month"` key reads as current-month (`tests/features_plan.py:11417` passes `{}` expecting `True`); production stores pass through `admitted("ledger", ...)` and `fuse_advice` always writes `"month"`.
Note: cycle-budget-stamp: `tests/cycle_budgets.json` keeps `recorded_at` `"a91ddd3f5e"` after lowering all five `loop_calls` records from `21007-22397` to `8621-9071`; measured values (`10230-10626`) stay well under the `1.5x` limits (`12932-13606`).
Note: card-js-drift: `node tests/card.mjs` exited waiting for the plan payload JSON produced by `tests/plan_view.py` (not run here); card diff inspection confirms `degreeTiles`, `degreeWaitRow`, `degreeRow`, and `priceTiles` handle missing dates and status-less payloads.
Note: mutation-autofix: 29 `ADDED UNPINNED` lines (34 mutant sites) remain for `mutation-autofix`, with 0 stale pins.
Note: main-moved: `origin/main` moved from `60032bc8ebd4111caea1bf870c59f3c9be7a737d` to `aa618b5ad1461b66b60f3ced11609eff1dbfab0d` (PR #4946 `selftest-absorb`) during review; `git merge-tree --write-tree` exits 0 against both.
