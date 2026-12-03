# Re-merge of #4013 (fix/r11-outside-cop-source) onto main

- PR head: `ff96d1b6d9781fe8cf3bb287b4ffe405ca3cab6b` (not pushed to, unchanged)
- origin/main: `9efc23202f2172208c822244580df78b2944b06b` (v10.1.17 stamp)
- Merge on `refs/heads/handoff/r11-remerge-4013`: `566dcf9e570befa1b697aa11561ca25d1c1f0578`,
  parents ff96d1b6 + 9efc2320, tree `4e85226e1c28c94df30bb9fc42e71875e34826de`.
  Another seat pushed that commit at 10:26 UTC, while this seat's gate was running.
  This seat's own merge (`464f40a630673b9c83613de3152137a3981e36c9`, local only) has the
  **same tree**, so the ref was left as it was. Every result below holds for that tree.

## Resolution

- `tests/structure_budgets.json`: against 9efc2320 this merged with no conflict
  (main's commits and the branch's commits change different lines). Every value
  was then compared against `python3 tests/structure.py` run on the merged tree.
- `tests/golden/claimed_drift.txt`: the one conflict. The claimnotes driver
  refused `config_flow` because both sides rewrote it under different `claims-for:`
  stamps. Resolution: main's `claims-for: 10.1.17` and v10.1.17 header, plus this
  branch's own `config_flow # R11-OUTSIDE-COP-SOURCE P1 ...` line. The
  `R11-OWNER-COOLING-AUTORETURN` line is dropped: the 10.1.17 stamp released it and emptied it
  from main. The three-dot diff against main is that one added line.
- `VERSION`, `RELEASE_NOTES.md` and `card_claimed_drift.txt` match main exactly.
- No reviewed logic was changed. The merge carries only main's side plus the claim-file resolution.

## Budget values (source: `python3 tests/structure.py` on tree 4e85226e; 21 metrics = budget keys less `recorded_at`)

| metric | merged file | measured | branch head | main |
|---|---|---|---|---|
| class_excess_loc | 17089 | 17089 | 17092 | 17050 |
| const_modules_over_50 | 4 | 4 | 4 | 4 |
| coordinator_attrs | 133 | 133 | 133 | 133 |
| coordinator_multiassigned_attrs | 100 | 100 | 100 | 100 |
| coordinator_private_reach | 0 | 0 | 0 | 0 |
| dead_methods | 0 | 0 | 0 | 0 |
| dead_top_level_symbols | 0 | 0 | 0 | 0 |
| duplication_copies | 5 | 5 | 5 | 3 |
| functions_cc_over_15 | 25 | 25 | 25 | 25 |
| functions_cc_over_25 | 7 | 7 | 7 | 7 |
| import_cycle_modules | 0 | 0 | 0 | 0 |
| in_function_copies | 11 | 11 | 11 | 11 |
| max_cc | 44 | 44 | 44 | 44 |
| max_class_loc | 7639 | 7639 | 7642 | 7634 |
| max_method_loc | 373 | 373 | 373 | 373 |
| methods_over_150 | 14 | 14 | 14 | 14 |
| methods_over_200 | 6 | 6 | 6 | 6 |
| module_excess_loc | 21856 | 21856 | 21859 | 21800 |
| name_kept_members | 38 | 38 | 38 | 38 |
| seam_cut_total | 414 | 414 | 414 | 414 |
| unloaded_package_imports | 0 | 0 | 0 | 0 |

`recorded_at` is main's `95e30c6d40ec`, an ancestor of the merge. `STRUCTURE RATCHET PASSED`.

**The merge raises no value against the branch head.** Three are 3 lower: main's −3 on
the coordinator carried through. Against main, four values sit above main's. The amount is
exactly the raise the branch already carried against its old base 7c9ffb60:
class_excess_loc +39, duplication_copies +2, max_class_loc +5, module_excess_loc +56.
That raise belongs to the reviewed PR, and this merge neither creates nor grows it. It
still merges only on the owner's approving review at the new head (`budget-raise-gate`, 0013).

## Gate

`GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=9efc2320 ./tests/run.sh`:
**`MODE: FULL`**. Reason given: "tests/case_select.py changes the gate itself, so every
closure is suspect" (the branch's diff touches it). 3 lanes, 3384 s.
Result: rc=1, and the only failing script was `tests/stress.py`: 1 of 122, the per-scenario CPU-ratio
guard (shoulder/tariff+pv+cycle 311.5x against a 268x budget; the run printed "detection on THIS
machine: per-scenario ceiling 0.86x", meaning it ran under 3-lane load).
Run again alone (gate-scoping.md: "re-run that script alone first") on the same tree:
**ALL 122 STRESS CHECKS PASSED**, worst 224.1x against 268x, per-scenario ceiling 1.20x. Every other script passed.

`python3 tests/structure.py`: STRUCTURE RATCHET PASSED (21/21 ok).
