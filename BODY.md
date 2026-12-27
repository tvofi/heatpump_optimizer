Production Batch L joins two independently reviewed changes cleanly onto `origin/main` (`4d5b96bb01332597d49d4138b425ee278c4b6766`), plus one downward-only `tests/structure_budgets.json` recording commit (`ca95dec7f83518adee7f3a8fca56046223bc9ba0`) and one stale mutation-ledger pin removal (`62fecd61d35910f94c0f183e8c2fb89b603a8f65`).

| item | reviewed sha | merged by | its body | its review verdict |
|---|---|---|---|---|
| r12-owner-night-minimum | `65915c84f67f2ae80e7391d7568ed12ae9401b5a` | `6e0cb3225c8` | `handoff-wip/r12-owner-night-minimum-ready-body` at `8528a04d6f87` | `Fix review: merge` (0 blockers, review `2c28ee84`) |
| r12-move-m6-solve-frame | `970d61592115e71a85972ede2c91509a997b47a6` | `4e3a1ba0b0d` | `handoff-body/r12-move-m6-solve-frame-ready` at `80029391f59e` | `Fix review: merge` (0 blockers, review `89976f0a`) |

Included changes:
- **`R12-OWNER-NIGHT-MINIMUM` r2** (`65915c84f67f2ae80e7391d7568ed12ae9401b5a`, merged via `6e0cb3225c8`): adds the configurable `night_min_offset` setting (K, default `0.5`, range `0` to `3`, step `0.1`) across setup, options, and all six translation files, enforces `night_below_limit` when below the night limit while keeping daytime bounds and widening/holiday behaviour unchanged, and includes the behaviour-preserving line-count paydown in `config_flow.py`, `const.py`, `entry_config.py`, and `optimizer.py`. (The multi-zone solver wiring from `e5d941771290` is deferred until `R12-NZONE-SOLVER` lands on `main`.)
- **`R12-MOVE-M6-SOLVE-FRAME`** (`970d61592115e71a85972ede2c91509a997b47a6`, merged via `4e3a1ba0b0d`): wraps both solve paths in `custom_components/heatpump_optimizer/optimizer.py` in one shared `_framed` helper (parts A and B, bit-identical across 86 compared installs) and extends `tools/audit/classes/n_objective_as_money.py` to read a bill passed through a solve frame. `ledgermerge` auto-merged `tests/structure_budgets.json`.
- **Budget recording** (`ca95dec7f83518adee7f3a8fca56046223bc9ba0`): records `module_excess_loc` `19716 -> 19713` (`-3` below the merged value, `-6` vs `origin/main` `19719`) and updates `recorded_at` to `4d5b96bb01332597d49d4138b425ee278c4b6766` via `python3 -I tests/structure.py --record`. Zero metrics were raised against `origin/main`.
- **Stale pin removal** (`62fecd61d35910f94c0f183e8c2fb89b603a8f65`): removes `tests/mutation_ledger/killed_by/entry_config.py/EntryConfig.from_mapping.BOOLOP.576e32d5.json`, invalidated when `65915c84f67f` folded the condition into a dict comprehension in `EntryConfig.from_mapping`.

Excluded from Batch L:
- `R12-OWNER-DISINFECTION-CYCLE` (`32a6b5352b1548b11842b19bd84642a1241e1fd3`): excluded because `tests/closure.py no-copies` fails on two new production symbol names that collide with test definitions (`legionella_notices.unreachable` vs `tests/features.py`, and `tank_memory._seeded` vs `tests/finite_boundary.py:1239`).
- `R12-SIMPLIFY-P09` r2 (`a0043a2753906462065ee0d798c45212ae59ec54`, `Fix review: merge`, 0 blockers, review `fe34202d`): excluded because merging it after `970d61592115` conflicted on `custom_components/heatpump_optimizer/optimizer.py`.

Protected files (`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, and `tests/golden/card_claimed_drift.txt`) are byte-identical to `origin/main`.

## Approval

No policy files are changed by `origin/main...HEAD`. Every budget change in `tests/structure_budgets.json` moves downward (`class_excess_loc` `15400 -> 15299`, `duplication_copies` `1 -> 0`, `module_excess_loc` `19719 -> 19713`).

## Head

`62fecd61d35910f94c0f183e8c2fb89b603a8f65`

## Unpinned sites

10 added unpinned entries (13 mutations; `267` vs `254` at `origin/main` `4d5b96bb01332597d49d4138b425ee278c4b6766`) reported by `python3 -I tests/mutation_table.py --scope changed --base origin/main --max 0` after removing the stale pin `576e32d5`:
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

Each member carries its own reviewed mutation proof in its linked body ref (`handoff-wip/r12-owner-night-minimum-ready-body` at `8528a04d6f87` and `handoff-body/r12-move-m6-solve-frame-ready` at `80029391f59e`), independently reviewed with zero blockers (`2c28ee84` and `89976f0a`). Batch-level checks run at `ca95dec7f83518adee7f3a8fca56046223bc9ba0` (code tree unchanged in `62fecd61d359`, which only deletes the stale ledger JSON):
- `python3 -I tests/structure.py`: `STRUCTURE RATCHET PASSED` (`rc=0`; `class_excess_loc=15299`, `duplication_copies=0`, `module_excess_loc=19713`, `functions_cc_over_15=24`, `functions_cc_over_25=6`, `seam_cut_total=400`, `recorded_at 4d5b96bb0133`).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 659 GUARD PIN CHECKS PASSED` (`rc=0`).
- `python3 -I tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines` (`rc=0`).
- `python3 -I tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok` (`rc=0`).
- `python3 -I tools/pr/ci_predict.py --base origin/main --only mutation` (at `62fecd61d359`): 0 stale pins, 10 added unpinned entries listed under `## Unpinned sites`.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref HEAD --commits HEAD --over origin/main`: `rc=0`.

Note: commit `ca95dec7f835` only lowers `module_excess_loc` (`19716 -> 19713`) and sets `recorded_at`; before that commit, `python3 -I tests/structure.py` exited `2` on `4e3a1ba0b0d` because the `-3` improvement was unrecorded.

## Null control

On `origin/main` (`4d5b96bb01332597d49d4138b425ee278c4b6766`), `tests/structure_budgets.json` reads `class_excess_loc=15400`, `duplication_copies=1`, and `module_excess_loc=19719`, and neither `65915c84f67f` nor `970d61592115` is an ancestor. On `4e3a1ba0b0d` (before the recording commit), `tests/structure.py` reported `module_excess_loc 19713` against budget `19716` (`-3`). On the excluded `32a6b5352b15` dry-run join, `tests/closure.py no-copies` exited `1` with two `COPY-CLAIMED` collisions (`legionella_notices.unreachable` and `tank_memory._seeded`).

## Figures

none

## Red checks

- `tests / mutation` at `62fecd61d359`: red by construction on the 10 unpinned site(s) listed under `## Unpinned sites` (pending CI mutation-autofix).

## Forward-carry

- `custom_components/heatpump_optimizer/optimizer.py`: reconcile `batch-d-solver` (`8846b9404f`) with `_framed` when batch D lands (`_start_anchor`, `_zone_walk`, `unpriced_space`). Carry: dismissed: batch D is unmerged on `origin/main`
- `custom_components/heatpump_optimizer/optimizer.py`: space path settles the shipped draw while billing the received draw under a learned approach (part C, kept out of `R12-MOVE-M6-SOLVE-FRAME` to preserve bit-identical behaviour). Carry: dismissed: pending confirmation for part C

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
