Fix review: merge 51faa806ace7283fed1ef5d0ad53b10b0d581cd1

Round 4, the difference from a5fa9adf3dba1f848e66fa7f399e08e002a861b0 only: one commit, 51faa806. Merge base 2c64fe34c4503cd03de6a694d60c81cb6c48ed44. Nothing blocks. The instruments in `harness/` are the reviewer's own, built on the house builder of the committed `emitter_first_sample.py`.

## The points

1. **What changed.** 52 files added, none changed or removed, all under `tests/mutation_ledger/`: 48 pins, 4 triage entries. Nothing under `custom_components/`, no script, no budget. `VERSION`, manifest, notes and goldens untouched.
2. **The four triages.** Every reason holds. All four are marked `gap`, not harmless, and that is right: each mutant gives a visible difference on an input of mine (`harness/survivors.py`, `groups.py`, `range.py`). The head is right on every one of them.

   | mutant | my input | head | mutant |
   |---|---|---|---|
   | `_start_scale`, no upper clamp | one zone, loss set to 0.00001 kW/K, 13 windows, then a restart | 13 windows kept | start 130700, strength 9428 for 2875, and the record is refused at the restart |
   | `_parse_matrices`, `> START_MIN` | zone groups, one without an emitter, then a restart | 13 windows kept | record refused, learner empty |
   | `_parse_matrices`, `< START_MAX` | a start at 1000, then a restart | 13 windows kept | record refused, learner empty |
   | `_moved_start`, `expected >= 0` | an old record with its precision exactly on the old prior | loads | `ZeroDivisionError` out of the load |
   | `evidence`, no clamp | 450 v12.0.0 records with one sample of any weight | least 0.0 | 265 under 0, least -0.0000084 |

   - `_moved_start`: the reason says an old release never writes that record. v12.0.0's own learner, run here, writes 2.040816 where the prior is 2.0408163265306127, and that loads alike on both. v11.3.4 rounds the same way, read and not run.
   - `_start_scale` has two such mutants under one key, and the reason speaks of the upper clamp only. The other, no lower clamp, publishes strengths that are not a number, but it is no survivor: two checks of `tests/features_model.py` fail on it. The upper one survives `features_model.py` and `guard_pins.py`, as stated.
3. **Pins.** `mutation_table.py --scope changed --max 0` at base 2c64fe34: 0 unpinned sites, rc 0. It adds "empty pool", so I ran the same command on a5fa9adf as a control: rc 1, with the unpinned sites listed. Three pinned mutants, each planted in a tree of its own, fail their named script: `_moved_start` GUARD_OFF (`features_model.py`), `store_heat_kw` GUARD_OFF (`guard_pins.py`), `_emitter_record_trust` BOOLOP (`features_model.py`). The clean tree passes both scripts.
4. **Body.** `BODY.md` at efbd6e7b names this head, says it adds ledger files only, and states N1: about 17 % low at 40 degC water, 27 % at 50, and for weeks.
5. **Merge.** `git merge-tree` with origin/main 8eef4ff1: clean.

Not run here: the whole gate, by order. The red history of the range was not read.

## Notes

- N1. Two of the gaps are met by settings the forms accept, so they deserve their checks by the due date. A zone group without an emitter starts exactly at `START_MIN`. Two zones with the least losses (0.001 kW/K) and a 20 kW pump would start at 2615 times the first value and are held at `START_MAX`. One load of a record at each bound, and one `_start_scale` ratio over 1000, close both.
  Carry: R13-HOTFIX-LIVE-1
- N2. Paperwork: the body counts six survivors on four lines; I find five, the sixth being the lower clamp above, which a check kills.
  Carry: dismissed: the ledger covers every site and the count decides nothing
- N3. Paperwork: the body still says the scoped gate is running, 11 of 41 scripts done. The review of a5fa9adf has the later state, 40 of 41 pass and `typing_ruler.py` red alike on the merge base.
  Carry: R13-HOTFIX-LIVE-1
