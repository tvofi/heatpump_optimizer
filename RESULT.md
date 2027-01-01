Fix review: merge 7d91f77b2e28fa633bd6153bbb264e72d1d08ebc

The merge verdict at 84450037e0c42a82b28f0fca24a183a68dc6c209 stands at this head. Nothing blocks. Two notes on the body.

1. **Only the pins change.** The delta adds five files under `tests/mutation_ledger/killed_by/plan_step.py/`, 30 lines, and touches nothing else. The head's parent is the reviewed commit.
2. **Each pin is true.** Each mutant was applied alone in a copy of the tree and the driver its pin names was run. The unedited tree passes every time (`features_inputs.py`: 394 of 394).

| Pin | Driver | Result |
|---|---|---|
| BOOLOP 7fe7b9d0 | `tests/features_inputs.py` | killed |
| GUARD_OFF 7fe7b9d0 | `tests/features_inputs.py` | killed |
| CMP_BOUND 22d28486 | `tests/features_inputs.py` | killed |
| GUARD_OFF 22d28486 | `tests/features_inputs.py` | killed |
| RETURN_DEL aa399f14 | `tests/typing_ruler.py` | killed |

3. **The mutation table accepts the head.** `tests/mutation_table.py --scope changed --base 1a7fac2950a029c1cb8f9e6c128f2b29a045dbc6 --max 0`: 0 unpinned, rc 0. It drives no mutant at `--max 0`; point 2 does that. Control: the same command at 84450037e0 refuses with exactly these five sites, rc 1.
4. **The merge is clean.** `git merge-tree --write-tree` with main 2c64fe34c4503cd03de6a694d60c81cb6c48ed44 exits 0; the merge driver settles `tests/structure_budgets.json`. On that joined tree `structure.py` passes and the mutation table reads 0 unpinned.
5. **The body describes this head.** It names the full SHA, the five pins with the right drivers, and the three budgets down by 8. Both line reverts it lists (`coordinator.py:271` and `:4854`) were run again with `--probe`: killed, green on the head and on an inert edit.

Notes

Note: carry-missing: the body says the three trades are "held by their group" in `dev/programme/rosters/wave-r13-groups.json`. They are not there yet: neither this head nor main 2c64fe34c4 has them in the carry list of R13-INTAKE-R12-RESIDUE, and no line of main's roster names this fix. Add them at the merge.
Carry: R13-INTAKE-R12-RESIDUE

Note: body-figure: "each fail 5 checks ... So do the other 13 of the builder's 15 mutants" is too strong. All 15 fail, but the builder's `results/mutants.txt` shows 5 failed checks for four of them, 1 to 4 for ten, and a crash (IndexError) for one. Write "the other 13 fail too".
Carry: dismissed: wording only, every mutant is still caught

Not run: the gate, CI (no pull request exists), the red history of the range (unchecked in this box) and the architecture score. The body's "dS +0.0000" is not re-derived here. The weather and room measurements are the earlier review's; no production line has changed since.
