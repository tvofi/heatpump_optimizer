# Carry Audit: R12-OWNER-LEARNED-EDITS and R12-LEDGERED-SURVIVORS

nonce: 176b3e78

Measured refs:
- `origin/main`: `5316ce35843dce194572cc44c6ccf5796ab4b40a`
- `origin/handoff/r12-pr4952-r9f`: `f4c07fb250762703b5b09394260e68f88b897045` (no `r9g` ref on origin; `refs/pull/4952/head` is `e9ca040d11c0584f64a8ab40ba4daf24e1828943`, merging `f4c07fb250`)
- `origin/handoff/r12-pr4958-on-d2`: `6b73fcb2e20dc88a1a3705f803138b2d07da1545`
- Fix branch pushed: `refs/heads/handoff/r12-carry-learned-survivors` at `80036b54b16ad72223fd1d3c9f33137bfe7a77ff` (base `5316ce35843dce194572cc44c6ccf5796ab4b40a`, zero production files modified)

Ledger totals:
- `origin/main` (`5316ce3584`): `tests/mutation_survivors.json` = 218 open, `killed_by` = 10805, `survivor_triage` = 383, unpinned = 247 / 11827
- `origin/handoff/r12-pr4958-on-d2` (`6b73fcb2e2`): `tests/mutation_survivors.json` = 10 open, `killed_by` = 10817, `survivor_triage` = 449
- `handoff/r12-carry-learned-survivors` (`80036b54b1`): `killed_by` = 10806 (+1), `survivor_triage` = 382 (-1), unpinned = 247 / 11827

## R12-OWNER-LEARNED-EDITS (6 rows)

Roster carry (`dev/programme/rosters/wave-r12-groups.json`) covers points (a), (b), (c) for `#4926`, `#4927`, `#4928` plus `dev/audit/rca/R12-learned-setting-faults.md`.
RCA script run on `origin/main` `5316ce3584`:
`one zone: 40 settings reach the model, 10 readings are learned, 7 edits do not land: heat_pump_cop_nominal, house_heat_loss_coefficient, lower_floor_heat_loss, solar_heat_gain_coefficient, solar_orientation_factor, upper_floor_heat_loss, window_area` (same for two zones).
Blocker groups `R12-MOVE-M8-LEARNER-STATE` and `R12-OWNER-EMITTER-CONDUCTANCE` remain `in-progress` (`pr=None`) and are not merged on `origin/main`.
`#4952` `r9f` (`f4c07fb250`) only replaces the inline UA branch in `coordinator.py` with `params.house_heat_loss_base`; it does not touch `dhw_learning.py`, `services.py`, `fabric_learning.py`, `config_flow.py`, `sysid.py`, `_reanchor_heat_loss`, `solar_aperture`, or `cop_nominal`.

| Item | Disposition | Evidence |
|---|---|---|
| `#4926` (a) `dhw_cooling_rate` core fix | SHIPPED | Merged via `c933d1ed11` -> `d6800d4a3c` in PR `#4971` (`fix/r12-batch-n`). `dhw_cooling_rate` no longer fails in the RCA script on `5316ce3584` (8 -> 7); tests in `tests/features_model.py:12313-12430`. |
| `#4926` follow-up limits | DEFERRED | Recorded in `handoff-body/r12-owner-learned-edits-ready:BODY.md`: options page learned-value display (`config_flow.py`), pre-upgrade store/snapshot without `cooling_configured`, edited tank volume retaining prior rate, combi/swapped-sensor note. Not on `origin/main` or `#4952` `r9f`. |
| `#4927` (b) `house_heat_loss_coefficient`, `upper_floor_heat_loss`, `lower_floor_heat_loss` | BLOCKED | All 3 still fail on `5316ce3584` (1-zone and 2-zone); untouched by `#4952` `r9f`. Roster gates `#4927` on `R12-MOVE-M8-LEARNER-STATE` and `R12-OWNER-EMITTER-CONDUCTANCE`. Keep `_reanchor_heat_loss` law (#86) aligned across options page and `set_thermal_parameters`. |
| `#4928` (c) `window_area`, `solar_heat_gain_coefficient`, `solar_orientation_factor` | BLOCKED | All 3 still fail on `5316ce3584` (1-zone and 2-zone); untouched by `#4952` `r9f`. Roster gates `#4928` on `R12-MOVE-M8-LEARNER-STATE` and `R12-OWNER-EMITTER-CONDUCTANCE`. |
| RCA sibling `heat_pump_cop_nominal` (no issue) | OPEN | Fails on `5316ce3584` (1-zone and 2-zone); untouched by `#4952` `r9f`. No issue filed per RCA doc. |
| RCA countermeasure (P2 options-edit census check) | BLOCKED | Absent from `origin/main` and `#4952` `r9f`. Red on `main` until `#4927`, `#4928`, and `heat_pump_cop_nominal` are fixed or allow-listed. |

## R12-LEDGERED-SURVIVORS (17 carries, 0-based)

| Carry | Scope | Disposition | Evidence |
|---|---|---|---|
| `[0]` | 13 sites from `0bd38e01` (7 test-owed, 6 equivalent) | PARTIAL-COVERED-BY-4958-ON-D2 | On `main`: 5 exact (`dhw_learning.py:b8859417`, `dhw_schedule.py:074236ef`, `power_guard.py:792d45f8` killed; `dhw_learning.py:9d847e0f`, `wood_fuel.py:df0ba9d0` equiv triage) + 2 superseded hashes pinned (`pump_signals.py:3a326f30` -> `read.CMP_BOUND.981d7109` killed; `thermal_model.py:bf9c0638` -> `simulate_step.GUARD_OFF.d73d582b` killed, `CMP_BOUND.d73d582b` equiv triage). On `#4958-on-d2` (`6b73fcb2e2`): 5 exact (`external_heat.py:898d8372`, `pv.py:6e3ed97d` killed; `external_heat.py:0f2b21e6`, `grid_fee.py:731fc6ea`, `tariff.py:74e2bb7d` CMP_BOUND equiv triage) + 1 superseded (`pump_schedule.py:af86f618` -> `space_pump_should_run.CMP_BOUND.4b98e8f8` killed after `#4952` `r9f`). |
| `[1]` | `#4700` modules (`scenario_savings.py`, `scenario_offer.py`, `room_source.py`, `process_plant.py`) | SHIPPED | `mutation_table.unpinned_sites(load_budgets(), sites)` on `5316ce3584`: 0/173, 0/116, 0/197, 0/66 unpinned. `#4700` is ready to close. |
| `[2]` | `dhw_learning.py:DhwProfileLearner.apply_payload GUARD_OFF c7a29902` | SHIPPED | On `5316ce3584`: `killed_by` has `BOOLOP.c7a29902` and `GUARD_OFF.c7a29902`. |
| `[3]` | `R12-SEAM-test-barriers` (`D3-s3-02`, `D9-s3-03`, `D3-s3-03`) | PARTIAL-OPEN | `D3-s3-03`: `tests/features_surface.py:12018-12020` covers `1500 Wh -> 1.5 kWh` and `32 F -> 0 C` (no separate `68 F -> 20 C` check). `D3-s3-02` and `D9-s3-03`: no R12 claim text found; `tests/finite_boundary.py:3261,3272` hold R9 ids. |
| `[4]` | Batch B review: 5 ledger rows + `optimizer.py _best_runs` | FIXED-ON-HANDOFF | `_best_runs` already SHIPPED on `main` (`tests/guard_pins.py:5148-5225`). On `80036b54b1`: `repairs.py:18acf7e6` triage reason updated to note unused import `ISSUE_SPACE`; `boost.py:78bb1ce3` CMP_BOUND moved to `killed_by` via `tests/block_duty.py` `held_to_length` check (mutation killed, 1 of 287 failed); named checks added in `tests/config_flow_steps.py` for `0591842e`, `559948e7`, `a19377ba`. |
| `[5]` | Batch B pins detail + `r11_honest_starts_runs_mutants.json` + `accuracy.py:39de6bac` + `boost.py:27302fcc` | FIXED-PARTIAL | Items 1-5 fixed on `80036b54b1` (each mutant verified red by name: `0591842e` NameError, `559948e7` NameError, `a19377ba` KeyError, `78bb1ce3` CMP_BOUND failed `held_to_length`). `boost.py:27302fcc` SHIPPED on `main` (BOOLOP+GUARD_OFF killed, CMP_BOUND equiv triage). `accuracy.py:39de6bac` COVERED-BY-4958-ON-D2 (killed x2, triage x1). `dev/audit/harnesses/r11_honest_starts_runs_mutants.json` has 13 stale entries (`count=0`) on `5316ce3584` (indices 12, 13, 14, 18, 29, 30, 35, 38, 39, 40, 41, 44, 48), deferred post-`#4952` due to `optimizer.py` refactor in `r9f`. |
| `[6]` | `tests/replay.py install-away cycle_cost` (`dc1c2124` vs batch B `459a8346`) | OBSOLETE | `loop_ref_ms` normalization is in `tests/replay.py:651,1017-1057`; batch B runner comparison is historical and superseded. |
| `[7]` | `D9-s3-07` (`handoff-wip/r12-fix-test-gates-f-cycle-house` `4fc882b875` + `cycle_budgets.json` raise) | OPEN | `4fc882b875` is not merged on `origin/main`; `tests/cycle_lane.py` has no `case_model`; `tests/cycle_budgets.json` still has `heavy_old/shoulder.solves: 1, yields: 442`. Requires re-measurement post-`#4952` and PR body `## Raise justification` under mandate `7995383668`. |
| `[8]` | `unsettled_caps()` 4 surviving swaps (`ev/swap_sim.py` of `probe/pre-4849-7da06270`) | FIXED-ON-HANDOFF | Scenarios A, D1, D2, and E added to `unsettled_row_self_check()` in `tests/structure.py` on `80036b54b1`. All 4 swaps verified red (`PR-local at line` -> swap A; `repair at line` -> swap D2; `repair at upstream` -> swap D1; `raise vs line_table` -> swap E). |
| `[9]` | `modbus_prefill.py:_clock CMP_BOUND 0c6e434d` | SHIPPED | On `5316ce3584`: `killed_by` by `tests/features_surface.py` (`GUARD_OFF` killed by `tests/features.py`). |
| `[10]` | Batch C survivor carries (4 groups) | PARTIAL-COVERED-BY-4958-ON-D2 | `money-settlement`: `4f82ee80` (`_BACKFILL_TASKS`) OBSOLETE (symbol removed from `scenario_offer.py`); `02f93786`, `c8179d4f`, `3af3bcf7`, `c920c796`, `46730d35`, `3941118f` SHIPPED on `main`. `solver-dhw-legs`: `away.py:d01e8e0a` SHIPPED on `main`; `away.py:f7c55656` and `dhw_planner.py:1198d8b3` COVERED-BY-4958-ON-D2. `nzone-physics`: `presets.py:ff65b899` SHIPPED on `main`. `learners-sysid-F`: `sysid.py:2035e51b` COVERED-BY-4958-ON-D2; `sysid.py:ad24faa5` ABSENT on both. |
| `[11]` | 07:14Z survivor board (10 sites) | PARTIAL-COVERED-BY-4958-ON-D2 | 6 on `main` (`d01e8e0a`, `8ad95b7c`, `c3f1acac`, `f9d4240b`, `9dcb9519`, `3941118f`), 3 on `#4958-on-d2` (`f7c55656`, `1198d8b3`, `2035e51b`), 1 ABSENT (`sysid.py:ad24faa5`). |
| `[12]` | Batch D1 handoffs (3 anchors, 4 mutants) | COVERED-BY-4958-ON-D2 | All 4 still OPEN on `origin/main` `5316ce3584` and all 4 in `killed_by` on `6b73fcb2e2`: `freq_control.py:5122248d` (GUARD_OFF, CMP_BOUND), `sysid.py:dd37b134` (CLAMP_DROP), `fabric_learning.py:50c45265` (CONST). |
| `[13]` | Part 3 unrouted rows + post-part-2 modules | PARTIAL-OPEN | `away.py:d01e8e0a`, `scenario_offer.py:3941118f` SHIPPED on `main`; `accuracy.py:39de6bac`, `away.py:f7c55656`, `dhw_planner.py:1198d8b3`, `sysid.py:2035e51b` COVERED-BY-4958-ON-D2; `sysid.py:ad24faa5`, `fabric_learning.py:{0bf469fe,4ada6445,fb680388}`, and `R12-NZONE-LEARNER` `{62bcfcce,7007a09e,90acd163}` ABSENT on both. 10 open entries remain on `#4958-on-d2` (all also open on `origin/main`): `dhw_planner.py:ac2aab74`, `fabric_learning.py:45ad55d7`, `freq_control.py:9ffc3787` (CLAMP_DROP, CMP_BOUND), `repairs.py:ece1b506`, `sysid.py:1152705b`, `sysid.py:c3677ae5` (CLAMP_DROP, CMP_BOUND), `sysid.py:de90014a` (CMP_BOUND, GUARD_OFF), `sysid.py:a6c27bbb`. |
| `[14]` | Part 3 seat row | DEFERRED | Same scope as `[13]`; awaits `#4952` and `#4958-on-d2` landing. |
| `[15]` | `R12-SEAM-test-barriers` (`D3-s3-04`, `D3-s3-05`, carry `[0]`) | OPEN-NO-SPEC | No R12 claim text found on `origin/main` or refs; `tests/guard_pins.py:261,330` are R9 ids (per `probe/check-r12-unbuilt-ids-5b44b10d`). |
| `[16]` | `R12-SEAM-test-gates-F` (`#3800`, `D9-s3-05`, `D9-s3-07`, `D9-s3-02`, carry `[0]` leads 17-33) | PARTIAL-OPEN | `D9-s3-02` DISMISSED (coordinator ruling). `#3800` PART-BUILT (`FakeServices.async_call` in `tests/harness.py` still dispatches to unavailable entities; `p11_write_record.py` flagged 20/25 per `probe/check-r12-unbuilt-ids-5b44b10d`). `D9-s3-05` OPEN (`RETAIN_FLOOR_B = 512` B in `tests/cycle_lane.py`). `D9-s3-07` OPEN (see `[7]`). Unjudged leads 17-33 UNJUDGED (`lead 21` `buffer_room_temp_entity` absent from `tests/entities.py`; remaining 16 symbols present in `tests/features.py` or `tests/entities.py`). |

## Disposition counts

- `R12-OWNER-LEARNED-EDITS` (6 rows): `SHIPPED=1`, `DEFERRED=1`, `BLOCKED=3`, `OPEN=1`
- `R12-LEDGERED-SURVIVORS` (17 carries): `SHIPPED=3`, `OBSOLETE=1`, `FIXED-ON-HANDOFF=2`, `FIXED-PARTIAL=1`, `COVERED-BY-4958-ON-D2=1`, `PARTIAL-COVERED-BY-4958-ON-D2=3`, `PARTIAL-OPEN=3`, `OPEN=1`, `OPEN-NO-SPEC=1`, `DEFERRED=1`

## Verification on `80036b54b16ad72223fd1d3c9f33137bfe7a77ff`

- Clean tree: `tests/block_duty.py` (`ALL 287 BLOCK DUTY CHECKS PASSED`), `tests/config_flow_steps.py` (`ALL 1295 checks PASSED`), `tests/structure.py` (`STRUCTURE RATCHET PASSED`).
- Mutation proofs (isolated copies):
  - `boost.py:78bb1ce3 CMP_BOUND`: `rc=1`, `FAIL a block dated exactly at its length limit is not flagged held_to_length` (`1 of 287 BLOCK DUTY CHECKS FAILED`).
  - `config_flow.py:0591842e GUARD_OFF`: `rc=1`, `FAIL reauth_confirm: a refused token shows the form with its error and a valid token ends in reauth_successful (0591842e) [refused='NameError' valid='NameError']`.
  - `settings_index.py:559948e7 GUARD_OFF`: `rc=1`, `FAIL refused_fields names the refused field with its range and leaves out a field without an error (559948e7) [named='NameError']` (and `reauth_confirm` check also failed).
  - `config_flow.py:a19377ba BOOLOP`: `rc=1`, `FAIL async_show_form opens a page with fields and no errors argument with its fields unchanged (a19377ba) [shown='KeyError']`.
  - `tests/structure.py` `unsettled_caps()` swaps: `PR-local at line` -> `swap A`, `repair at line` -> `swap D2`, `repair at upstream` -> `swap D1`, `raise vs line_table` -> `swap E` (all `rc=1`).
- Hygiene: `tests/mutation_table.py --scope changed --base 5316ce35843dce194572cc44c6ccf5796ab4b40a` passed (`247 unpinned site(s) of 11827`, empty scope); `tools/audit/seat/ref_privacy.py --check` 0 refused; `tools/audit/seat/tmp_paths.py --check` 0 refused.
