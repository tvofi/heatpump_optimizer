# D5 round 12, late seats s4 to s10: the verifier's votes

Votes on 68 of 68 findings.

| id | vote | severity | finder | mine | still at main | kind | owner | duplicate of |
|---|---|---|---|---|---|---|---|---|
| D5-s4-01 | verify | low | 1 | 1 | True | text | custom_components/heatpump_optimizer/mixing_valve.py | - |
| D5-s4-02 | verify | low | 1 | 1 | True | text | custom_components/heatpump_optimizer/narrative.py | - |
| D5-s4-03 | weaken | low | 3 | 2 | True | text | custom_components/heatpump_optimizer/off_restore.py | - |
| D5-s4-04 | weaken | low | 35 | 28 | True | both | custom_components/heatpump_optimizer/optimizer.py | - |
| D5-s4-05 | weaken | low | 7 | 6 | True | text | custom_components/heatpump_optimizer/payload.py | - |
| D5-s4-06 | verify | low | 4 | 4 | True | text | custom_components/heatpump_optimizer/pump_signals.py | - |
| D5-s4-07 | verify | medium | 4 | 4 of 4 units; behaviour: 336 of 420 silent instants a week are not held for '10:00-11:00, 20:00-24:00', at baseline and main; 0 for the 20:00-23:00, 20:00-24:00 alone and 22:00-06:00 controls | True | both | custom_components/heatpump_optimizer/quiet_windows.py | - |
| D5-s4-08 | verify | low | 1 | 1 | True | text | custom_components/heatpump_optimizer/room_history.py | - |
| D5-s4-09 | verify | low | 2 | 2 | True | both | custom_components/heatpump_optimizer/room_record.py | - |
| D5-s4-10 | verify | low | 1 | 1 | True | text | custom_components/heatpump_optimizer/scenario_offer.py | - |
| D5-s4-11 | weaken | low | 9 | 8 of 9 units false | True | both | custom_components/heatpump_optimizer/services.py | - |
| D5-s4-12 | weaken | low | 3 | 2 | True | text | custom_components/heatpump_optimizer/setup_slots.py | - |
| D5-s4-13 | weaken | low | 6 | 5 | True | text | custom_components/heatpump_optimizer/store.py | - |
| D5-s4-14 | weaken | low | 26 | 25 | True | both | custom_components/heatpump_optimizer/sysid.py | - |
| D5-s4-15 | weaken | low | 25 | 24 of 25 units false | True | text | custom_components/heatpump_optimizer/thermal_model.py | - |
| D5-s4-16 | weaken | low | 9 | 8 | True | both | custom_components/heatpump_optimizer/topology.py | - |
| D5-s4-17 | verify | low | 3 | 3 | True | text | custom_components/heatpump_optimizer/valve_store.py | - |
| D5-s4-18 | weaken | low | 82 | 73 of 82 units false | partly (67 of 73: 65 of the first 71, and the two added on the read-back) | both | custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js | - |
| D5-s4-19 | weaken | low | 8 | 5 | True | text | custom_components/heatpump_optimizer/payload.py, store.py, www/heatpump-optimizer-card.js | - |
| D5-s4-20 | weaken | low | 347 | 341 | True | text | - | - |
| D5-s5-01 | verify | medium | 11 units; 2 of 2 same-length swaps draw no LINE_REVERT (0 perturbed) | 10 of 11 units contradicted by execution (f58b20f91e is an undefined term, not a false statement); CLI: 5 of 5 same-length-swap cases draw no LINE_REVERT (strong-test case included), 2 of 2 different-length controls draw it; on 3 of them the reverted fix passe | True | both | tools/audit/seat/mutant_run.py | - |
| D5-s5-02 | weaken | low | 20 units; 2 omitted ref families | 16 of 20 units contradicted; 030c34dac6 holds; 810e9f3adb, b7c0ed9ba8, bc574fe009 pedantic | True | both | tools/audit/seat/bus.sh | - |
| D5-s5-03 | verify | low | 1 stale plant; 4 units | --control rc 1 AssertionError; --perturb on F02, F03, F04, F13: 4 of 4 not +1; 4 of 4 units | True | both | tools/audit/classes/p2_fact_twice.py | - |
| D5-s5-04 | verify | low | 2 modes | 2 of 2 modes AssertionError before any count; --perturb 3 to 4, --null 0 | True | both | tools/audit/classes/n_step_grid.py | - |
| D5-s5-05 | weaken | low | 1; 3 units | 2 of 3 units; number_reading(unavailable) is an object | True | both | tools/audit/classes/p11_write_record.py | - |
| D5-s5-06 | verify | low | 1; 2 units | local-from-global shape reads False, direct global True; 2 of 2 | True | both | tools/audit/classes/n_uncleared_issue.py | - |
| D5-s5-07 | verify | low | 3 keys | 3 of 3 n_ keys unmatched; D2 flags a checked document | True | both | tools/audit/classes/n_silent_zero.py | - |
| D5-s5-08 | verify | low | 1; 2 units | other-module helper 1 seam, same-file 0; 2 of 2 | True | both | tools/audit/classes/n_swallowed_failure.py | - |
| D5-s5-09 | verify | low | 1 | 3 of 3 planted shapes contradict the header rules | True | both | tools/audit/classes/p1_nonfinite_input.py | - |
| D5-s5-10 | verify | low | 12 | 12 of 43 limits without a QUIET entry | True | text | tools/audit/classes/n_staleness.py | - |
| D5-s5-11 | verify | low | 3 figures | 105 is 95; 22 is 15 (two methods); store not among 7 pre-fix seams; direct-plus-coordinator importer counted via_coordinator | True | both | tools/audit/classes/n_leaf_imports_solver.py | - |
| D5-s5-12 | weaken | low | 1 key; 3 units | 2 of 3 units | True | text | tools/audit/classes/n_finally_return.py | - |
| D5-s5-13 | verify | low | 1; 2 units | _open_meteo.async_refresh listed; branch not taken; 2 of 2 | True | both | tools/audit/classes/n_solve_recompute.py | - |
| D5-s5-14 | verify | low | 2 re-cuts (stubbed gate) | 3 re-cuts over 45 minutes with the real step_gate | True | text | tools/audit/classes/n_stale_step_actuation.py | - |
| D5-s5-15 | verify | low | 38 units | 37 units on the read-back run (31 shared with the finder's 38; 7 of theirs join two sentences or fall under 40 words, 6 they missed); 37 at main | True | text | multiple (bus.sh, mutant_run.py, tools/audit/classes) | - |
| D5-s6-01 | verify | medium | 1 | 1 | True | behaviour | tools/merge/ledger_merge.py (with the writer tools/audit/fold_ledger.py) | - |
| D5-s6-02 | verify | low | 6 | 6 | True | text | - | - |
| D5-s6-03 | verify | low | 11 | 10 | True | both | tools/audit/carry_audit.py | - |
| D5-s6-04 | verify | low | 5 | 5 | True | both | tools/audit/check_scopes.py | - |
| D5-s6-05 | verify | low | 8 | 8 | True | both | tools/audit/seat/plan_page.py | - |
| D5-s6-06 | verify | low | 4 | 4 | True | both | tools/audit/seat/plan_phases.py | - |
| D5-s6-07 | weaken | low | 17 | 15 | True | both | tools/audit/seat/roster_lib.py | - |
| D5-s6-08 | weaken | low | 2 | 1 | True | text | tools/ci/shards.py | - |
| D5-s6-09 | verify | low | 6 | 5 | True | both | tools/merge/ledger_merge.py | - |
| D5-s7-01 | weaken | low | 20 facts in 15 units | 18 of 20 counted facts in 13 units; plus 3 uncounted ones confirmed; plus 7 missed | True | text | - | - |
| D5-s7-02 | verify | low | 169 | 439 | True | text | - | - |
| D5-s8-01 | weaken | low | 27 | 24 | True | both | tests/card.mjs (vacuous outdoor-node check) | - |
| D5-s8-02 | verify | low | 18 | 18 | True | text | - | - |
| D5-s8-03 | verify | low | 13 | 13 | True | text | - | - |
| D5-s8-04 | verify | low | 8 | 8 | True | both | tests/doc_claims.py (residue arm skips fi/nb/da) | - |
| D5-s8-05 | weaken | low | 8 | 6 | True | text | - | - |
| D5-s8-06 | weaken | low | 6 | 5 | True | text | - | - |
| D5-s8-07 | verify | low | 3 | 3 | True | text | - | - |
| D5-s8-08 | verify | low | 3 | 3 | True | text | - | - |
| D5-s8-09 | verify | low | 2 | 2 | True | text | - | - |
| D5-s8-10 | verify | medium | 334 | 354 | True | behaviour | tools/audit/text_ledger.py | - |
| D5-s8-11 | verify | low | 227 | 239 units on the read-back run: 221 in the finder's six files, 18 in card.mjs (a seventh file, all in comments text_ledger never lists) | True | text | - | - |
| D5-s9-01 | weaken | low | 143 | 122 of 143 units false | True | both | tests/entities.py | - |
| D5-s9-02 | verify | low | 4 | 4 of 4 units false | True | text | - | - |
| D5-s9-03 | weaken | low | 2 | 1 of 2 units false | True | text | - | - |
| D5-s10-01 | verify | low | 14 | 14 of 14 comment statements false; 11 of 12 usage lines dead; 15 and 4 classes against 6 and 3 | True | text | tools/policy/policy_lint.mjs | - |
| D5-s10-02 | verify | low | 5 | 5 | True | text | tools/plan/replan.py | - |
| D5-s10-03 | verify | low | 4 | 4 | True | text | tools/pr/ci_predict.py | - |
| D5-s10-04 | verify | low | 13 | 13 | True | text | .claude/workflows/web-fix-wave.js | - |
| D5-s10-05 | verify | low | 8 | 7 line citations + 1 attribution | True | text | tests/guard_pins.py | - |
| D5-s10-06 | verify | low | 1 | 1 | True | text | tests/gate_lock.py | - |
| D5-s10-07 | verify | low | 2 | 2 | True | text | tests/golden.py | - |
| D5-s10-08 | verify | low | 240 units / 335 sentences | 251 blocks / 345 sentences, longest 133 | True | text | the eight files | - |

## How the votes were made

One sub-verifier per seat directory, at most four at once, each with the verifier's contract and only its own findings.
The numbers were then read back at the baseline: the seats' own-harness runs were repeated, three checks were written anew (`harnesses/readback/`), and differences settled.
Not repeated on the read-back: the history scans of s5-01 and s6-01, `h_02.sh` of s5-02, the suite and mutant runs of s7-01, s8's line harness, five small s9 harnesses, and most runs at main.
The baseline is 3b7bae2f98, main is d61fb33c08.

One rule for a false unit, all seats: an executed check contradicts a present-tense count, line number, name, path or direction word.
A unit holds when it is stated history, a true but understated scope, or loose wording. Units that hold are listed per entry under `sentences_not_confirmed`.

## The three rated medium

- **D5-s5-01** verify, medium. Through the tool's own command line, 5 of 5 same-length string swaps draw no LINE_REVERT, 2 of 2 different-length controls do. In three cases the reverted fix passes its test and the run exits 0 in silence. `--probe` does refuse, and no production code line in the history scanned has the shape.
- **D5-s6-01** verify, medium. A real `git merge` of two appended `_rca` entries conflicts with the driver installed, and merges both once the file ends in a newline. It is no worse than having no driver, and nothing is lost.
- **D5-s8-10** verify, medium, and larger than claimed. By position 354 comments of `tests/card.mjs` are never listed (the finder matched by text and got 334), and 88 of the shipped card too, which the finding does not name. A planted 60-word sentence passes `comment_ratchet` in a skipped region of either file and is refused elsewhere.

## Behaviour found behind a false comment

- **D5-s4-07, medium**, `quiet_windows.py`: with two or more silent windows of which one ends at midnight, `next_gchv_window` never returns that window. For `10:00-11:00, 20:00-24:00`, 336 of 420 silent instants a week are not covered by the window handed to a GCHV pump, at the baseline and at main; three controls give 0 (`readback/gchv_midnight.py`).
- D5-s4-18: the card's process view ignored a flow meter on an install without a diverter. Fixed at main.
- D5-s4-04: the solar bias lowers the displace command for the first 8 hours, not only slab pre-heating. Real, but its comfort effect was not measured, so it is low here and not the medium first given.
- The rest are low and stand in each entry's `behaviour_candidates`.

## What differed from the first pass

- D5-s4-01: the sub-check refuted it as pedantry while its own number agreed with the finder. Now verify, low.
- D5-s4-11, 15, 18: four units first excused as pedantry are wrong counts or a wrong direction word. Now false.
- D5-s9-01: 122 of 143, not 85; D5-s9-02: 4 of 4, not 3. Stale lines, counts and paths had been excused there and counted against other seats.
- D5-s5-15: 37 units, not 38. D5-s8-11: 239, not 245.

## Counts of long sentences are not comparable between seats

The finders and the checks split sentences differently. D5-s7-02 is 169 when `;` and `:` end a sentence and 439 when they do not. The judge should fix one splitter before adding up s4-20, s5-15, s7-02, s8-11 and s10-08.

## Duplicates

None between these seats: no file is named by findings of two of them.
With D6 late (adcd13e8ca) no finding is a whole duplicate. One overlap: D5-s4-14's sweep that skips levels at an interval of 60 minutes or more is the mechanism behind two rows of D6-s11-10, whose harness is the better one. D6-s11-07 is in the same module as D5-s4-07 but another mechanism.

## Not checked

- Units the finders did not list were not searched for blind; those met on the way are under `missed_sentences`.
- Many comment checks are structural (ast, counts, existence), not executed behaviour; the rows say which.
- `tests/entities.py` was not run in full. The behaviour candidates of s7 and s9 were run against the named check, not the whole gate.
- Nothing ran in a real Home Assistant or against a GCHV pump.
- The seam rules of s8 were not run. Those of s4 and s9 replay the finder's own rows, so they do not enumerate.
