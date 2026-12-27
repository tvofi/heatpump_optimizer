Production Batch L joins two independently reviewed changes cleanly onto `origin/main` (`0e3e1740ef6ed58f5418322dc091dc8d2911876d`), including the merge resolution commit `27931bdc69892d773eb1996eb0d4f12fe089a0ec` on top of the previous head `d0eadbba678e4ec26eb88795badd408e18e085e0`.

| item | reviewed sha | merged by | its body | its review verdict |
|---|---|---|---|---|
| r12-owner-night-minimum | `65915c84f67f2ae80e7391d7568ed12ae9401b5a` | `6e0cb3225c8` | `handoff-wip/r12-owner-night-minimum-ready-body` at `8528a04d6f87` | `Fix review: merge` (0 blockers, review `2c28ee84`) |
| r12-move-m6-solve-frame | `970d61592115e71a85972ede2c91509a997b47a6` | `4e3a1ba0b0d` | `handoff-body/r12-move-m6-solve-frame-ready` at `80029391f59e` | `Fix review: merge` (0 blockers, review `89976f0a`) |

Included changes:
- **`R12-OWNER-NIGHT-MINIMUM` r2** (`65915c84f67f2ae80e7391d7568ed12ae9401b5a`, merged via `6e0cb3225c8`): adds the configurable `night_min_offset` setting (K, default `0.5`, range `0` to `3`, step `0.1`) across setup, options, and all six translation files, enforces `night_below_limit` when below the night limit while keeping daytime bounds and widening/holiday behaviour unchanged, and includes the behaviour-preserving line-count paydown in `config_flow.py`, `const.py`, `entry_config.py`, and `optimizer.py`. (The multi-zone solver wiring from `e5d941771290` is deferred until `R12-NZONE-SOLVER` lands on `main`.)
- **`R12-MOVE-M6-SOLVE-FRAME`** (`970d61592115e71a85972ede2c91509a997b47a6`, merged via `4e3a1ba0b0d`): wraps both solve paths in `custom_components/heatpump_optimizer/optimizer.py` in one shared `_framed` helper (parts A and B, bit-identical across 86 compared installs) and extends `tools/audit/classes/n_objective_as_money.py` to read a bill passed through a solve frame.
- **Budget recording** (`ca95dec7f83518adee7f3a8fca56046223bc9ba0`): records `module_excess_loc` `19716 -> 19713` (`-3` below the merged value, `-6` vs `4d5b96bb0133`).
- **Stale pin removal** (`62fecd61d35910f94c0f183e8c2fb89b603a8f65`): removes `tests/mutation_ledger/killed_by/entry_config.py/EntryConfig.from_mapping.BOOLOP.576e32d5.json`, invalidated when `65915c84f67f` folded the condition into a dict comprehension in `EntryConfig.from_mapping`.
- **Merge with `origin/main` (`0e3e1740ef6ed58f5418322dc091dc8d2911876d`) and CI red fixes** (`27931bdc69892d773eb1996eb0d4f12fe089a0ec`):
  - Resolves `tests/features_plan.py` by keeping both `R12-CLASS-CLOSE-PRODUCT part 2` (from `origin/main`) and `R12-MOVE-M6-SOLVE-FRAME` (from Batch L), zero top-level symbol collisions.
  - Accepts `ledger_merge.py` resolutions for `tests/structure_budgets.json` (verified exact across all 25 metrics by `tests/structure.py`) and `tests/closures.json` (retaining `dev/audit/harnesses/r12_solve_frame_ab.py` in `inert_reads`).
  - Moves the 97 `R12-OWNER-NIGHT-MINIMUM` checks out of `R12-SEAM-modes` in `tests/features_model.py` (restoring `tests/features_model.py` byte-identically to `origin/main`) into their own `plan`-seam section in `tests/features_plan.py`, resolving the `features_freeze` seam-home failure.
  - Claims the 5 additive `night_min_offset` leaves in `config_flow` inside `tests/golden/claimed_drift.txt` (`_initial.temperature.night_min_offset`, `comfort.band.fields.night_min_offset`, `_seeded.comfort.band.fields.night_min_offset`, and `find_setting.setting.config.options` bare `227 -> 228` and seeded `263 -> 264`).

Excluded from Batch L:
- `R12-OWNER-DISINFECTION-CYCLE` (`32a6b5352b1548b11842b19bd84642a1241e1fd3`): excluded because `tests/closure.py no-copies` fails on two new production symbol names that collide with test definitions (`legionella_notices.unreachable` vs `tests/features.py`, and `tank_memory._seeded` vs `tests/finite_boundary.py:1239`).
- `R12-SIMPLIFY-P09` r2 (`a0043a2753906462065ee0d798c45212ae59ec54`, `Fix review: merge`, 0 blockers, review `fe34202d`): excluded because merging it after `970d61592115` conflicted on `custom_components/heatpump_optimizer/optimizer.py`.

Protected files (`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/card_claimed_drift.txt`) are byte-identical to `origin/main` (`0e3e1740ef6ed58f5418322dc091dc8d2911876d`).

## Approval

No policy files are changed by `origin/main...HEAD`. Every budget change in `tests/structure_budgets.json` against `origin/main` (`0e3e1740ef6ed58f5418322dc091dc8d2911876d`) moves downward (`class_excess_loc` `15335 -> 15234`, `duplication_copies` `1 -> 0`, `module_excess_loc` `19661 -> 19655`). Zero metrics are raised.

## Head

`27931bdc69892d773eb1996eb0d4f12fe089a0ec` merges `origin/main` (`0e3e1740ef6ed58f5418322dc091dc8d2911876d`) into the previous PR head `d0eadbba678e4ec26eb88795badd408e18e085e0` (whose authored code head was `62fecd61d35910f94c0f183e8c2fb89b603a8f65`, plus `dev/programme/delivery/4964.md`), resolves `tests/features_plan.py`, moves the `R12-OWNER-NIGHT-MINIMUM` checks to `tests/features_plan.py`, and claims the 5 additive `config_flow` leaves in `tests/golden/claimed_drift.txt`.

`27931bdc69892d773eb1996eb0d4f12fe089a0ec`

## Unpinned sites

10 added unpinned entries reported by `python3 -I tools/pr/ci_predict.py --base origin/main` at `27931bdc69892d773eb1996eb0d4f12fe089a0ec` (against `origin/main` `0e3e1740ef6ed58f5418322dc091dc8d2911876d`):
- `custom_components/heatpump_optimizer/comfort_band.py:199 BOOLOP` — pending CI mutation-autofix (`if (night_limit is not None and day < minimum) or day > maximum:`)
- `custom_components/heatpump_optimizer/comfort_band.py:199 CMP_BOUND*2` — pending CI mutation-autofix (`if (night_limit is not None and day < minimum) or day > maximum:`)
- `custom_components/heatpump_optimizer/comfort_band.py:199 GUARD_OFF` — pending CI mutation-autofix (`if (night_limit is not None and day < minimum) or day > maximum:`)
- `custom_components/heatpump_optimizer/comfort_band.py:210 BOOLOP` — pending CI mutation-autofix (`if night_limit is not None and night < night_limit <= COMFORT_TEMP_NIGHT`)
- `custom_components/heatpump_optimizer/comfort_band.py:210 CMP_BOUND*2` — pending CI mutation-autofix (`if night_limit is not None and night < night_limit <= COMFORT_TEMP_NIGHT`)
- `custom_components/heatpump_optimizer/comfort_band.py:210 GUARD_OFF` — pending CI mutation-autofix (`if night_limit is not None and night < night_limit <= COMFORT_TEMP_NIGHT`)
- `custom_components/heatpump_optimizer/comfort_band.py:220 CMP_BOUND` — pending CI mutation-autofix (`elif night > maximum:`)
- `custom_components/heatpump_optimizer/comfort_band.py:220 GUARD_OFF` — pending CI mutation-autofix (`elif night > maximum:`)
- `custom_components/heatpump_optimizer/entry_config.py:453 BOOLOP` — pending CI mutation-autofix (`for f in fields(cls) if f.metadata and f.name in merged}`)
- `custom_components/heatpump_optimizer/optimizer.py:3070 CLAMP_DROP*2` — pending CI mutation-autofix (`floor = max(floor, min(ECONOMY_ABSOLUTE_FLOOR, self.unwidened_min_temp -`)

## Mutation proof

Each member carries its own reviewed mutation proof in its linked body ref (`handoff-wip/r12-owner-night-minimum-ready-body` at `8528a04d6f87` and `handoff-body/r12-move-m6-solve-frame-ready` at `80029391f59e`), independently reviewed with zero blockers (`2c28ee84` and `89976f0a`). Batch-level verification run at the merged tree `27931bdc69892d773eb1996eb0d4f12fe089a0ec` (against `origin/main` `0e3e1740ef6ed58f5418322dc091dc8d2911876d`):
- `python3 -I tests/structure.py`: `STRUCTURE RATCHET PASSED` (`rc=0`; all 25 metrics exact, `class_excess_loc=15234`, `duplication_copies=0`, `functions_cc_over_15=23`, `inherited_excess_loc=765`, `max_class_loc=6558`, `module_excess_loc=19655`, `seam_cut_total=398`).
- `features_freeze.tree_refusals()`: `[]` (all three tail sections in `tests/features_plan.py` report seam home `plan`).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 659 GUARD PIN CHECKS PASSED` (`rc=0`).
- `python3 -I tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines` (`rc=0`).
- `python3 -I tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok` (`rc=0`).
- Targeted execution of `R12-MOVE-M6-SOLVE-FRAME` (6 checks) and `R12-OWNER-NIGHT-MINIMUM` (11 checks) extracted from `tests/features_plan.py`: `ALL 17 TARGETED SECTIONS PASSED` (`rc=0`).
- `python3 -I tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 0e3e1740ef6e (a data-file read is not seen)` (`rc=0`; 10 unpinned sites listed under `## Unpinned sites`).
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref HEAD --commits HEAD --over origin/main`: `rc=0`.
- `py_compile` on all 13 changed Python files and JSON parse on all 10 changed JSON files: `rc=0`; `night_min_offset` appears 4 times in `strings.json` and all 6 translation files; `git diff origin/main -- tests/features_model.py` is empty.

## Null control

On `origin/main` (`0e3e1740ef6ed58f5418322dc091dc8d2911876d`), `tests/structure_budgets.json` reads `class_excess_loc=15335`, `duplication_copies=1`, and `module_excess_loc=19661`, `tests/golden/config_flow.json` lacks `night_min_offset` (bare `find_setting` options len `227` vs `228`, seeded `263` vs `264`), and `dev/audit/harnesses/mutant_guard.py:193` is unchanged from `e1d4ff6046` (pre-existing alerts 89 and 90). On `d0eadbba678e`, `tests/entities.py` failed `features_freeze` with `tests/features_model.py holds span 'R12-SEAM-modes: away floors, and the recovery sized to the return (#4430, #4438, #4727)', whose home is tests/features_plan.py`, and `tests/env_drift.py --all` failed with `1 UNCLAIMED DRIFT(S)` (`config_flow`, 5 leaves).

## Figures

none

## Red checks

- `code-scanning alert 89 (py/redos)`: pre-existing open alert on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex, introduced in `e1d4ff6046` / `#4635, #4636`). Untouched by PR #4964 (`git diff origin/main -- dev/audit/harnesses/mutant_guard.py` is empty). Out of scope here; tracked on `main`.
- `code-scanning alert 90 (py/redos)`: pre-existing open alert on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex, introduced in `e1d4ff6046` / `#4635, #4636`). Untouched by PR #4964 (`git diff origin/main -- dev/audit/harnesses/mutant_guard.py` is empty). Out of scope here; tracked on `main`.
- `tests / fast (3.14, 1/4)` at `d0eadbba67`: `tests/entities.py` failed `tests/features.py keeps the freeze` because the 97 `R12-OWNER-NIGHT-MINIMUM` lines inside `R12-SEAM-modes` in `tests/features_model.py` tipped that span's home to `plan`. Fixed at `27931bdc6989` by moving those checks into their own `plan`-seam section in `tests/features_plan.py`; `features_freeze.tree_refusals()` now returns `[]`.
- `tests / fast (3.14, 2/4)` at `d0eadbba67`: `tests/env_drift.py --all` failed on 1 unclaimed drift (`config_flow`: 5 additive leaves for `night_min_offset`). Fixed at `27931bdc6989` by claiming `config_flow` in `tests/golden/claimed_drift.txt`; `tests/env_drift.py --claims-only origin/main` passes.
- `tests / mutation` at `d0eadbba67` / `27931bdc6989`: 10 added unpinned site(s) listed under `## Unpinned sites` (pending CI `mutation-autofix`).
- `tests / mutation-autofix` at `d0eadbba67`: exited `skip-measure-failed` (the repair did not happen while `fast (1/4)` and `fast (2/4)` were red); to be re-run by CI once `27931bdc6989` is pushed.
- `tests / replay` at `d0eadbba67`: `install-away.json: cycle_cost` (`cpu_ratio 1088` over `1065`, `loop_cpu_ratio 0.3159` over `0.2503`) and `synthetic-dhw-only.json: cycle_cost` (`loop_cpu_ratio 0.2262` over `0.1838`); non-blocking in `gate`, budgets intentionally not raised, to be observed on the fresh run at `27931bdc6989`.
- `tests / nightly-status` at `d0eadbba67`: `NIGHTLY FAILED: slow failed last night` (pre-existing nightly workflow status outside this PR; subsequent `nightly.yml` runs on `main` including `0e3e1740ef6ed58f5418322dc091dc8d2911876d` concluded `success`).

## Forward-carry

- `custom_components/heatpump_optimizer/optimizer.py`: reconcile `batch-d-solver` (`8846b9404f`) with `_framed` when batch D lands (`_start_anchor`, `_zone_walk`, `unpriced_space`). Carry: dismissed: batch D is unmerged on `origin/main`
- `custom_components/heatpump_optimizer/optimizer.py`: space path settles the shipped draw while billing the received draw under a learned approach (part C, kept out of `R12-MOVE-M6-SOLVE-FRAME` to preserve bit-identical behaviour). Carry: dismissed: pending confirmation for part C

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
