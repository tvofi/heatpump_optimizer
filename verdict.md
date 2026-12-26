Fix review: merge 018d0628c6ea42c2c618acacbf9437c452e48c25

Round 1 review of `R12-OWNER-EMITTER-CONDUCTANCE` part 2 (`refs/heads/handoff/r12-owner-emitter-p2` at `018d0628c6ea42c2c618acacbf9437c452e48c25`) against `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`), from a detached full checkout.

## Summary

- `git merge-tree --write-tree origin/main 018d0628c6ea42c2c618acacbf9437c452e48c25`: exit `0`, tree `59d34712904decfe1c1c0c7048cd07903a550dcc`.
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md`: untouched vs merge base `d8f38327b87267b91f14ac81d5583ce166e986e0`.
- `tests/golden/claimed_drift.txt`: adds only the `config_flow` claim and comment for the new emitters section and settings-search entries.
- `tests/structure_budgets.json`: moves strictly down (`class_excess_loc` 15400->15347, `coordinator_multiassigned_attrs` 89->87, `max_class_loc` 6626->6606, `module_excess_loc` 19720->19657, `seam_cut_total` 400->399).
- Conflict resolution in `018d0628c6` (`custom_components/heatpump_optimizer/sysid.py`) keeps both `HousePlant.of_params(plant)` and `declared_slab(plant)` alongside `origin/main`'s removal of `COP_PRIOR_LOG_SD` / `UNMETERED_WEIGHT_CAP`.
- Temporary Ruling A condition (`emitters.floor_kinds`) is one condition with its reason beside it, no strength threshold, `setup_heat_share` stores `0.0`/`1.0`, `presets.setup_floors` skips one-kind houses via `not runs_as_told(params)`, `evidence_stay` returns `"one_kind_two_floors"`, and `tests/features_model.py:13478` fails once `emitter_learning.py` exists.
- Part 1's single-zone stored-flow repair (`mixing_valve.flow_needs_two_zone`) is intact in both `coordinator.py` and `emitters.emitter_setup`.
- Wood stay is lifted cleanly with `wood_surplus_k(...) > 0.0` refusal verified in `emitter_evidence.read`.

## Body ref and prior REFUSAL check

`refs/heads/handoff-wip/r12-owner-emitter-p2-body` (`cb4f8e20ab`) is no longer present on `origin` (deleted after `body_push.sh` published the body refs). Both `refs/heads/handoff-body/r12-owner-emitter-p2` (`b21880d2f40606095ff66cdee962433410301d41`) and `refs/heads/handoff-body/fix-r12-owner-emitter-p2` (`76889bb45d16e56db462784dda534f4e526c97c8`) hold byte-identical `BODY.md` referencing `Code: 018d0628c6ea42c2c618acacbf9437c452e48c25`, with no `REFUSAL` line.

## Checks run at `018d0628c6ea42c2c618acacbf9437c452e48c25`

| Check | Result |
|---|---|
| `python3 tests/structure.py` | `STRUCTURE RATCHET PASSED` (all 25 ratchets ok; `class_excess_loc=15347`, `module_excess_loc=19657`, `seam_cut_total=399`, `duplication_copies=1`, `functions_cc_over_15=24`, `import_cycle_modules=0`, `max_class_loc=6606`, `coordinator_multiassigned_attrs=87`) |
| `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` | `claims hygiene: origin/main ok` |
| `PYTHONPATH=tests/hastub python3 tests/features_model.py` | `ALL 1058 FEATURE CHECKS (MODEL SEAM) PASSED` |
| `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` | `ALL 165 FINITE BOUNDARY CHECKS PASSED` |
| `PYTHONPATH=tests/hastub:tests:custom_components OPENBLAS_NUM_THREADS=1 python3 dev/audit/harnesses/r12_emitter_coverage.py --repo .` | `RESULT levels=240 unplaced=0 unit=count` |
| `python3 tools/audit/archscore/score.py --diff origin/main` | `Architecture score: dS +0.0635 WORSENS (inadmissible: coord_footprint 2498->2501)` (`coord_footprint 2498->2501 -0.0017`, `coordinator_multiassigned_attrs 89->87 +0.0324`, `literal_clone_copies 88->86 +0.0328`, `computed_attr_access 26->24 (gate only)`) |
| `python3 -I tools/audit/seat/ref_privacy.py --check` | `ref_privacy --check at HEAD: 38 file(s) with a push site, 14 guarded, 5375 line(s) added since d8f38327b872 judged, 0 refused` |
| Privacy regex scan (diff, commits since merge base, changed filenames, `BODY.md`) | 0 hits for absolute home/user paths, temp paths, local usernames, or AI attribution footers |
| `tests/generality_matrix.py` `row_008` (`horizon_h=1.0`, `step_min=60`) on `HEAD` vs `origin/main` (`d8f38327b8`) | Identical pre-existing failure on both: `(False, 'opt_fail:savings_oob=161.34', False)` |

## Independent adversarial checks and null controls

- **Scalar vs batch trajectory equality (own runner, 17 cases, 24 h at 15 min):** 1-zone `radiators`/`floor`/`fan_convectors`/`radiators+floor`/`radiators+fan_convectors` (still), 2-zone `rad/floor`, `floor/rad`, direct slab both orientations, mixed circuits on both floors, 4-way wood tank, Ruling A `rad/rad` and `floor/floor` at `emitter_evidence=1.0`, still upper fan, and `smart_write` `floor/rad` all matched within `1e-12` with zero non-finite values.
- **`sysid._held_equilibrium` steady-state residuals (own runner, 6 cases):** `2z_rad_floor_e0` (`9.326e-16`), `2z_rad_floor_e1` (`2.689e-08`, tank residual `-1.613e-07`), `2z_floor_rad_e1` (`3.577e-09`, tank residual `-2.146e-08`), `2z_mixed_upper_e1` (`3.761e-15`), `2z_mixed_upper_rad_lower_e1` (`1.022e-15`), `2z_floor_rad_unvalved_e1` (`4.580e-16`).
- **Extreme `_bent_curve` and `smart_write` cap (own runner, 6 cases):** all returned finite flows `>= target`; `smart_write` with `emitter_evidence=1.0`, `pump_max_outlet_c=50.0`, `max_electrical_power=10.0` capped at `45.0000` (nameplate `34.3516`, uncapped `54.5680`).
- **Wood surplus refusal (`emitter_evidence.read`):** hot wood tank (`70/60 C` vs `40 C` buffer) refused (`True`); cold wood tank (`35/30 C` vs `40 C` buffer) admitted (`False`).
- **Direct slab vs `lift_delivery`:** verified `valve_store.source_lifts` returns `False` for `slab_fed_direct`, so `two_zone_lift` does not run on direct-slab layouts.
- **Setup & Ruling A (`answered_emitters`, `setup_heat_share`, `setup_floors`, `update_slab_from_return_temp`):** re-answer contradiction drops only the contradicted zone without error; direct form contradiction returns `emitter_kinds_against_answer`; unknown kind reads as `radiators` without size and returns `("magic",)`; `setup_heat_share` returns `0.0` (`floor/floor`), `1.0` (`rad/rad`), `0.4` (`rad/floor`, `floor/rad`); `floor/floor` yields `len(slabs(p)) == 1`, `stay == "one_kind_two_floors"`, `setup_floors == {}`; `upper=floor, lower=radiators` updates both `slab_temperature` and `upper_slab_temperature` to `24.8` on a `25.0 C` return reading.

## Mutation proof (isolated overlay runner)

All 5 tested modules (`emitters.py`, `emitter_evidence.py`, `presets.py`, `valve_store.py`, `thermal_model.py`) asserted `__file__` inside the temp overlay. 12/12 real mutants killed; 2/2 controls survived:

- `clean` -> SURVIVED
- `comment_only` -> SURVIVED
- `emitters.floor_kinds:drop_ruling_a` -> KILLED (`AssertionError: ruling_a_stay`)
- `emitters.emitter_setup:drop_flow_needs_two_zone` -> KILLED (`AssertionError: flow_needs_two_zone_1z`)
- `emitters.still_fans:missing_counts_off` -> KILLED (`AssertionError: still_fans_unreadable`)
- `emitters.steepening:drop_bend` -> KILLED (`AssertionError: steepening_bend`)
- `emitters.floor_slabs:drop_upper_slab` -> KILLED (`AssertionError: upper_slab_present`)
- `emitter_evidence._predict:drop_direct_tank` -> KILLED (`AssertionError: ev_direct_uses_tank`)
- `emitter_evidence.read:drop_wood_refusal` -> KILLED (`AssertionError: ev_wood_refused`)
- `emitter_evidence._judge:drop_flow_written` -> KILLED (`AssertionError: ev_judge_flow_written`)
- `emitters.setup_heat_share:always_ratio` -> KILLED (`AssertionError: setup_share_ff`)
- `valve_store.valve_flow_set:drop_today_cap` -> KILLED (`AssertionError: uncapped=54.56797954858937`)
- `valve_store.valve_two_zone_delivery:drop_direct_tbuf` -> KILLED (`AssertionError: delivery_direct_uses_tbuf`)
- `presets.setup_floors:drop_runs_as_told` -> KILLED (`AssertionError: setup_floors_ruling_a`)

## Notes, not blocking

- Note: archscore: `score.py --diff origin/main` reports `inadmissible: coord_footprint 2498->2501` (`-0.0017`, while net `dS` is `+0.0635`). Part 1 (`66f336f9936f996d850bf04a73f82d111ad86639`, not yet on `origin/main` at `d8f38327b8`) already introduces `_async_learn_emitters` (raw AST statements in `coordinator.py`: `p1_base 4fe49cec` 4180 -> `p1_head 66f336f9` 4195; `origin/main d8f38327` 4083 -> `p2_head 018d0628` 4110). Re-check `archscore` against the updated `origin/main` after Part 1 merges.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Note: generality: `tests/generality_matrix.py` `row_008` fails `opt_fail:savings_oob=161.34`, reproduced identically on `origin/main` (`d8f38327b8`). Surfaced because the four new fan-entity levels shifted the covering array; pre-existing in `optimizer._settle_horizon` / `generality_matrix.py`.
  Carry: R12-OWNER-EMITTER-P2
- Note: mutation: `tests/mutation_table.py` reports 279 added unpinned sites (per `BODY.md`); CI `mutation-autofix` pins killed sites once the PR exists, and any survivor requires triage before merge.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Note: body-ref: `refs/heads/handoff-wip/r12-owner-emitter-p2-body` (`cb4f8e20ab`) is deleted on `origin`; published `handoff-body/r12-owner-emitter-p2` (`b21880d2f4`) and `handoff-body/fix-r12-owner-emitter-p2` (`76889bb45d`) contain no `REFUSAL` line.
  Carry: dismissed: temp ref replaced by `body_push.sh`
- Note: state-reset: `EmitterEvidence._clear()` does not clear `self._slabs_c` or `self._drawn_kw` on end-point change (verified: `before={1: 22.8125}`, `after_endpoint_change={1: 22.80315426250982}`). Decays exponentially on subsequent cycles; clear both on `_clear()` when touching `emitter_evidence.py`.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Note: numeric: `sysid.py:291` mixes pre-update `a_r` with post-update `zone_heat(house, uas)[1][0]` after line 290 updates `uas` for bent circuits. Residuals remain `<= 1.613e-07` in the 6 tested cases.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Note: part-3-guard: `valve_store.py` `valve_flow_set` applies `FLOOR_FLOW_MAX_C = 45.0` to any two-zone `valve_flow_written=True` house even without floor heating. Ruling A holds `rad/rad` today; Part 3 must gate that cap on whether any floor has `EMITTER_FLOOR`.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Note: docs: `docs/configuration.md` documents `"Temperature after the mixing valve (optional)"`, while `strings.json` and `translations/*.json` (commit `a45b14ebff`) keep `"Temperature after the wood/heat-pump mixing valve (optional)"` (deferred per `BODY.md` Scope notes to keep `card_drift.mjs` identical). `README.md` also lists `Slab Temperature, Upper Floor` as active for floor heating on both floors, though Ruling A keeps `len(slabs(p)) == 1` until Part 3.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Note: card: `heatpump-optimizer-card.js:15166` `HEALTH_INPUT_BY_ROLE.floor_return_temp_entity` maps `floor`, `radiators`, and `fan_convectors`, omitting `several` (falls back to default label).
  Carry: R12-OWNER-EMITTER-CONDUCTANCE

## Not checked

Full `tests/entities.py`, `tests/doc_claims.py`, `tests/env_drift.py --all`, `tests/features.py`, `tests/features_surface.py`, `tests/config_flow_steps.py`, `tests/typing_ruler.py`, `tests/card.mjs`, `tests/card_drift.mjs`, `tests/card_browser.mjs`, `tests/stress.py`, full `dev/audit/harnesses/r12_emitter_null.py`, full `tests/generality_matrix.py`, and the 36-row wood / 98-row closed-loop matrices were not run in this review and remain for CI / follow-up verification.
