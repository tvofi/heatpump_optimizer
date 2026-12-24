# R12-MOVE-M1-INPUT-BOUNDARY: architect note (design, revision 1)

Size L, seam input boundary, ADR-R12-040. Findings re-measured at main `9f4fa043ef`. Texts read at `design-input/r12-finding-texts` `f6b271e88e`. Shape spiked: `proto/shape.patch`, evidence only, never merged. Paths without a directory are under `custom_components/heatpump_optimizer/`.

**Built from readable text (4):** D1-s2-10, D1-s2-79, D1-s3-84, D7-s3-05.
**Unbuilt, open carries of round 12 (4):** D1-s3-05, D1-s3-08, D1-s3-77, D1-s3-83 have no section at `f6b271e88e`. The fixer names them as unbuilt in the body. This note therefore gives `payload.py`, `replay_doc.py`, `assistant.py` and `tests/finite_boundary.py` no change. If a text lands first, the group needs a revision of this note.

**Stack on** `handoff/r12-merge3-4809` `ff96729efb`, which contains `handoff/r12-fix-4855-m1` `885689e75a` and `handoff/r12-fix-4854-rebuild3` `96442c2172`; or on main once they merge. The reason is the P1 row of `dev/audit/config/class_ratchet.json` and its enumerator, which that stack rewrites. The eight functions below are byte-identical at main, at those three heads, at `handoff/r12-fix-config-validation` `b7adcdb326` and at `handoff/r12-fix-nzone-schema` `ca6960e5ec`; the spike applies to each of the last two, and to the stack, without conflict. Both roster predecessors are in main (#4811, #4808).

## Owner

The codecs exist. `const.finite_float` owns "a raw value is a finite number or refused" and refuses booleans, NaN, infinities and overflow. `drift.utc_instant` owns "a stamp as an instant". The defect in all four findings is a reader that decides for itself. So the move is to make those readers callers, not to add a module. No concern has two owners: `config_flow._same_setting` compares two stored forms and decodes nothing, so its type rule stays there.

## Shape

No signature, payload key, entity attribute, option or store version changes.

| finding | site | main | change | spike |
|---|---|---|---|---|
| D1-s2-10 | `external_heat.py` `_decay` | confidence 1.6667 after a 60 min step back | elapsed below 0: `last_active = now`, elapsed 0 | 1.0 |
| D1-s2-79 | `inputs.py` `state_age` | ages 120 and 0 min for 60 min; error 120 | subtract `utc_instant` of both | 60 and 60; error 0 |
| D1-s3-84 | `open_meteo.py` `_parse_block` | keeps 2 of `[true, false]` | `finite_float(raw_v)`; None is skipped like a null | 0 |
| D7-s3-05 | `coordinator.py` `_fold_away` | accepts a boolean | both operands through `finite_float` | refused |
| | `thermal_model.py` `dhw_inlet_reference` | reads `True` as 1.0 degC | `finite_float(raw, mean)`, on a cache miss only | mean |
| | `config_flow.py` `_on_grid` | accepts step `True` | base and step through `finite_float` | value unsnapped |
| | `config_flow.py` `_same_setting` | `True` equals `1`, `1.0`, `"1"` | exactly one side a boolean: not the same | refused |

- **Fade.** Restarting `last_active` bounds the fade to one `decay_minutes` after any step back. Bounding elapsed at zero alone (the finder's perturbation) also ends the reading above 1.0, but then holds full confidence until the clock catches up: after a one-day step, a day. `_decay`'s own docstring calls believing too long the expensive direction.
- **Inlet cache.** `True == 1.0`, so the cache key gains the value's class. Otherwise a boolean and a real 1.0 degC reading share an entry. The property costs about 100 ns against 90 ns on main; decoding before the key costs about 440 ns, so it is refused.
- **Reachability, for the body.** The reader passes a UTC `now`, and Home Assistant stamps states in UTC, so D1-s2-79 is a contract of `state_age`, not a wrong age seen today. No in-tree writer sets a boolean inlet or grid step.

**Invariants kept.** `state_age` stays signed and gives None for a naive or missing stamp. `_age_gate` and `age_of` still refuse a future stamp. Numeric text is still accepted by the weather parser. A null, NaN, negative or implausible sample is still dropped. `_same_setting("5", 5)`, `(5, 5.0)` and `(True, True)` stay true.

**Traced tails.** `state_age` -> `state_stamp`, `utc_instant` (naive input is excluded before the call); `inputs.py` -> `drift.py` -> `const.py` is a new edge without a cycle or a Home Assistant import. `_same_setting` has five calls: `_omit_unstored_computed`'s neighbourhood (two), the hot-water and absent-fallback filters (two) and the wood step (one). In each, a boolean against a number now counts as an answer and is stored as posted.

## Alternatives that lost

- A new `PureInputBoundary` module (the ADR's name): over 30 modules already import `finite_float`. A second owner of the same rule is class P2, and the ADR predicts dS 0 either way. The ADR's decision, one codec that readers call, is met.
- One more `isinstance(x, bool)` per site: the state that produced these findings.
- Migrating every flagged P1 seam here: 71 remain on the stack, most in other groups' files, and no text of this group names them.

## Sibling sites

Enumerators: `python3 tools/audit/classes/p1_nonfinite_input.py` (P1), `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py` (P7), `git grep -nE '1(\.0)? - .*elapsed' -- custom_components` (the fade shape).

- Fade shape: `_decay` is the only site.
- **Covered:** `open_meteo.py` `_should_refresh`, the same step-back fault in the same file. A negative age blocks refreshes until the clock catches up; it now refreshes.
- P1 seams flagged: 38 -> 34 at main, where 39 is recorded; 75 -> 71 on the stack, where 75 is recorded. The fixer records its own reading.
- **Lead, not judged:** `store._number` and `drift._finite_floats` raise `OverflowError` on an integer of 400 digits. Whether the storage reader can deliver one was not measured. `assistant._validate_number` does the same at main, and `b7adcdb326` fixes it. Carry: R12-CLASS-CLOSE-PRODUCT.

## D12 matrix

Rows from `python3 -I tools/audit/enumerate.py d12-cells`, those a changed function can reach.

| setup | behaviour after |
|---|---|
| **null control**: optional keys absent | no changed branch is reached; 57 golden scenarios show no drift |
| DHW on, inlet sensor absent | configured mean or seasonal model, same float |
| DHW on, inlet sensor present | same float; None, NaN or a boolean gives the mean |
| DHW off / diverter | the inlet property returns the same float on both |
| external heat: inferred, or wood tank pair | same fade; restarted after a step back; an empty wood tank still ends it at once |
| external heat: explicit entity | overrides the inference as before; its release fades as above |
| Open-Meteo on | same series; boolean samples dropped; refresh survives a step back |
| Open-Meteo off, irradiance sensor or none | `_parse_block` not reached |
| away setback on / off or recovering | same floor for numbers / view unchanged |
| buffer, mixing valve, extra heat, one or two zones | touched only through `state_age` for a configured sensor; same ages in UTC |

## Evidence for the fixer, by file

New checks go in the files below, not in `tests/features.py`. One existing counter there changes (last bullets). No golden moves and no claim file changes.

| file | failing test first | null control |
|---|---|---|
| `tests/features_inputs.py` | `_decay` at -60 min gives 1.0, then 0 at `decay_minutes` after the restart; `_fold_away` and the inlet with `True`; `True` then 1.0 gives 1.0 | 0 and 30 min give 1.0 and 0.6667; real numbers unchanged |
| `tests/dst_checks.py` | `state_age` over 60 min at both 2026 changes in one ZoneInfo | a January hour; a naive stamp gives None |
| `tests/open_meteo.py` | `[true, false]` keeps 0; `_should_refresh` after a step back | `["1.5", "2"]` keeps 2; age 0 does not refresh |
| `tests/config_flow_steps.py` | `_on_grid` with step `True`; four mixed `_same_setting` pairs | the three pairs named under Invariants |

- **Finders' harnesses** are not on origin. `proto/probe.py` rebuilds each Metric line; run it at both ends as `PYTHONPATH=tests/hastub python3 proto/probe.py` from the tree under test.
- **Mutation targets:** the `elapsed < 0.0` guard and its assignment; `utc_instant` on either operand; the `value is None` arm; the class in the cache key; the `is None` arms in `_fold_away` and `_on_grid`; the boolean guard in `_same_setting`; `timedelta(0) <=`. Pins under `tests/mutation_ledger/killed_by/` for these functions, and the two `_parse_block GUARD_OFF` rows of `tests/mutation_survivors.json`, are keyed on replaced lines.
- **Spike runs at main:** 13 of 15 scripts pass: the seven `features_*` files, `entities.py`, `finite_boundary.py`, `config_flow_steps.py`, `open_meteo.py`, `dst_checks.py`, `golden.py`. `tests/features.py` fails 1 of 6487: `R9-F2.2 D9-s1-71` proves the inlet memo by counting `np.isfinite` calls, now 0. `structure.py` exits 2 only for the improved row below. The fixer moves that counter in place to `thermal_model.finite_float` and keeps the expected 1. On the spike, 50 reads call it once, and 50 times with the memo cleared, so the check keeps its strength.
- **Budgets:** no raise. `class_excess_loc` improves 16306 -> 16305; the fixer records it. A first draft breached two budgets by 3 and 2 lines, so keep the one-line comment in `_decay`.

## Files, order and carries

- **decision: orchestrator.** D7-s3-05 needs `coordinator.py`, `thermal_model.py` and `config_flow.py`, which the roster's `files` for this group omits, plus `tests/features.py`, the four test files above and `dev/audit/config/class_ratchet.json`. `coordinator.py` and `config_flow.py` are hot; this group's hunks there are 12 and 7 changed lines. No p1/p2 split: nothing new is registered.
- **After:** the stack above. `handoff/r12-fix-config-validation` and `handoff/r12-fix-nzone-schema` may merge on either side. **Before:** R12-CLASS-CLOSE-PRODUCT.
- **Text rule:** the diff changes no sentence described by D5-s4-05, D5-s4-20, D5-s8-04 or D5-s8-09; each stays with its text group. #4387, #4388, #4389 and #4393 have no section among the texts read; the fixer checks its comment hunks against those issues. No page under `docs/` describes a changed behaviour.
