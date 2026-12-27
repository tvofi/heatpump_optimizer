R12-OWNER-EMITTER-P3 (Revise Round 2): fixes all 6 blockers reported by adversarial review `Fix review: revise 24f537da9b7d00aa6c84a7088df56c5ee0304bdb` (`refs/heads/probe/pre-owner-emitter-p3-24f537da-local`, `15184beb09d2825dd99d949f989dd118c8d77e86`), stacked on `24f537da9b7d00aa6c84a7088df56c5ee0304bdb` (which itself stacks on `origin/handoff/r12-move-m8` at `4193d9379b88a19c3da9b872f2291e93c9f27a00` and `origin/handoff/r12-owner-emitter-p2` at `018d0628c6ea42c2c618acacbf9437c452e48c25`, merged at `bb87ed3bc32d34629f579280a58ebc94420ff91f`).

Commit added in this revision:

- `0a1ca9ee172c80fc3882e26753bdca4dda5d6927`:
  1. `nzone` `ua_share` normalization: extracted shared `emitters._series_first` and `emitters.nzone_first_ua(p, group)` computing `p.heat_loss_coefficient * group.ua_share / total_loss * DESIGN_LIFT_K / law.design_k / steepening(law.design_k, law.bend)`, reused by both `emitter_learning._nzone_specs` and `emitters.zone_conductances` (dropping the duplicate `_series_first` in `emitter_learning.py`).
  2. Written-flow ceiling floor guard (`valve_store.valve_flow_set`): added `emitters.RADIATOR_FLOW_MAX_C = 55.0` beside `FLOOR_FLOW_MAX_C = 45.0` and guarded the ceiling by `has_floor = any(c.slab is not None and not direct for c, direct in zip(house.circuits, house.direct))`.
  3. Fractional calling share on learned `nzone` groups: added `ThermalParameters.zone_open_parts: tuple[tuple[str, float], ...] = ()`, populated per group in `zone_learning._apply_replay_open` when throttled (and zeroed when all groups are closed with learned emitters), and read in `emitters.zone_conductances` with fallback to `p.emitter_open_part`.
  4. Unread room sensor guard (`valve_store.observe_valve_shift`): checks `reader.read(CONF_INDOOR_TEMP_ENTITY).ok` (and `CONF_LOWER_FLOOR_TEMP_ENTITY` in two-zone houses) before reading cached `state.*_temperature`.
  5. Empty or short `GroupWatch.read` guard (`emitter_learning._nzone_vectors`): always returns length-`len(params.zone_groups)` tuples for `rooms`, `calls`, and `moves` even when `watch is None` or `read`/`calls`/`zone_temperatures` are empty or short.
  6. Complete gates on `emitter_output` and `emitter_learning`: enforced `evidence_stay(p) is not None` at the top of `emitters._raw_uas_and_bends` and in `emitters.moved` and `emitters.house_emitters`; added `cooling: bool = False` to `emitter_learning._cycle_stop_and_refused` and `build_cycle_sample` and passed `cooling=bool(signals.mode_observed and signals.mode.cooling)` from `thermal_learning._async_learn_emitters`.

`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and all `*_budgets.json` files are untouched in this revision (`24f537da9b7d00aa6c84a7088df56c5ee0304bdb...0a1ca9ee172c80fc3882e26753bdca4dda5d6927`).

## Head

`0a1ca9ee172c80fc3882e26753bdca4dda5d6927`

## Mutation proof

Diff mutation sweep run with `tools/audit/seat/mutant_run.py --diff 24f537da9b7d00aa6c84a7088df56c5ee0304bdb...HEAD --path custom_components/ --in-place --max-mutants 100 --timeout 30` against the targeted 6-blocker verification script (`77` drawn mutants): **70 killed, 7 survived**.

Every blocker's behavior line was killed (including `emitters.py:53` `RADIATOR_FLOW_MAX_C = 110.0`, `emitters.py:444` `transfer >= want`, `emitters.py:453` `slab_transfer_kw_per_k` bound/return, `emitters.py:491` `if False:`, `emitters.py:492` return delete and bend `1.0`, `emitters.py:538-539` `moved`, `emitters.py:576` `house_emitters` `written` line revert, `emitters.py:638,647-648` `zone_conductances`, `emitter_learning.py:209-211,213` `_nzone_specs`, `emitter_learning.py:313-325` `_nzone_vectors` including `k <= len(temps)` and `c >= 0.0`, `emitter_learning.py:355,358,365,373` `_cycle_stop_and_refused` and `build_cycle_sample` cooling/fire defaults, `thermal_learning.py:533-534` `signals` and `cooling`, `thermal_model.py:257` `zone_open_parts`, `valve_store.py:28,289-291,1593` `RADIATOR_FLOW_MAX_C` import, `has_floor`/`flow_cap`, and `observe_valve_shift` `.ok` check, `zone_learning.py:199-200,202-204,208-209,211` `zone_open_parts`, `zone_water_moves`, and `emitter_open_part`).

The 7 surviving drawn mutants are equivalent or non-zero-share fallthroughs:
- `emitters.py:494 LINE_REVERT` (`if learned and not p.nzone_active and mixing_valve.is_throttling(...)`): equivalent; line 491 `if evidence_stay(p) is not None:` already rejects both `nzone_active` and non-throttling modes.
- `emitters.py:501 LINE_REVERT` (`if e <= 0.0 or evidence_stay(p) is not None:`): equivalent; line 491 already returned for `evidence_stay(p) is not None`.
- `emitters.py:501 GUARD_OFF` (`if False:`) and `emitters.py:501 CMP_BOUND` (`if e < 0.0:`): equivalent at `e == 0.0` because `a ** 1.0 * b ** 0.0 == a` and `bend * 0.0 == 0.0`.
- `emitters.py:449 CONST_SWAP` (`sum(g.ua_share for g in p.zone_groups) or 2.0`): equivalent for non-negative `ua_share` because `sum == 0.0` implies every `g.ua_share == 0.0`.
- `thermal_learning.py:539 LINE_REVERT` (`self._ports.signals().defrosting`): equivalent; reads the same `signals` object once or twice.
- `zone_learning.py:201 STMT_DEL`: falls through to lines 206-211 which still yield `emitter_open_part=0.0`, `zone_water_moves=(..., False)`, and `zone_open_parts=(..., 0.0)` while zeroing `g.emitter_share`.

Earlier Part 3/Part 4 mutation proofs from `24f537da9b7d00aa6c84a7088df56c5ee0304bdb` remain unchanged. Note: `mutant_run.py --probe` against the untracked driver script reports `VACUOUS rule A` because rule A requires a tracked file; all 6 blockers also have failing-first pins in `tests/features_model.py`, and CI owns full `tests/mutation_table.py` pinning.

## Null control

Failing-first reproduction at `24f537da9b7d00aa6c84a7088df56c5ee0304bdb` before editing production code:
- Blocker 1 (`ua_share=1.0, 1.0`, `heat_loss_coefficient=0.18`): `spec=1.0198/10.2857 cond=1.0198 want=0.0918 10x=10.1980` (after fix: `0.0918` and invariant at `ua_share=10.0, 10.0`).
- Blocker 2 (`rad/rad`, `valve_flow_written=True`, `pump_max_outlet_c=65.0`, `-25 C`): `rr=45.000` (after fix: `rr=55.0`, `pump_max_outlet_c=50.0 -> 50.0`, direct-slab `rf_dir=55.0`, `ff=45.0`, `ff` with `pump_max_outlet_c=40.0 -> 40.0`).
- Blocker 3 (`calls=(1.0, 0.0)` vs `(0.5, 0.0)` with `emitter_output=(("g0", 1.2), ("g1", 0.8))`): `full=[1.2238, 8.2286] half0=[1.2238, 0.0] half1=[1.2238, 8.2286]` (after fix: `half0[0] == 0.5 * full[0]`, `half0[1] == 0.0`, `half1[0] == 0.5 * full[0]`, `half1[1] == full[1]`).
- Blocker 4 (unavailable `indoor_temp_entity` with `state.room_temperature=19.0`): `r=16.414 shift=16.414 at=1.0` (after fix: `r=0.0 shift=0.0 at=None`; with `ok=True`, shifts positively).
- Blocker 5 (empty `GroupWatch()`): `vec=((), (None, None), (True, True))` raising `IndexError` in `_carry_slabs` (after fix: `((None, None), (None, None), (True, True))`, no `IndexError`).
- Blocker 6 (unanswered two-floor house with `emitter_output`): `stay=emitters_unanswered ua=0.1934!=1.1667 moved=True` and `_cycle_stop_and_refused` rejected `cooling=` (after fix: exact nameplate `valve_ua`, `moved=False`, `emitter_circuits` identical to empty `emitter_output`, `house_emitters.today is None`, cooling mode coordinator run records `count=0` vs heating control `count=4`).

Not run locally: `tests/entities.py`, `tests/run.sh`, `tests/stress.py`, `tests/mutation_table.py`, full `derive_closures.sh` (prohibited off Linux), `dev/audit/harnesses/r12_emitter_null.py --base <base>`, `tools/audit/archscore/score.py`, browser card previews, and real-house checks.

## Figures

none

Local verification outputs measured at `0a1ca9ee172c80fc3882e26753bdca4dda5d6927` (with `tests/features_cycle.py`, `tests/features_surface.py`, `r12_emitter_coverage.py`, and `tests/structure.py` run on the identical production code):

- `tests/features_model.py`: `ALL 1089 FEATURE CHECKS (MODEL SEAM) PASSED` (6 new checks added for blockers 1-6).
- `tests/features_cycle.py`: `ALL 105 FEATURE CHECKS (CYCLE SEAM) PASSED`.
- `tests/features_surface.py`: `ALL 1374 FEATURE CHECKS (surface) PASSED`.
- `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `dev/audit/harnesses/r12_emitter_coverage.py --repo .`: `RESULT levels=240 unplaced=0 unit=count`.
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `38 file(s) with a push site, 14 guarded, 18561 line(s) added since d8f38327b872 judged, 0 refused`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD, ledger lines added since d8f38327b872`.
- `tests/structure.py`: 20 of 25 budget rows passed (`duplication_copies 1 <= 1`, `functions_cc_over_15 24 <= 24`, `functions_cc_over_25 6 <= 6`, `max_cc 44 <= 44`, `coordinator_attrs 101 <= 101`, `coordinator_module_reach 9 <= 9`, `coordinator_private_reach 0 <= 0`, `dead_top_level_symbols 0 <= 0`, `unloaded_package_imports 0 <= 0`, `name_kept_members 33 <= 33`, `in_function_copies 0 <= 0`, `import_cycle_modules 0 <= 0`); 5 rows breach the `ledgermerge`-lowered budget file (see `## Red checks`).

## Red checks

- `budget-raise-gate`: `tests/features_frozen_budgets.json` `lines: 105525 -> 105874` (inherited unchanged from predecessor `origin/handoff/r12-move-m8` at `4193d9379b88a19c3da9b872f2291e93c9f27a00`). Cheaper detector: `dev/audit/harnesses/features_freeze.py --check` (`FEATURES FREEZE: HOLDS (0 refusal(s))`). Clears when `r12-move-m8` merges onto `origin/main` or with owner approval at head.
- `tests/structure.py` (5 rows exceed `tests/structure_budgets.json` recorded at `0bba75592750` after `merge=ledgermerge` in `bb87ed3bc32`):
  - `class_excess_loc`: `15044 > 14944 (+100)` (was `15041` at `24f537da9b`, `+3` from `ThermalParameters.zone_open_parts` and its comment).
  - `coordinator_multiassigned_attrs`: `70 > 68 (+2)` (unchanged from `24f537da9b`).
  - `max_class_loc`: `5641 > 5628 (+13)` (unchanged from `24f537da9b`).
  - `module_excess_loc`: `18303 > 18137 (+166)` (was `18301` at `24f537da9b`, `+2`).
  - `seam_cut_total`: `322 > 320 (+2)` (unchanged from `24f537da9b`).
  - No budget file was raised or edited in this revision; resolution waits on owner/orchestrator confirmation and a clean CI re-record after `m8` and `p2` merge.
- `git merge-tree --write-tree origin/main HEAD`: `CONFLICT (content): Merge conflict in tests/features_plan.py` (inherited from `24f537da9b`).
- `tests/closures.json`: not regenerated off Linux (`gate-scoping.md`); CI `closures-autofix` handles updates.
- `tools/audit/archscore/score.py`, `dev/audit/harnesses/r12_emitter_null.py`, and `tests/mutation_table.py`: not run locally; need CI or clean runner measurement.

## Raise justification

No budget cap was raised in this revision or in Part 3/Part 4. The single raise reported against `origin/main` (`tests/features_frozen_budgets.json: lines: 105525 -> 105874`) is inherited unchanged from predecessor `origin/handoff/r12-move-m8` (`4193d9379b88a19c3da9b872f2291e93c9f27a00`).

Payments tried: in this revision, `_series_first` was consolidated into `emitters.py` and shared with `nzone_first_ua` to eliminate duplicated `ua_share` sizing code between `emitter_learning.py` and `emitters.py` (keeping `duplication_copies=1` and `functions_cc_over_15=24`).
Architecture score: not measured locally (needs CI measurement).

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
