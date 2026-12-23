# RESULT resolve-seam-store-w1b

Merge commit: `c847c3bb95c0b6035aedb5236f538289f9684c7c` on `handoff-wip/r12-seam-store-on-w1b`.
Parents: `da7d20be5edd0dacec41f8c16ef4565ab7d79b22` (batch/r12-w1b), `caae4689662dfa20871d07952f6189991513ec95` (handoff/r12-seam-store); merge base `96384820e3c22d90f23537ab177ff84b990ac895`.
A pure merge, no code change of its own (inbox NOTE 1). At the start `probe/pre-seam-store-caae4689` was not on origin, so no `blocked` verdict was readable. NOTE 1 has since said a repair is likely (a peek race); it is not addressed here.

## Conflicts

| file | resolution |
|---|---|
| `store.py`, imports | wave: `STORED_VERDICTS` replaces `VERDICTS`; store: `stored_instant` added. Both kept |
| `store.py`, `DOMAINS` pump_duty `log/#/start`, `log/#/verdict` | store: `start` is `_AT._replace(ahead_told=True)`; wave: `verdict` choices are `STORED_VERDICTS`. Both kept, on one line |
| `tests/features_inputs.py` | each side appended sections at the end: wave (R12-SEAM-entry-config) first, then store (#4496, #4482) |
| `tests/features_model.py` | appended sections: wave first, then store (#4486) |
| `tests/features_surface.py` | appended sections: wave (R12-SEAM-entry-config, #4710) first, then store (#4480) |
| `tests/finite_boundary.py` | `_main` arms: wave `_solve_prices_are_finite`, then store `_unread_arm`, `_boundary_notes_arm`, `_kept_document_arm` |
| `tests/structure_budgets.json` | no textual conflict (the ledger driver merged it); re-measured with `tests/structure.py --record`: `class_excess_loc` 16326 (wave) to 16325. No number rises |

## Read back against both parents

For each of the 16 files both sides changed, the added and removed lines of base-to-parent were compared with those of other-parent-to-merge, in both directions.
All are identical but the `log/#/start` line above and the budget file. So the merge holds every line each parent added, every migration and every load.

- `store.py`, from the wave: the stored duty verdict set. From the store group: everything else (required keys, `epoch_s`, `ahead_told`, the bound, scrub warnings, save-back, unread block, `peek`, `async_replace`, `async_read_landed`).
- `coordinator.py`, `services.py`, `strings.json`, the six translations and `tests/entities.py` merged without conflict and pass the same comparison.

## Tests on `c847c3bb95c0`

| command | rc |
|---|---|
| `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=ed93672c04138000de371b57df5c5c09f228bab3 ./tests/run.sh` | 0 |
| `python3 tests/structure.py`, then `--record` | 0, 0 |
| `HASTUB_TZ=Europe/Stockholm python3 tests/dst_checks.py` (`features.py` drives it too) | 0 |
| `python3 -I tools/audit/enumerate.py --self-test`; `product_reads.py --self-test` (it runs the `operation_runner.py` controls) | 0; 0 |
| `node tools/policy/agreement.mjs --self-test`; `node tools/policy/policy_lint.mjs --self-test` | 0; 0 |

The gate is `MODE: SCOPED`, 43 scripts run, 1 scoped out. It runs every `tests/` script that #4851, #4857, #4842, #4853 and #4852 add or change, with `dst_checks.py` through `features.py`.
Also run alone, each rc 0: `finite_boundary`, `block_duty`, `config_flow_steps`, `manual_plan`, `guard_pins`, `doc_claims`, `wood_advisor`, `typing_ruler`.

## Finder harnesses on `c847c3bb95c0`

From `r12pre/find/D1-k2` and `D1-k3`, run at the repository root with `PYTHONPATH=tests/hastub:custom_components`. The files match the sha1s the store pull request's body gives.

| harness | rc | reading |
|---|---|---|
| `A/missing_key.py` | 0 | `setup_failed` 0, 0, 0; `load_raised` 0 in every arm printed |
| `A/boost_rearm.py` | 0 | `ahead.rearmed` 0 of 4 |
| `A/clock_ahead.py` | 0 | `room_history_rows_closed_arm` 8 (control 8); `stores_with_ahead_stamp_surviving` 1, the room ring, as at the parent |
| `B/tile_day_keys.py` | 0 | `failed_setups` 0 of 18 |
| `B/store_versions.py`, every store | 0 | escape, failed, overwritten 0; `unwarned` 4, all `scenario_offer`; `repeat` 4 |
| `B/v1_migrations.py 200` | 0 | `silent_drop` 0, `claimed_kept` 0, ledger arms 0 |
| `B/prev_release.py`, seeded at v11.0.5 | 0 | `prev_write_diff`, `prev_escapes`, `prev_cycle_failed` 0 |
| `A/store_fuzz.py --jobs 2 --stores accuracy,boost,manual_plan,off_restore,scenario_offer`, 200 mutants each | 0 | `silent` 0, 0, 0, 0, and 174 for `scenario_offer` |
| `A/store_fuzz.py --jobs 2 --n 40 --solve 2`, all 23 stores | 0 | escape, repeat, restart_fail, fenced 0; `silent` 37, all `scenario_offer` |
| k3 `ex2/failed_read_then_save.py` | 0 | `hours_lost_fault` 0, `samples_kept_fault` 40 |
| k3 `ex3/legionella_load_failure_overwrite.py` | 0 | `records_overwritten` 0, `persisted_age_days` 6.0 |
| k3 `ex4/room_history_lost.py` | 0 | `rows_after_injected` 113 (null 113) |

- `scenario_offer` is not clean in these harnesses, and is not new: `store_versions.py scenario_offer` reads the same four at `caae4689`, and the store body gives `silent=174` at both its ends, because the harness's setup never loads that store. `tests/finite_boundary.py` drives its loader and passes.
- `repeat`: the two `duty_switch` runs read the same at `caae4689`. The two `room_history` runs were not reached there before my 100 s cap, so they have no control.

## Runs that were not green, and why

- `store_fuzz.py` with the default arguments (200 mutants, all stores) and the first `v1_migrations.py` hit my own 1500 s cap (rc 124) with other runs sharing the machine. `v1_migrations.py` was rerun uncapped, rc 0. The full 200-mutant fuzz of all stores was not completed; the two fuzz rows above stand in for it.
- `dst_checks.py` run without `HASTUB_TZ` failed 8 of 161: my invocation, not the tree. A second attempt, on each parent without it, was stopped.
- `operation_runner.py --self-test` rc 2 (no such command). Bare `agreement.mjs` rc 1 (it wants a `--py-json` file).
- The machine was shared by several runs for most of the gate; `stress.py` and `harness_headers.py` ran alone.
- The gate log holds six `FAIL a3:` lines: planted inputs (`sensor.not_ours`, `sensor.x`) of a script that passes. No script failed.
