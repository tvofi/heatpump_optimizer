# R12-MOVE-M1-INPUT-BOUNDARY: architect note (design, revision 3)

Size L, seam input boundary, ADR-R12-040. Findings re-measured at main `29be5a7849`. Texts read at `design-input/r12-finding-texts` `270ae5a772`. Revision 3 answers `design-verdict/r12-m1-input-boundary` `544e81a35a`: a second step-back enumerator, and `coordinator.py` left out by the orchestrator's ruling. The other code is that of revision 2. Shape spiked: `proto/shape.patch`, evidence only, never merged. Paths without a directory are under `custom_components/heatpump_optimizer/`.

**Built from readable text (5):** D1-s2-10, D1-s2-79, D1-s3-84, D7-s3-05 (3 of its 4 checks), and D14-s3-93, carried to this group by the orchestrator on 24 December; its text is `report.md` at `handoff/audit-r12-judge-unregistered` `da482b32d7`.
**Unbuilt, open carries of round 12 (4):** D1-s3-05, D1-s3-08, D1-s3-77, D1-s3-83 have no section at `270ae5a772`. Ruled by the orchestrator: the group goes ahead without them, and these stay open carries of this group. The fixer names them as unbuilt in the body. `payload.py`, `replay_doc.py`, `assistant.py` and `tests/finite_boundary.py` get no change.

**Stack on** `handoff/r12-merge3-4809` `b78926586b`, beside which `handoff/r12-fix-4855-m1` and `handoff/r12-fix-4854-rebuild3` are both at `b1ba6677b1`; or on main once they merge. The reason is the P1 row of `dev/audit/config/class_ratchet.json` and its enumerator, which that stack rewrites. The spike applies to main, to those heads and to `handoff/r12-fix-config-validation` `9c9b00685e` without conflict. On `handoff/r12-fix-nzone-schema` `2d9479b74e` only the import line of `thermal_model.py` conflicts. Both roster predecessors are in main (#4811, #4808).

## Owner

The codecs exist. `const.finite_float` owns "a raw value is a finite number or refused" and refuses booleans, NaN, infinities and overflow. `drift.utc_instant` owns "a stamp as an instant". The defect in the first four findings is a reader that decides for itself. So the move is to make those readers callers, not to add a module. No concern has two owners: `config_flow._same_setting` compares two stored forms and decodes nothing, so its type rule stays there. `const.typed_number` is new, beside `finite_float`: it passes an int or a float and gives None for text, a boolean and any other type. It decides which types a seam reads; `finite_float` still decides what is finite. For D14-s3-93, `valve_store.py` owns whether a plant couples; `wood_coupled` names the test `wood_coupling_kw` already makes, and `external_heat.py` asks it.

## Shape

No existing signature, payload key, entity attribute, option or store version changes.

| finding | site | main | change | spike |
|---|---|---|---|---|
| D1-s2-10 | `external_heat.py` `_decay` | confidence 1.6667 after a 60 min step back | elapsed below 0: `last_active = now`, elapsed 0 | 1.0 |
| its siblings, ruling (a) | `early_cutoff.py` `allow_on` | set back 60 min: the plan's "on" waits 70 min | `held.cut_at = min(held.cut_at, now)` | 10 min |
| | `sysid.py` `_probe_waits` | set back a day: 8 days, "ran -1.0 days ago" | a stamp after `now_s` is left out of the `max` | allowed |
| | `sysid.py` `_fit_waits` | the same | waits only for `0.0 <= days < minimum` | allowed |
| D1-s2-79 | `inputs.py` `state_age` | ages 120 and 0 min for 60 min; error 120 | subtract `utc_instant` of both | 60 and 60; error 0 |
| D1-s3-84 | `open_meteo.py` `_parse_block` | keeps 2 of `[true, false]` | `finite_float(raw_v)`; None is skipped like a null | 0 |
| D7-s3-05, 3 of 4 | `thermal_model.py` `dhw_inlet_reference` | reads `True` as 1.0 degC | `finite_float(typed_number(raw), mean)`, on a cache miss only | mean |
| | `config_flow.py` `_on_grid` | accepts step `True` | base through `finite_float`, step also through `typed_number` | value unsnapped |
| | `config_flow.py` `_same_setting` | `True` equals `1`, `1.0`, `"1"` | exactly one side a boolean: not the same | refused |
| | `coordinator.py` `_fold_away` | accepts a boolean | **not in this group**: carried by name to R12-SEAM-inputs-freshness-F | unchanged |
| D14-s3-93 | `external_heat.py` `account_provenance` | one cycle without a pump-heat reading: 8.99 -> 0 kWh, fire share 0 -> 1, 6.53 kWh excess free heat over 6 h | coupling unknown on a joined plant: credit 0 and keep the split; a missing tank energy keeps the split and its anchor, in a new `_split_wood_energy` | 8.99 kWh, share 0, excess 0 |

- **Provenance.** `wood_coupling_kw` gives None for "no coupling" and for "not known", and the caller booked 0 for both. Now only a plant without coupling books 0. While the pump's heat or the buffer is unread, the pump-origin energy is still debited with the tank's own fall. While the tank's energy is unread, nothing is booked; the anchor is kept, and after an hour it is dropped as today. So a two-hour gap also keeps the split, held to the tank's energy when it is read again. The four-argument call stays, because the judge's harness wraps it.
- **Fade.** Restarting `last_active` bounds the fade to one `decay_minutes` after any step back. Bounding elapsed at zero alone (the finder's perturbation) also ends the reading above 1.0, but then holds full confidence until the clock catches up: after a one-day step, a day. `_decay`'s own docstring calls believing too long the expensive direction.
- **Cut-off.** `allow_on` protects the pump's off time, so it restarts the window as the fade does: a step back of two seconds must not release the pump early. The hold then lasts `MIN_OFF` from the first question asked after the step.
- **Experiment clocks.** A run stamped ahead of the clock is an unknown age, as `DrawRange.learned_max_kw` already reads it, so it does not postpone a run. `_probe_waits` leaves the stamp out rather than bounding the result: the store keeps the old stamp, and a bound would allow a probe again after every probe. With the shape, a second probe an hour after the first is refused.
- **Text and numpy, ruling (b).** `finite_float` alone would start to read `"20"`, `np.float32(20)` and `np.int64(20)` at `dhw_inlet_reference` and the step of `_on_grid`. `typed_number` keeps all three refused at both, as at main: the mean 10.0, unsnapped. `np.float64` is a float and is read, as at main.
- **NaN.** A NaN step raises ValueError in `_on_grid` at main and now leaves the value unsnapped.
- **Inlet cache.** `True == 1.0`, so the cache key gains the value's class. Otherwise a boolean and a real 1.0 degC reading share an entry. The property costs about 100 ns against 90 ns on main; decoding before the key costs about 440 ns, so it is refused.
- **Reachability, for the body.** The reader passes a UTC `now`, and Home Assistant stamps states in UTC, so D1-s2-79 is a contract of `state_age`, not a wrong age seen today. No in-tree writer sets a boolean inlet or grid step. The check left out, `_fold_away`, is not reachable with a boolean either: both its operands come through `EntryConfig`, whose parser is `finite_float` (measured in the review), so D7-s3-05 stays open at 1 of 4 without a wrong value today.

**Invariants kept.** `state_age` stays signed and gives None for a naive or missing stamp. `_age_gate` and `age_of` still refuse a future stamp. Numeric text is still accepted by the weather parser. A null, NaN, negative or implausible sample is still dropped. `_same_setting("5", 5)`, `(5, 5.0)` and `(True, True)` stay true.

Numeric text and numpy scalars are still refused at the two sites above.

**Traced tails.** `state_age` -> `state_stamp`, `utc_instant` (naive input is excluded before the call); `inputs.py` -> `drift.py` -> `const.py` is a new edge without a cycle or a Home Assistant import. `_same_setting` has five calls: `_omit_unstored_computed`'s neighbourhood (two), the hot-water and absent-fallback filters (two) and the wood step (one). In each, a boolean against a number now counts as an answer and is stored as posted. Two more users get it through the assistant flow, `_revalidate_items` and `_kept_review_changes` in `assistant_flow.py`: with a stored `1` and a posted `True`, the review drops the answer today and now keeps it; `(5, "5")` is dropped on both. `allow_on` -> `_exempt` and `_probe_waits` -> `DrawRange.probe_since`, `learned_max_kw` are unchanged and read no new state. `_split_wood_energy` -> `wood_coupled` reads the plant only.

## Alternatives that lost

- A new `PureInputBoundary` module (the ADR's name): over 30 modules already import `finite_float`. A second owner of the same rule is class P2, and the ADR predicts dS 0 either way. The ADR's decision, one codec that readers call, is met.
- Returning two kinds of None from `wood_coupling_kw`: its test in `tests/features_model.py` pins None for each missing reading, and a caller would still have to ask why.
- One more `isinstance(x, bool)` per site: the state that produced these findings.
- `finite_float` alone at the two sites: it admits text, which no finding asks for.
- An `isinstance` check kept at each of the two sites: the P1 enumerator flags that form, and it is the state that produced D7-s3-05.
- One shared clamped clock helper for all the step-back sites: the right answer after a step differs (restart a hold, forget a run, refresh at once), and 51 comparisons lie in other groups' files or concerns.
- Migrating every flagged P1 seam here: 72 remain, most in other groups' files, and no text of this group names them.

## Sibling sites

Enumerators: `python3 tools/audit/classes/p1_nonfinite_input.py` (P1), `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py` (P7), and for the step back two commands committed on this ref and run from the tree under test. `python3 -I proto/elapsed_window.py` lists each comparison of an elapsed time with a window, and each fade, that has no lower bound; `--all` adds the bounded ones. At main: 57 open, 24 bounded, 25 that ask only for a sign. It follows a name only inside one function, so `python3 -I proto/elapsed_across.py` adds the ages that arrive through a helper's or method's result, an argument or an attribute: 19 more at main and on the spike, the review's sites among them.

**What neither sees:** an age passed in a dict entry, a tuple or a container, one read back from the store, and an index made from an age (`deadline_step` in `dhw_planner.py`). The second matches by bare name, so its lines are candidates; each is placed below. `git grep -nE '_utc_age_seconds|_age_s\(|hours_since|age_minutes'` was read beside it. Its other hits hold no open window: `_outage_reading` asks for the sign, `pairs_interval` is bounded at 0.05 and 2 h, and the rest index a plan, publish or log.

- **Covered (5):** `_decay`, `_should_refresh` in `open_meteo.py` (a negative age blocks refreshes; it now refreshes), `allow_on`, `_probe_waits`, `_fit_waits`. The spike lists 54: the two that correct the stamp itself, `allow_on` and `_probe_waits`, stay listed.
- **No fault, first command (7):** `_decide` and `write_displace` in `heat_curve.py` use `time.monotonic()`; `observe` in `duty_ledger.py` takes `start` from the same `now` (smallest elapsed over a day: 0.0 s); `_dhw_inlet_c` asks `age_of`, which refuses a future stamp; `channel_pins` in `manual_plan.py` compares the plan's slots; `_unadoptable` and `identify` in `sysid.py` compare a half-width and the order of two samples.
- **No fault, second command (13):** `classify` and `_write_persistent_target` in `heat_curve.py`, through `_age_s`: its docstring states that the grace and the dwell hold until the clock catches up. `_cycle_guard` in `early_cutoff.py`: its comment states that a stamp ahead of the clock is an unknown run, and the cost is a cut-off that waits (10 and 70 min). `hold_supply` in `supply_hold.py` (2): an unknown age holds nothing. `_age_gate` in `inputs.py`: a future stamp reads as stale. `_plan_summary` in `diagnostics.py`: a future stamp gives the published flag. `book_leg` in `dhw_approach.py`: the caller asks `minutes >= 0.0`. `async_learn` in `dhw_learning.py` and `fold_buffer_cooling` in `fabric_learning.py` (2): bounded on both sides in separate statements, so one sample is dropped. `_clipped_refit_scale` in `accuracy.py`: the span between the first and last sample. `unplanned_charge` in `heat_energy.py`: a temperature rise, not an age.
- **Carried by name to R12-SEAM-inputs-freshness-F:** `_plan_is_stale` in `coordinator.py`, through `_plan_age_minutes`, clamped at 0. The plan reads stale after 91 min, and 151 or 1531 min when set back 60 min or a day; until then the pump keeps following it. `_fold_away` (D7-s3-05) goes to the same group.
- **Carried by name to R12-CLASS-CLOSE-PRODUCT, second command (5 comparisons).** Set back 0, 60 min and a day:
  - `_close` in `heat_energy.py` (2): the open span waits for the clock, then books the energy of the real time over the short clock time. A steady 4 kW counter closes 5.7 kWh in 1.42 h, 9.7 kWh in 1.42 h (6.8 kW), and is refused as a counter rollover after 1525 min. This one gives a learner a wrong number, not only a delay; take it first.
  - `read` in `pump_signals.py`: the last good mode is dropped after 181, 241 and 1621 min (age against the limit run, the branch read).
  - `_dhw_legionella_due` in `dhw_planner.py`, through `hours_since` in `legionella.py`, clamped at 0: a 5 day minimum interval opens after 7200, 7260 and 8640 min. The hard deadline in the same function and `check_mode_block` in `legionella.py` read the same value, so the repair belongs in `hours_since`.
  - `_heated` in `duty_switch.py`, through `source_leg_s` from `pump_arbiter.py`: a real leg reads as too short, and one episode is not opened (read, not run).
- **Carried by name to R12-CLASS-CLOSE-PRODUCT, first command (45 comparisons).** Each is one-sided, so a step back of d lengthens its window by d. Measured by calling the function, minutes until it acts with the clock steady and set back 60 min: `return_heating` 5 and 65, `pump_arbiter.hold` 1 and 61, `floor_return_silence` 60 and 120, `throttled` 1 and 61, `limited_answer` 1 and 61, `SnapshotRing.due` 10080 and 10140 (`proto/step_back.py`). With `observe` and `_fit_waits`, that runs all five candidates the review named. The other 38 are read from the code, not run: `__init__.py` `_take_fresh_handover`; `assistant_flow.py` `_pop_staged_proposal`; `boost.py` `persist_room_source`, `hold_off`; `coordinator.py` `_update_snow_memory`, `_maybe_run_fuse_advisor`, `_command_frequency`; `debugger.py` `sample`, `record` (3); `dhw_learning.py` `classify`; `disinfection.py` `release`; `draw_range.py` `_segment_row`, `take_pass`; `drift.py` `release_if_starved`; `duty_ledger.py` `close` (2); `duty_switch.py` `served_leg`, `note_pass`; `fault_hold.py` `holding`; `learner_progress.py` `snapshot_rates`; `legionella.py` `days_since_confirmed`, `async_track`, `async_track_cycle` (2); `pump_arbiter.py` `_feedback` (2), `_sampled`, `_kept`, `pass_origin`, `_leased`, `_edited`; `room_source.py` `_unknown_reason`; `sysid.py` `step` (3); `wear.py` `confirm`.
- **D14-s3-93:** `account_provenance` is the only caller of `wood_coupling_kw`. All four readings that can be missing take one of the two branches and are measured in `proto/provenance_gap.py`: pump heat, buffer, pump tank and wood top each go from 0 kWh at main to 8.99 kWh.
- P1 seams flagged: 75 -> 72 at main, where 75 is recorded. The fixer records its own reading.
- **Lead, not judged:** `store._number` and `drift._finite_floats` raise `OverflowError` on an integer of 400 digits. Whether the storage reader can deliver one was not measured. `assistant._validate_number` does the same at main, and `handoff/r12-fix-config-validation` fixes it. Carry: R12-CLASS-CLOSE-PRODUCT.

## D12 matrix

Rows from `python3 -I tools/audit/enumerate.py d12-cells`, those a changed function can reach.

| setup | behaviour after |
|---|---|
| **null control**: optional keys absent | no changed branch is reached; 57 golden scenarios show no drift |
| DHW on, inlet sensor absent | configured mean or seasonal model, same float |
| DHW on, inlet sensor present | same float; None, NaN or a boolean gives the mean |
| DHW off / diverter | the inlet property returns the same float on both |
| external heat: inferred, or wood tank pair | same fade; restarted after a step back; an empty wood tank still ends it at once |
| wood tank joined to the buffer | split kept through a missing reading; same split when all are read |
| wood tank separate, or not modelled | pump-origin 0 and share 1, with or without a gap |
| external heat: explicit entity | overrides the inference as before; its release fades as above |
| Open-Meteo on | same series; boolean samples dropped; refresh survives a step back |
| Open-Meteo off, irradiance sensor or none | `_parse_block` not reached |
| pump switch and room thermometer (cut-off) / either absent | same hold; at most `MIN_OFF` after a step back / no cut on record, returned as given |
| experiments on, with or without a draw meter | same clocks for past stamps; one ahead of the clock no longer waits |
| options and assistant forms | unchanged for `("5", 5)`, `(5, 5.0)`, `(True, True)` and numeric grid steps; a boolean against a number is an answer |
| buffer, mixing valve, extra heat, one or two zones | touched only through `state_age` for a configured sensor; same ages in UTC |

## Evidence for the fixer, by file

New checks go in the files below, not in `tests/features.py`. One existing counter there changes (last bullets). No golden moves and no claim file changes.

| file | failing test first | null control |
|---|---|---|
| `tests/features_inputs.py` | `_decay` at -60 min gives 1.0, then 0 at `decay_minutes` after the restart; the inlet with `True`; `True` then 1.0 gives 1.0; a joined plant with each of the four readings missing for one cycle keeps 8.99 kWh and share 0 | 0 and 30 min give 1.0 and 0.6667; real numbers unchanged; `"20"`, `np.float32(20)` and `np.int64(20)` refused at the inlet, before and after; separate tanks stay at 0 kWh and share 1 |
| `tests/features_actuation.py` | `allow_on` 60 min back: refused, then allowed `MIN_OFF` later; `_probe_waits` and `_fit_waits` a day back give None; a probe under the new clock then waits | refused at 0 min and allowed at 10 min; refused at 1 day and allowed at 7 |
| `tests/dst_checks.py` | `state_age` over 60 min at both 2026 changes in one ZoneInfo | a January hour; a naive stamp gives None |
| `tests/open_meteo.py` | `[true, false]` keeps 0; `_should_refresh` after a step back | `["1.5", "2"]` keeps 2; age 0 does not refresh |
| `tests/config_flow_steps.py` | `_on_grid` with step `True` and with NaN; four mixed `_same_setting` pairs; the assistant review keeps a posted `True` over a stored `1` | the three pairs named under Invariants; step `"20"` and the two numpy scalars leave the value unsnapped, before and after; the review drops `(5, "5")` |

- **D14-s3-93:** run the judge's harness at both ends, `harness/judge_unregistered.py` arm `s3_03` at `da482b32d7`; on the spike it gives 0.00 kWh excess, and its perturbation and both null controls are unchanged.
- **Finders' harnesses** of the other four are not on origin. `proto/probe.py` rebuilds each Metric line; run it at both ends as `PYTHONPATH=tests/hastub python3 proto/probe.py` from the tree under test.
- **Text pins** pass at main and on the fix. Their proof is a mutant: `typed_number` returning `value` unchanged must fail both sites.
- **Mutation targets:** both conditions in `_split_wood_energy`; `wood_coupled` in `account_provenance`; both halves of `typed_number`; the `min` in `allow_on`; `t <= now_s`; `0.0 <=` in `_fit_waits`; the `elapsed < 0.0` guard and its assignment; `utc_instant` on either operand; the `value is None` arm; the class in the cache key; the `is None` arms in `_on_grid`; `mixed` in `_same_setting`, and its `not`; `timedelta(0) <=`. Pins under `tests/mutation_ledger/killed_by/` for these functions, and the two `_parse_block GUARD_OFF` rows of `tests/mutation_survivors.json`, are keyed on replaced lines.
- **Spike runs at main `29be5a7849`,** without the `coordinator.py` hunk: 15 of 17 scripts pass (the review saw one check fail in `features_model.py` and one in `finite_boundary.py`, on main too; both pass here, so read them again before blaming the branch): the seven `features_*` files, `entities.py`, `finite_boundary.py`, `config_flow_steps.py`, `open_meteo.py`, `dst_checks.py`, `block_duty.py`, `physics_metamorphic.py`, `golden.py`. `tests/features.py` fails 1 of 6487: `R9-F2.2 D9-s1-71` proves the inlet memo by counting `np.isfinite` calls, now 0. `structure.py` exits 2 only for the improved row below. The fixer moves that counter in place to `thermal_model.finite_float` and keeps the expected 1. On the spike, 50 reads call it once, and 50 times with the memo cleared, so the check keeps its strength.
- **Budgets:** no raise. At main `29be5a7849`, `structure.py` on the spike: `class_excess_loc` improves 16209 -> 16205; the fixer records it. `module_excess_loc` stays at its budget of 21365. The spike pays for the lines the `_fold_away` hunk used to pay: the walrus forms in `_same_setting` (2) and in the cache test of `dhw_inlet_reference` (1). A guard inside `_update_displacement` breached `functions_cc_over_15` by 1, hence `_split_wood_energy`. Keep these forms.

## Files, order and carries

- **Roster row, by the orchestrator's rulings.** D14-s3-93 is this group's, and D7-s3-05 reads "3 of 4". `coordinator.py` is not in `files`, and the group holds no coordinator slot. The group's `files` gain `thermal_model.py` and `config_flow.py`, plus `const.py`, `early_cutoff.py`, `sysid.py`, `valve_store.py` (for D14-s3-93), `tests/features.py`, `tests/features_inputs.py`, `tests/features_actuation.py`, `tests/dst_checks.py`, `tests/open_meteo.py`, `tests/config_flow_steps.py` and `dev/audit/config/class_ratchet.json`. `config_flow.py` is hot; this group's hunks there are 10 changed lines. No p1/p2 split: nothing new is registered.
- **After:** the stack above. `handoff/r12-fix-config-validation` and `handoff/r12-fix-nzone-schema` may merge on either side. **Before:** R12-CLASS-CLOSE-PRODUCT.
- **Overlap:** `design/learners-sysid-f` `c057a1ae2d` changes the one-hour limit inside `account_provenance` and edits `sysid.py`. Whichever merges second passes the limit through `_split_wood_energy` and runs both harnesses again; the order is the orchestrator's.
- **Carries owed:** the two groups named under Sibling sites; the orchestrator puts them in their briefs.
- **Text rule:** the diff changes no sentence described by D5-s4-05, D5-s4-20, D5-s8-04 or D5-s8-09; each stays with its text group. #4387, #4388, #4389 and #4393 have no section among the texts read; the fixer checks its comment hunks against those issues. No page under `docs/` describes a changed behaviour.
