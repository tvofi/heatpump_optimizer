R11-OUTSIDE-SLAB-STATE-KEPT: the floor-slab heat estimate is kept across a restart (#4239).

Fixes #4239
Closes #4239

Reported by @magdalenapavelkova, with thanks: the report and the two follow-up notes (the zero reading in a cold room, and the standing pipe water behind a hydraulic separator) are each reproduced and fixed here.

With no accepted floor-return reading, every setup seeded the slab at room + 1 K, on a restart and on a reload alike, because the estimate lived only in memory. `slab_keep.SlabKeep` now keeps the last estimate and the instant it held in its own versioned `QuarantiningStore` (`<entry>_slab_state`, version 1, store domain `slab_state` in `store.py`'s `DOMAINS`). It is noted every cycle, written once an hour and at unload. The first unsensed cycle of a setup restores it through `slab_seed.kept`, which advances it by the model's own relaxation toward the zone over the offline interval, `tau = slab_thermal_mass / slab_heat_transfer`. A record older than one `tau` is refused, as is one stamped ahead of the clock. Second, `slab_seed.loop_stopped` refuses a floor-return reading while the mapped space circulation pump reads off.

Design answers (TRIAGE.md, Route):

1. **Where and how often.** The store's existing `QuarantiningStore` and `DOMAINS` validation, never a parallel mechanism. `save_held` honours the save latch. It is written at the first cycle, then at most once per `SAVE_EVERY_H` (1 h), and at unload when the last noted estimate is unwritten. A restart and a reload both write at unload, so the hour bounds only a crash.
2. **Offline time and the age bound.** The restore advances the estimate as `zone + (slab - zone) * exp(-age / tau)`, with no heat delivered. That is the model's own slab balance. While Home Assistant is down, the pump's own controller still heats, and nothing models that heat. Past one `tau` (6.25 h at the defaults), that heat has had the slab's whole response time to act, so the record bounds nothing the seed does not. Past the bound the record is refused and today's seed taken. `plan_only_continuation.py` shows the cost of the cut-off at 380 minutes: gap 0.222 K for both seeds.
3. **A stamp ahead of the clock.** Its age is unknowable, so it is refused (`kept`'s `ahead` flag, and `0.0 <= age_h`). The store's own clamp of a future `at` field to now is refused as well, never read as age 0 (#775).
4. **Reload after an options save, changed slab parameter, changed zone sensor, factory reset.**
   - An options-save reload is the reload arm: the unload flushes and the setup restores.
   - A changed slab parameter keeps the saved temperature, which is a physical state. The new parameters price the offline interval and set the bound (the `kept()` checks with a 0.625 h and a massless `tau`).
   - A changed zone sensor: the relaxation targets the zone as read at that first cycle.
   - A factory reset runs `_async_rewrite_entry`: unload (flush), rewrite the `_FACTORY_VOID` stores, setup. `slab_state` is not among those stores: the slab temperature is state, not a learned parameter, so the reset keeps it.
5. **The floor-return sensor.** An accepted reading still wins on both paths. A stale, refused or stopped-loop reading takes the restored estimate.
6. **The lower floor.** It is not kept. Without its thermometer it is set to the room on every unsensed cycle, not only the first, so a restart loses nothing there. With two zones, the kept slab relaxes toward the lower floor as read.
7. **Plan-only installs.** Restoring is worth it, measured by `plan_only_continuation.py`. The restored estimate stays within 0.017 K, 0.012 K and 0.273 K of an install that stayed up, at 2, 60 and 240 minutes offline. The seed's gaps are 2.245 K, 1.753 K and 0.984 K. Whether the plan-predicted trajectory is itself right needs a floor thermometer, which this install lacks: not measured.

**Why the sensed arms differ between restart (27.46) and reload (26.2).** Each sensed cycle merges 70 % (reading + 1 K) with 30 % of the model's value. A restart's setup runs its own first cycle, so the next cycle is the second merge from the 22 C default: `0.7*28 + 0.3*26.2 = 27.46`. A reload's setup publishes the plan handed over in `hass.data` (`_take_fresh_handover`) and runs no cycle, so the first merge is the one read. Neither path reads the kept estimate under an accepted reading. A test pins both values.

**Reporter's note 1, zero energy in a cold room.** At room 18 C, room + 1 K sat below the comfort minimum, so the published battery energy read 0 after the restart. `zero_energy_restart.py` reads `kwh_after=0.0` and `VERDICT zero_energy=reproduced` at the base, and `kwh_after=11.92` and `zero_energy=gone` at the head.

**Reporter's note 2, standing pipe water.** Measured at the base: `slab_seed.refusal` had no flow input. With the space circulation pump mapped and reading `off`, a 27 C reading seeded the slab to 26.2 C (failing test first, commit `Refuse a floor-return reading while the space circulation pump reads off`). The gate lives in this group's own seam (`slab_seed.py`, in the group's `files`), so it is built here. Only a usable `off` refuses. An unmapped pump, or one with no usable state, changes nothing. Residual: an install with no pump entity mapped (the reporter's plan-only one) has no reading that says the loop stopped. Inferring a stop from the compressor would refuse good readings on installs whose floor pump runs continuously. Carry: dismissed: no signal on such an install says the loop is stopped; a new option key for one is a feature request, not this defect

Alternatives considered: the slab in `_thermal_learning_payload`. That payload is learned parameters, which a factory reset voids whole or in part, while the slab is state with its own instant and write cadence, so it would mix two lifecycles in one record. A plan-free restore without the age bound was also considered, but it would carry the record indefinitely past the time the pump's unmodelled heat dominates.

## Head

`f5ad8bbf25ca052f3db4cf6b47c51966f2dc0467`, merge base `13ff565ec038a724f60cce53b01092b03ed9f7e2`; origin/main `dc0facbae7` at 2026-12-12T11:34Z (`git merge-tree --write-tree origin/main HEAD` reports no conflict, so main was not merged, by the brief).

## Mutation proof

The fix's own reverts, each by `mutant_run.py --probe --diff 13ff565ec0...HEAD --mutant '<site>' --cmd 'python3 tests/features_surface.py'` (`PYTHONPATH=tests/hastub`):

- `PROOF custom_components/heatpump_optimizer/coordinator.py:6677 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (judge without the stopped loop)
- `PROOF custom_components/heatpump_optimizer/coordinator.py:6521 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (seed without the stopped loop). The first probe of it SURVIVED, because the first cycle's restore overwrote the merged value. The killing check is the later-cycle test with no plan to propagate, added in its own commit.
- `PROOF custom_components/heatpump_optimizer/slab_seed.py:96 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/slab_seed.py:71 CONST_SWAP: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (`loop_stopped` reading `flag is True`)
- `PROOF custom_components/heatpump_optimizer/slab_seed.py:85 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (the `stopped` refusal off)
- Restore removed (the finder's perturbation under the fix): with `async_first_seed`'s call in `_update_current_state` replaced by `room + 1.0` by hand, `repro_slab_restart.py` prints `VERDICT slab_estimate=lost null_control_scale=kept`, and the head prints `kept`.

`python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: 8 pinned, 0 left unpinned`. The four `slab_seed` pins keyed to the `seed` and `judge` lines this diff changed were dropped and re-measured, not re-keyed by hand.

The kept slab's guards are pinned in `tests/mutation_ledger/killed_by/slab_keep.py/` and `slab_seed.py/`: the store version, the write cadence, the flush guard's `BOOLOP` and `GUARD_OFF`, the first seed's `RETURN_DEL`, and `kept`'s bound, stamp and age guards.

## Null control

- An install that never saved a slab state seeds room + 1 K as before (the `none (null control)` row, and the `none saved` arm of every D12 row). Golden fixtures are byte-identical under `GOLDEN_MODE=drift` against the merge base (`NO UNCLAIMED DRIFT: 56 scenario(s)`; 37 strict scenarios byte-identical, 19 may-drift scenarios that did not move). No claim file changes.
- The finder's harness, `PYTHONPATH=tests/hastub:tests python3 dev/audit/intake/4239/repro_slab_restart.py`, prints `VERDICT slab_estimate=lost null_control_scale=kept` at the merge base and `VERDICT slab_estimate=kept null_control_scale=kept` at the head.
- Perturbation, with the setup loaders off (the harness's `LoopHass.async_create_task` removed, so the plain `FakeHass` closes the loaders): the head prints `VERDICT slab_estimate=kept null_control_scale=LOST` and exits 1. The control reads the store. The slab still reads kept because `async_first_seed` reads its store inline on the first cycle, not through a setup loader.
- The stopped-loop gate: a pump reading `on` or `unavailable` leaves the accepted reading to seed exactly as an unmapped install does (`_sk_flow["on"] == _sk_sensed`).

D12 combination matrix (TRIAGE.md's fourteen rows). Each row is tested in `tests/features_surface.py`'s `#4239` section through the production setup and unload on a hass whose tasks run (`_SkHass`). The base rig is plan-only (no control surface), so rows 1-6 are also row 10.

| # | row | test | result at head |
|---|---|---|---|
| 1 | no sensor, fresh, restart | `fresh, 2 min`; `restart: ... restored` | restored, advanced |
| 2 | no sensor, fresh, reload | `reload: ... restored` | restored, advanced |
| 3 | stale record, past one `tau` | `stale, past one slab time constant` | room + 1 K |
| 4 | stamped ahead | `stamped 1 h ahead of the clock`; `kept()` raw and bounded | room + 1 K |
| 5 | absent record | `none (null control)` | room + 1 K, goldens byte-identical |
| 6 | corrupt record | `slab not a number`; `no stamp`; a store whose read raises | room + 1 K |
| 7 | sensor accepted, restart and reload | `an accepted floor-return reading seeds the slab as before`; `two merges ... one` | the reading wins |
| 8 | sensor stale or refused | `a stale floor-return reading`; `a refused floor-return reading` | restored |
| 9 | power entity | `a power entity mapped` | restored |
| 10 | plan-only | rows 1-6 rig; `plan_only_continuation.py` | restored (Q7) |
| 11 | two zones | `two zones with a lower-floor thermometer`; `kept()` two-zone | relaxes toward the lower floor |
| 12 | changed slab parameter | `kept()`: a `tau` under an hour, a massless slab | priced by the new parameters |
| 13 | factory reset | through `_async_rewrite_entry`, the unload and setup of row 2 | kept (Q4) |
| 14 | cooling | `a pump reading cooling` (mode observed as Cooling) | restored |
| + | space pump mapped: off, on, unavailable | `while the space circulation pump reads off`; its null control | off refuses; on and unavailable unchanged |

Other D12 axes (buffer, secondary heat, mixing valve, DHW, emitters) do not reach the code path. The restore reads `slab_thermal_mass`, `slab_heat_transfer_floored`, `two_zone_enabled` and the zone temperature (`slab_seed.kept`), and the gate reads `CONF_SPACE_PUMP_ENTITY` only.

## Figures

- Finder's harness, base and head: `PYTHONPATH=tests/hastub:tests python3 dev/audit/intake/4239/repro_slab_restart.py` (sha1 `67c71a521576bed32107bdaef0810eabe97de909`). Base `slab_after=22.0` on both unsensed arms, head `slab_after=24.228`, from `slab_before=24.245`.
- Zero energy, base and head: `PYTHONPATH=tests/hastub:tests python3 dev/audit/intake/4239/zero_energy_restart.py` (sha1 `e9cc14b655bbd0fdeb14abb8ab151314a5877907`). Base `kwh_after=0.0`, head `kwh_after=11.92`, from `kwh_before=12.02`.
- Plan-only continuation, head: `PYTHONPATH=tests/hastub:tests python3 dev/audit/intake/4239/plan_only_continuation.py` (sha1 `6d89efc006ccb40fed6b5cca3f718acda7f9009a`). The `gap_kept` and `gap_seed` values are quoted in design answer 7.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: 671 checks pass at the head.
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: no budget breached. The stopped-loop gate's coordinator lines were paid by reading the pump inside `slab_seed.loop_stopped` (no new import) and one comment line shorter, with no raise.
- `python3 tools/audit/archscore/score.py --diff 13ff565ec0`: `Architecture score: dS +0.0000 NULL`.
- Scoped gate: `python3 tests/closure.py select --diff 13ff565ec0 --workdir $D`: `MODE: SCOPED -- 37 script(s) run, 4 scoped out`. Run locally: `features_surface`, `finite_boundary`, `manual_plan`, `guard_pins`, `doc_claims`, `layout`, `harness_headers`, `features_cycle`, `features_inputs`, `features_model`, `features_plan`, `features_actuation`, `validate`, `edge`, `plan_view` and `golden` (drift) exit 0. `entities` exits 1 on six checks, answered under Red checks. `env_drift` was stopped at the background limit and is left to CI. The rest is left to CI.

## Architecture score

`Architecture score: dS +0.0000` (`tools/audit/archscore/score.py --diff`). The restore is a pure rule in `slab_seed.kept` beside the record-and-store glue in `slab_keep.py`, as `room_record.py` sits beside its pure rule. The coordinator only calls both.

## Red checks

- `tests / closures` (predicted by `ci_predict.py --only under-scoped`): UNDER-SCOPED. `slab_keep.py`, a new import from `coordinator.py`, is read by 23 scripts whose recorded closures omit it, against origin/main `dc0facbae7` (22 against the merge base, whose last CI recordings took 4952 s). closures-autofix repairs it (`ci-autofix.md`), and `ci_predict.py` names a set that large as the orchestrator's to record on Linux. This is the one refusal in the scoped prepr run (`ci predict`). Cheaper detector: none needed. `ci_predict.py` already predicted it before the handoff, at seconds of standing cost.
- `tests / fast (3.14)` (`tests/entities.py`): two checks fail on the same UNDER-SCOPED closure: `env_drift.py`'s closure does not cover every integration file, and the full-coverage closure set reads `entities.py` short of `slab_keep.py`. The same closures-autofix commit repairs both.
- `tests / fast (3.14)` (`tests/entities.py`): four features-freeze checks are inherited from the merge base 13ff565ec0 (`tests/features.py has 106245 lines, above the 106244`). This diff does not touch `tests/features.py` or `tests/features_frozen_budgets.json` (`git diff 13ff565ec0...HEAD --stat` on them prints nothing). Hotfix #4238 is on main. Cheaper detector: none; this is main's red, not this branch's.

## Forward-carry

none

## Friction

- prepr-closures: cost: `ci_predict.py` predicts 23 UNDER-SCOPED closures, which the brief leaves to closures-autofix and `ci_predict.py` assigns to the orchestrator's Linux recording, so prepr's `ci predict` step stays REFUSE at this head; prepr ran with `PREPR_SKIP_CLOSURES=1 PREPR_SKIP_CODE=1` (the owner's scoped ruling). Carry: dismissed: closures-autofix records them on the pull request
- background-limit: cost: a background run's default 30-minute limit stopped the first `mutation_table.py --pin-killed` run and the scoped-script loop mid-`env_drift.py`; both were rerun under the two-hour limit (`env_drift.py` is left to CI). Carry: dismissed: a seat-environment default, set per call

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
