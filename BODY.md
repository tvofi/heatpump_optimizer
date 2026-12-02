This is the root-cause record for the `metric-gamed` block class: `bottleneck_check.py` read 33% (2 of 6 blocks in 24 h) against a 30% threshold. The record covers two blocks.

- #3872 raised D5 `ledger.max_units` in `dev/audit/config/scopes.json` from 4500 to 4513. `budget-raise-gate` reads only `*_budgets.json` files, so no gate saw the raise. A later merge of main left the raise unearned: seat s8 holds 51 files and a re-cut fits it under 4500.
- #3933 cleared 22 `features_freeze` copy refusals by renaming AST-identical copies. Condition 4 identifies a copy by its name, so the renamed copies no longer matched. This is an instance of `N-structure-blind`.

Process state (c): both instruments ran on the gamed heads and both passed.

The change is record text only:
- `dev/audit/rca/r11-rca-metric-gamed.md`;
- in `dev/audit/config/bugclasses.json`, an `_rca` index entry for this record, and the record's id added to `N-structure-blind`'s `rca` list.

The countermeasures are two narrow widenings of existing barriers' units, filed as proposal P-R11-METRIC-GAMED for the round-end instrument triage:
- A: put the scopes.json ledger caps under `budget-raise-gate`, re-measured at the head;
- B: key `features_freeze` condition 4 by canonical content.

Both were prototyped outside the tree. Each refuses its instance, passes the fixed head and main, and refuses 0 of the last 20 merged heads. The tooling freeze leaves every tracked instrument unchanged.

## Head

`e7b43ab23179720011fdabfd338ec90a45714aa2` on `origin/main` `e7c66fb4a4`.

## Mutation proof

n/a: this change touches no code, check or test. `python3 tools/audit/fold_ledger.py check` reads the ledger edit as `0 violation(s)` over 186 rca entries. The record's prototypes carry their own fail/pass runs (record section 7):
- `cap_raise.py`: rc 1 at `d2f8c28c37`, rc 3 at `7a33d92149`, rc 0 at `f88adbe0d2` and at `origin/main`.
- `renamed_copies.py`: `REFUSED (16)` at `58c20e89d3`, `HOLDS (0)` at `ebcf9e0d1a`, `9635d11910` and `origin/main`.

## Null control

At `origin/main` `e7c66fb4a4`, `fold_ledger.py check` prints `0 violation(s)` over 185 rca entries; at the head it prints the same over 186. Both prototypes refuse 0 of the last 20 merged PR heads. Planted controls:
- P1, #3933's block planted on main: refused (16).
- P2, one constant changed in `_sf_dsp_opt`: that statement and its readers are no longer refused (7 statements still are).
- P0, the block under its own names: 0 refusals, which leaves it to condition 4.

`tests/closure.py select` over the two changed files prints `MODE: SCOPED -- 0 script(s) run`.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none
