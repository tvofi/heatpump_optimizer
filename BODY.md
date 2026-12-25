Tests only. The ledger of surviving mutants (`tests/mutation_survivors.json`) loses 127 of its 366 rows: each is now killed by a named check, or carries a proof that no test can tell it from the original. No file of the integration changes.

Refs #4700 (its four modules are part 1's).

## Base

Stacked on batch D1, `handoff-wip/r12-batch-d1` at `2a8916addd914e0c37f925dba6213fc30d3e0ad0`, which holds main `638ef80fdb1f990188cb8d0341f410251e81b5bf`. It merges after D1. The diff to read is `2a8916addd914e0c37f925dba6213fc30d3e0ad0..HEAD`, two commits; the delta since the reviewed head is `24e881b9640683a1f26765c9f97c1ef37195ed7f..HEAD`, one line.

## What is in scope, and how it was derived

- **Batch D2's modules**: `git diff --name-only $(git merge-base 2a8916addd914e0c37f925dba6213fc30d3e0ad0 07fa5c7ba0e7ce3233dddb07025105b135a92d6c) 07fa5c7ba0e7ce3233dddb07025105b135a92d6c`.
- **Batch E's modules**: the same command for each head the roster notes send to batch E: R12-SEAM-actuation-feedback (`d3cb0804`, `ea7c31a7`), R12-MOVE-M2-SOLVE-PIPELINE (`7c0516c9`; `7b2942ed` is already in the base), R12-SEAM-structure-counters-F (`cdd6d942`), R12-MOVE-M6-SOLVE-FRAME (`161aeadf`), R12-OWNER-POWER-SWITCH-ON-STOP (`45a2f8b8`). R12-SEAM-solver-objective's `94f917da` is not on origin. Its roster files (`optimizer.py`, `thermal_model.py`) stand in for it, and both are D2's anyway.
- **Out, with a ledger row, for part 3**: `__init__`, `accuracy`, `away`, `const`, `dhw_planner`, `disinfection`, `external_heat`, `fabric_learning`, `flow_lift`, `freq_control`, `grid_fee`, `inputs`, `ledger`, `open_meteo`, `optimizer`, `plan_slots`, `pump_schedule`, `pump_signals`, `pv`, `repairs`, `sysid`, `tariff`, `thermal_model`, `valve_store`: 212 rows. Part 1 has 27.
- **In**: `comfort_learning`, `curve_learning`, `defrost`, `dhw_draws`, `dhw_learning`, `dhw_schedule`, `mixing_valve`, `modbus_prefill`, `power_guard`, `presets`, `price_model`, `wear`, `wood_fuel`: 127 rows.

Four unpinned anchors of these modules that the register does not hold are settled too: `dhw_learning.py` d186cb3a and f91e5d03, `modbus_prefill.py` 0f6a6bba, `wood_fuel.py` da9e8e97.

## What it adds

One section, "Ledgered survivors", in each of `tests/features_model.py`, `features_plan.py`, `features_dhw.py`, `features_actuation.py` and `features_surface.py`, by the seam table of `dev/audit/harnesses/features_freeze.py`. The name the brief offers, `tests/features_survivors_p2.py`, is refused by that check ("named for no seam"), and a new script would raise `script_runs_per_push`.

131 anchors hold 143 mutants. 92 anchors get a `killed_by` row and 39 a `survivor_triage` row marked equivalent, each with its reason. Two of the 92 need a word:

- `dhw_learning.py` `StandbyCooling.async_learn` 08ecedb1 covers two mutants. The one on the end temperature is killed. The one on the start temperature is equivalent, and the row says why. The nightly will report that twin as a pin not reproduced.
- `modbus_prefill.py` 0f6a6bba is no real mutant: the operator turns the binary literal into a syntax error, so any importing script goes red. A check pins what the bitmap means instead.

The carries of the group's roster row for these modules are all in the 131, with the verdict the carry expected: `dhw_learning` b8859417, c7a29902 and 9d847e0f, `dhw_schedule` 074236ef, `power_guard` 792d45f8, `wood_fuel` df0ba9d0, `modbus_prefill` 0c6e434d.

## Combination matrix

No row can move: the integration's code is byte-identical to the base (`git diff --stat 2a8916addd914e0c37f925dba6213fc30d3e0ad0 HEAD -- custom_components` prints nothing), so before and after are one program and every feature serves each install as it did. `tests/generality_matrix.py` at the head passes its 73 rows with all 27477 pairs covered. That empty diff is the null control. No before-and-after plant run was made, as both sides would run the same files.

## Head

8e5be100040de2f2b2dafbce5ccebe17ddcdb9f8

## Delta after review

"a faster loss moves the rate by 2 %" asserted against `_sm_loss`, a copy of `StandbyCooling.async_learn`'s loss formula. It now asserts `0.40895077583784073`. `_sm_loss` stays for `_sm_at`, which only searches for an input that lands on a bound. At the head, `PYTHONPATH=tests/hastub python3 tests/features_model.py` passes all 702 checks; with `DHW_COOLING_ALPHA_UP` doubled the check is red (0.4179015516756813), and with `DHW_COOLING_REFERENCE_DELTA` times 1.5 it is red (0.417426163756761; 3 of 702 red), which the copy left green.

## Mutation proof

Each mutant was written into a copy of the package, and the seam's script run from its first line through the end of the new section. 100 of 143 mutants turn a check of the section red by name. 1 is the syntax error above. 42 stay green: 41 under the 39 triaged anchors, and the start-temperature twin.

The ledger's own instrument agrees on the three anchors it was asked about, 6 mutants, each driven through the whole of `tests/features_dhw.py`:

```
python3 tests/mutation_table.py --anchor '<anchor>' --scripts tests/features_dhw.py
dhw_schedule.py:hour_in_windows CMP_BOUND 72505790      2 reproduced, 0 not reproduced
wood_fuel.py:_scan_wood_night CMP_BOUND 2e10144a        3 reproduced, 0 not reproduced
dhw_draws.py:DrawStats.from_dict CMP_BOUND ca86e393     1 reproduced, 0 not reproduced
```

The other 89 pins rest on the shortened runs, not on whole scripts.

## Null control

- The unmodified tree passes every check of the five sections, and the comment-only edit `mutation_table.py` drives survives `tests/features_dhw.py`.
- Each check also reads the value one step to the other side of its bound, which must answer differently.
- The equivalences that turn on floats (the defrost cap, the price model's guards, a normalised profile) were also driven against the original on random input, with no difference. The reasons in the rows do not rest on that.

## Figures

- Register 366 rows at the base, 239 at the head: `tests/mutation_survivors.json`, its keys.
- Unpinned sites 471 at the base, 328 at the head: `python3 tests/mutation_table.py --scope changed`
- `python3 tests/generality_matrix.py`: 73 rows, 73 passed.

At the head: `tests/entities.py` (the freeze check in it), `tests/structure.py`, `tests/class_ratchet.py`, `tests/doc_claims.py` and the five feature scripts are green. `git merge-tree --write-tree origin/main HEAD` exits 0; main has moved past the base (`381da76e7e`).

## Red checks

Scoped `prepr.sh` at the head refuses one step, `merged structure`: on the tree merged with main `381da76e7e`, `python3 tests/structure.py` prints `inherited_excess_loc 768 > 767`. The same line is printed by the base `2a8916addd` merged with that main, without this branch, so it is owed by the batch (a re-record at its merge), not by this diff, which changes tests only.

none known. The check runs of the commits between main and the head (red history) were not read here.

## Forward-carry

These carries of the group's roster row stay open. The first two are in files that batch D2 or E touches. All are already in the row, on `refs/heads/handoff/audit-r12-roster`:

- The 212 rows above, and the named checks for `config_flow.py`, `settings_index.py`, `repairs.py`, `boost.py` and `_best_runs`. Carry: dismissed: routed on the round 12 roster to R12-LEDGERED-SURVIVORS (handoff/audit-r12-roster at 0e658db4e459), a roster that is not on main yet
- `unsettled_caps()` in `tests/structure.py`, and the stale entries of `r11_honest_starts_runs_mutants.json`, which mutate the coordinator and the optimizer. Carry: dismissed: routed on the round 12 roster to R12-LEDGERED-SURVIVORS (handoff/audit-r12-roster at 0e658db4e459), a roster that is not on main yet
- D9-s3-07 raises `tests/cycle_budgets.json`, and this part raises no budget. Carry: dismissed: routed on the round 12 roster to R12-LEDGERED-SURVIVORS (handoff/audit-r12-roster at 0e658db4e459), a roster that is not on main yet
- D3-s3-02, D3-s3-03 and D9-s3-03 of round 12 have no published text on the roster branch beyond the carry. Carry: dismissed: routed on the round 12 roster to R12-LEDGERED-SURVIVORS (handoff/audit-r12-roster at 0e658db4e459), a roster that is not on main yet

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
