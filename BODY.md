Group `R12-SEAM-learners-dhw` (`ADR-R12-005`): book hot-water events where they happen.

Closes #4434
Closes #4587
Closes #4647
Closes #4669
Closes #4670
Closes #4726
Closes #4756

- `#4669` (`dhw_learning.py`): anchor `ChargeSettle.classify` on the end of the heated interval (`if heated_interval: self.last_heated_time = now`) and extend settling up to `2.0 * DHW_CHARGE_SETTLE_HOURS` while `_is_falling(...)` sees a drop exceeding standby. Disposition `dhw_learning.py::_is_falling` under `channel_active_kw` (D8-s1-01) in `tests/entities.py`.
- `#4670` (`draw_range.py`, `coordinator.py`, `strings.json`, `translations/{da,de,en,fi,nb,sv}.json`): require live `cfg_min_kw` in `at_running_floor(draw, drawn_kw, cfg_min_kw)`, add `ceiling_contradicted(draw)` and `pump_max_power_reason` key `"contradicted"`, and return `None` from `DrawRange.learned_max_kw` when contradicted. **Residue, not closed:** a full store of which none or one sample reached the top still learns the low draw. A pump pinned at its load, clear of the floor in force, and a pump whose top is that low leave the same store, and no fact that separates them (target reached, commanded kW) reaches the ceiling gate. The second ordinary ceiling-written interval that overdraws the learned top drops the store (`DrawRange._overdrawn`). Refusing such stores would refuse every genuinely smaller pump, which is what the store exists to learn. `ceiling_contradicted`'s docstring and the check's title say only what they hold.
- `#4587` (`heat_energy.py`, `coordinator.py`): mark unseen mode excursions `UNSEEN` in `ModeDwell`, add `ModeDwell.unseen_within` and `SpanEnergy.unseen`, set `space_kw = None` when `e.unseen`, and refuse COP with `COP_REFUSED_BLENDED` (`blended_duty`). Register `ModeDwell.unseen_within` in `_R11_CL_REGISTRY` (`tests/entities.py`).
- `#4647` (`heat_energy.py`, `coordinator.py`): scale `unplanned_charge` rise threshold by DHW store capacity via `unplanned_charge_rise_k` (`WATER_SPECIFIC_HEAT`, 200 L reference energy `0.232 kWh`, `0.3 K` floor), thread `dhw_store.capacity_kwh_per_c` through `HeatEnergyMeter` and all coordinator callers, register `unplanned_charge_rise_k` and update `unplanned_charge` guard in `_R11_CL_REGISTRY` (`tests/entities.py`), and declare `_thermal_params` on `_Split` in `tests/features.py`.
- `#4434` (`entry_config.py`, `pump_signals.py`, `coordinator.py`): add `heat_pump_dhw_booster_entity` on `EntryConfig`, subscribe via `pump_signals.watch_booster`/`detach_booster` keyed on `entry`, read raw states with `parse_bool`, record short between-cycle rising edges without double-counting spanning runs (`claim_cycle_booster_edge`), and replace the stale `_detect_immersion` entry in `tests/features.py` with a comment keeping `features.py` at 106225 lines.
- `#4726` (`tests/features.py`): assert `hourly_profile` restore on `apply_payload` rollback.
- `#4756` (`R12-N-event-misattribution`): `dev/audit/config/bugclasses.json` lists `detector: null` and the class is absent from `dev/audit/config/class_ratchet.json`; seam sweep recorded under `## Figures`.

## Head

`60257e5051c01dcb1b026cf63aa7cba0be44a453` stacks this change on #4855's `3333c94416fe86355faf3857b1c0f17bd2a96e34`, which holds #4907's `f57c260316474246dc3d79bd803565bd04a9ed3b`, and #4843's `08e01e51082af45756d9a969bd28baedcb46fb6f`, with origin/main `b669484abf32c74ee2fb01b441fda0407ac87a36`: #4843, #4907 and #4855 merge first, and until they do, this diff against main carries their changes too. It is two merges on `453644b5877d8b34569f7858cebd20cc4143513a`, one after the other, and changes nothing else:

- `741a5378f039ecb26c890fa136211ae19872c559`, of #4855's head. One hunk was resolved by hand, in `tests/features_inputs.py`: #4855 adds a section where this change had only a blank line, and both sides are kept whole. Calls of `R.check` in that file: 201 in #4855, 196 in this change, 186 in their common base, 211 here. The one name of this side that is gone is the census precondition, which #4855 itself reworded to include solar.
- #4843's `08e01e51082af45756d9a969bd28baedcb46fb6f`, which re-records three closure entries and a run time.

No budget value is above main's, no claim file differs from main, and `dev/audit/config/scopes.json` is byte-identical to #4855's.

`453644b5877d8b34569f7858cebd20cc4143513a` is two merges on this pull request's live head `81a35b0c1a15365bfd27dab9c63227b611747cdc`: #4843's `197f4dc99ba65d067d8679bf2585fd6625947284`, with one hunk resolved by hand in `tests/features_model.py`, where both sides had added sections and both are kept whole, and origin/main `9737753e8f9473e53ee740f7aaa7e6ef498736cc`, without a conflict.

`81a35b0c1a15365bfd27dab9c63227b611747cdc` merges the authored code head `942d87c72a96f3890d9016102cd230b01aa3ccf8` and then merges origin/main `d46b45d398` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

942d87c72a96f3890d9016102cd230b01aa3ccf8

It merges `origin/main` `9e8d9ab5f87b0ee0675a2e0323313b6158453bba` into `b847a99ac23173b482815009779a281103141950`, and changes nothing else. One hunk was resolved by hand, in `tests/features_inputs.py`: both sides had added sections at the same place, and both are kept. The ledger merge driver resolved `tests/structure_budgets.json`; no value is above either parent's (`class_excess_loc` 16320, from 16321 and 16325).

`b847a99ac23173b482815009779a281103141950` merges `origin/main` `5edddfc24fb7260b968a935ad02e100433a4824a` into `886198c5464a03db229c35125645f9efb13f5865`, the reviewed head, and changed nothing else. Two hunks were resolved by hand, one in `tests/features_inputs.py` and one in `tests/features_model.py`: both sides had added sections at the same place, and both are kept. The ledger merge driver resolved `tests/closures.json` and `tests/structure_budgets.json`.

`886198c5464a03db229c35125645f9efb13f5865` merges `origin/main` `ed93672c04138000de371b57df5c5c09f228bab3` and the bot's pin commit `24a62a5fe6aa93eb293ffffbe083e2474261df0b` into `ad1ea5dc9aa9ef8a6fb6d5d612b25447dd576d97`, the head the review blocked, and adds the repair of its two findings.

## Mutation proof

Finding 1, each survivor the review named, by `python3 tests/mutation_table.py --pin-killed --base origin/main`:

- `custom_components/heatpump_optimizer/dhw_learning.py:124`, `:125` and the four at `:168`, all `CMP_BOUND`: killed by `tests/features_model.py`.
- `custom_components/heatpump_optimizer/draw_range.py:985` (`:979` in the review) `CMP_BOUND`: killed by `tests/features_dhw.py`.
- `custom_components/heatpump_optimizer/pump_signals.py:682` (`:688` in the review) `GUARD_OFF`: killed by `tests/features_inputs.py`.
- `pump_signals.py:644` and `:690` in the review, the two equivalent ones: the code is deleted instead of triaged. `parse_bool` already reads `None`, `unknown` and `unavailable` as `None`, and a started edge implies the booster reads on.
- The rest of the class, which the review left to a pin or did not name: `custom_components/heatpump_optimizer/heat_energy.py:381`, `:629` (three mutants) and `custom_components/heatpump_optimizer/pump_signals.py:673`: killed by new checks in `tests/features_inputs.py`.

The fix's own lines, each mutated by hand in its own copy of the head:

- `#4670` `custom_components/heatpump_optimizer/draw_range.py:521`, `return self._ceiling_median()` unconditionally: `tests/features_dhw.py` rc=1, 2 of 34 failed (the contradicted-store check and the domain check).
- `#4670` `custom_components/heatpump_optimizer/draw_range.py:964`, `keyed = draw.config is not None`: `tests/features_dhw.py` rc=1, 1 of 34 failed.
- `#4669` `custom_components/heatpump_optimizer/dhw_learning.py:119`, `if heating:`: `tests/features_model.py` rc=1, 1 of 338 failed.
- `#4669` `custom_components/heatpump_optimizer/dhw_learning.py:125`, the falling arm set to `False`: `tests/features_model.py` rc=1, 3 of 338 failed.
- `#4587` `custom_components/heatpump_optimizer/heat_energy.py:446`, `if False:`: `tests/features_inputs.py` rc=1, 1 of 184 failed.
- `#4647` `custom_components/heatpump_optimizer/heat_energy.py:365`, the threshold no longer scaled: `tests/features_inputs.py` rc=1, 3 of 184 failed.
- `#4434` `custom_components/heatpump_optimizer/pump_signals.py:645`, `return False`: `tests/features_inputs.py` rc=1, 2 of 184 failed.
- `#4726` `custom_components/heatpump_optimizer/dhw_learning.py:527`, `if False:`: the check "a snapshot restore takes the same per-field care as the store loader", run alone by `tools/audit/seat/features_block.py`, rc=1, 1 of 1 failed; unmutated rc=0.

## Null control

On the base every finder harness reads its defect (the first figure of each pair under `## Figures`), and its null arms read the same at both ends. Each new edge check reads one step past its bound as its own control. A comment-only edit of `draw_range.py` leaves `tests/features_dhw.py` green.

## Figures

Measured at `5cb97cfec5e89d0e755e10cbcf2c66e118ab69c3` against `origin/main` `ed93672c04138000de371b57df5c5c09f228bab3`, 2026-12-23, unless a line says otherwise. `886198c5464a03db229c35125645f9efb13f5865` adds one commit to it, which rewords a docstring in `draw_range.py`: the parsed code and its line numbers are equal without docstrings. The finder harnesses ran at `afa8c9417f2d0bdd5638c66c98065439b2260944`, whose production code is the same. "Base" is that `origin/main`.

- `PYTHONPATH=tests/hastub:custom_components:tests python3 tests/features_dhw.py`: 34 of 34 passed. `tests/features_model.py`: 338 of 338. `tests/features_inputs.py`: 184 of 184.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`, the enumerator of the blocked class (added sites no driver kills): 19 added mutants to drive with this repair's checks in, of which the first run pinned 14 and the second, after the `heat_energy.py` and `detach_booster` checks, the last 5; 0 left. Its null control, a comment-only edit, survives every driver.
- `python3 tools/pr/ci_predict.py --base origin/main`: rc=0, no added unpinned site and no stale pin.
- `python3 tools/audit/archscore/score.py --diff origin/main`: dS +0.0017 (`coord_footprint` 2514 to 2511).
- The scoped gate, `GATE_SCOPE=auto` against that merge base: MODE SCOPED, 38 scripts to run, 6 scoped out, and all 38 exit 0. `./tests/run.sh` itself ran 18 of the 38 and was stopped there; the other 20 ran one by one under the runner's own slot and lease wrapper (`tests/gate_lock.py`), in clean worktrees. It ran `tests/features.py`, `tests/features_plan.py`, `tests/optimality.py`, `tests/card.mjs` and, with `GOLDEN_MODE=drift`, `tests/env_drift.py --all`.
- At `886198c5464a03db229c35125645f9efb13f5865` itself: `tests/entities.py`, `tests/doc_claims.py`, `tests/harness_headers.py` and `tests/stress.py`, each rc=0. `tests/doc_claims.py` refused the commit before it for one docstring sentence over 40 words, which is what that commit repairs.
- At the merged head `b847a99ac23173b482815009779a281103141950`, against `origin/main` `5edddfc24fb7260b968a935ad02e100433a4824a`, 2026-12-23: the scoped gate, `GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh` split by `HPO_FAST_SHARD` 1/4 to 4/4 (2 to 4 side by side, then 1, `tests/stress.py`, alone): MODE SCOPED, 38 scripts to run, 6 scoped out, each shard rc=0.
- At the head `942d87c72a96f3890d9016102cd230b01aa3ccf8`, against `origin/main` `9e8d9ab5f87b0ee0675a2e0323313b6158453bba`, 2026-12-24, each rc=0: `tests/features_inputs.py` (196 of 196), `tests/features_model.py` (358 of 358), `tests/features_dhw.py` (34 of 34), `tests/structure.py`, `tests/class_ratchet.py`, `tests/env_drift.py --claims-only origin/main`, `tests/entities.py` (3291 of 3291), `tests/doc_claims.py` and `tools/pr/ci_predict.py --base origin/main` (no red predicted). `tests/harness_headers.py`: rc=1, 1 of 112 failed, the CPU bound of `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` (375.8 s over 240 s). That harness run at the same time at the head and at that `origin/main` took 382.9 s and 382.3 s of CPU with equal RESULT lines, so the red is this box's speed, not the merge. The rest of the scoped gate was not run at this head and is left to CI. The other figures were not re-taken.
- At this head, everything below it included, against origin/main `b669484abf32c74ee2fb01b441fda0407ac87a36`, 2026-12-24, each rc=0: `tests/structure.py` (`class_excess_loc` 16181 (main 16227), `max_class_loc` 7316 (main 7380), `module_excess_loc` 21328 (main 21371)), `tests/closure.py no-copies`, `tests/env_drift.py --claims-only b669484a`, `tests/features_inputs.py` (216 of 216, on `741a5378`, whose tree differs from this head only in closure records) and the D5 and D6 unit count (D5 `s2` 4133 of 4500). No other suite was run here after the merge; the rest is left to a cloud run and to CI.
- At `453644b5`, against origin/main `9737753e8f9473e53ee740f7aaa7e6ef498736cc`, 2026-12-24, each rc=0: `tests/structure.py` (`class_excess_loc` 16204, main 16306; `module_excess_loc` 21361, main 21452), `tests/closure.py no-copies`, `tests/env_drift.py --claims-only 9737753e` and the D5 and D6 unit count (D5 `s2` 4398 of 4500). No suite was run here after the merge; they are left to a cloud run and to CI.
- Finder harnesses, base then head. Their sources are on the `r12pre/find/*` refs the issues name, not in this tree:
  - `#4669` `tank_fall.py` (sha1 f7843755126c): cells booking over 5% of the dip 8 of 30, then 0 of 30, in each combi type; worst share 0.873, then 0.005.
  - `#4587` `k3_C_unseen_charge.py` (sha1 44aa2eed3492): `unseen_mode_noprobe_absorbed_kw` 4.000, then 0.000 kW. Null arms equal at both ends: no charge 0.000, seen mode -0.283, probe 0.000.
  - `#4670` `draw_censored.py` (sha1 499e1fc5138d): `solve_band_max` for store-only 1.50, cfg-low 1.50 and partial 1.80 kW, then 6.00 kW each. Null arms equal at both ends: uncensored 5.00, cfg-ok 6.00, cfg-low-learned 6.00. At the head it runs as this fixer's port, which passes the configured minimum as the third argument of `at_running_floor`.
  - `#4647` `pc_switch_back.py` (sha1 e55bcf93a68a): `leak_D_pos` for `no_valve` 0.0866, then 0.0289 K; `valve_upper_direct_slab` with `external_station` 0.0566, then 0.0000 K, `internal_coil` 0.0363, then 0.0190 K, `tank_in_tank` 0.0314, then 0.0105 K.
  - `#4434` `b3_booster_runs.py` (sha1 03912e4c1280): `rescues_booked` 0 at both ends, because its fake emits no state event. The companion check in `tests/features_inputs.py` fires the events: three runs between cycles book 3, a spanning run 1, a missed event 1, a missed off event 1, a released listener 0.
  - `#4726` `probe.py dhwl510` (sha1 727ed58f197a; pointed at line 527 at the head, where the guarded line moved): `differs=1` at both ends, as the issue's gap is a missing check, not a wrong value.
- `#4670` domain, held by `tests/features_dhw.py`: twelve-sample stores with a low draw of 1.5, 1.8 and 3.0 kW and 0 to 12 samples at 5.0 kW, 39 stores. 0 or 1 at the top learns the low draw (the residue), 2 to 6 refuse, 7 or more learn 5.0 kW.
- `#4756` seam sweep, `rg -n "unplanned_charge|UNPLANNED_CHARGE_RISE|dhw_seen|unseen_within|booster_rising_edge|claim_cycle_booster_edge|ChargeSettle\." custom_components/heatpump_optimizer/`: `heat_energy.py` (`#4587`, `#4647`), `pump_signals.py` (`#4434`), `dhw_learning.py` (`#4669`) and `coordinator.py` (its callers) are fixed here; `learning_freeze.py` reads the resulting flag and needs no change.

## Unpinned sites

none

## Architecture score

- coord_footprint: this change lowers it by three, 2519 at #4855's head and 2516 here; `_detect_immersion` goes from 16 statements to 12. Until #4907 is on main, the diff against main shows its ten statements: they hand a failed cycle's writes back, report a failed or refused write to the tick and keep a release to an absent entity owed, beside the actuation that owns them. They are answered in #4907's own body, and once it is merged this rise is gone from this diff. Measured with the score's own counter at `b669484a`, at #4855's head and at this change's last merge: 2512, 2519 and 2516.

## Red checks

- `governance / wave-script` at `81a35b0c` and, below #4843, `1959104b` and `c0d43e05`: `UNRECORDED-BARRIER: N-instrument-locator`. Not raised by this change: it came from `main` with #4870, and #4904 repaired it there; this head holds #4904. The cheaper detector is the script itself, run locally.
- `gate` at `81a35b0c`: it aggregates that red and runs that were cancelled before a verdict. It has no cause of its own.
- Reds at commits of the pull requests below this one (#4843, #4859, #4907, #4855): `governance / wave-script`, `arch-score / arch-score`, `tests / fast (3.14, 2/4)`, `(3.14, 3/4)` and `(3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`. This head holds those pull requests' heads. Each red was repaired or answered there, under their own `## Red checks`; none is raised by this change. The cheaper detectors are named there.
- `tests / nightly-status` at #4907's `8fefed0c` and `f57c2603`, #4855's `b1ba6677` and #4843's `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check.
- `tests / mutation` and `tests / mutation-autofix` at `ad1ea5dc9a`: the unpinned sites of finding 1, repaired here. The cheaper detector exists: `tools/pr/ci_predict.py` lists added unpinned sites before a handoff, and it lists none now.
- `tests / fast (3.14, 4/4)` at `ad1ea5dc9a`: `tests/class_ratchet.py`, N-swallowed-failure 56 over 54, inherited from main. Main repaired it in `0c3dbf01`, which this head contains; the script passes here. The same script runs locally before a handoff.
- `tests / closures` at `ad1ea5dc9a`: cancelled, no failing script named. No cheaper detector: the limit is the runner's.
- `gate` at `ad1ea5dc9a`: the aggregate of the above. It has no cause of its own.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: on `main` in `tests/entities.py`, on a line this pull request does not change. The template is rendered in a test and compared as text. No cheaper detector: the alert is CodeQL's own.

## Review residue and notes

- `#4670` residue: a store with fewer than two samples at the top, stated above with its release. Carry: dismissed: indistinguishable from a smaller pump, released by two overdraws
- Review note, `tests / fast (3.14, 4/4)` red on main: the instance is gone at this head. Carry: dismissed: repaired on main by 0c3dbf01
- Review note, ported harnesses and probes are the reviewer's own: answered by this fixer's runs under `## Figures`. Carry: dismissed: disclosure only, nothing owed

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

