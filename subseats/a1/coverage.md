# Coverage — R12 D7 slice 1, sub-seat a1

Assignment: step M1, the structure.py counters that read 0 at the baseline (dead_methods,
dead_top_level_symbols, coordinator_private_reach, import_cycle_modules, unloaded_package_imports),
plus name_kept_members (37) and the dead-code exemptions. Baseline
20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, worktree wt-a1.

## Enumerators

- Counters: the five floor keys of `tests/structure_budgets.json` (values 0) and name_kept_members.
  `python3 -c "import json;d=json.load(open('tests/structure_budgets.json'));print('\n'.join(k for k,v in d.items() if v==0))"`
  -> 5 lines.
- Name-kept members: `structure.measure()['tables']['name_kept']` -> 37 lines (listed in nonfindings.md).
- Exemption tables: `HA_CONVENTION_NAMES` (15), `HA_CONVENTION_METHODS` (20 + prefix `async_step_`),
  `HA_ENTITY_METHODS` (3), `DYNAMIC_REFERENCES` (4), the ConfigFlow/OptionsFlow subclass rule, the
  dunder rule, `STATE_CONTEXT_ATTR`.
- Cells: the brief's universe is the 128 `custom_components/heatpump_optimizer/*.py` files x {M1, M7}.
  Every counter here reads all 128 files, so each M1 cell is covered through the counter that measures
  it; no per-file M1 reading differs from the package-wide one.

## Examined

| item | spellings tried | holes (findings) | seen / held (non-findings) |
|---|---|---|---|
| dead_top_level_symbols | 13 | 6 (5 planted spellings + the baseline const.PLATFORMS) in findings 1, 2, 3, 8 | 7 (incl. 1 documented exclusion, 1 over-report) |
| dead_methods | 10 | 4 spellings in findings 1, 8 | 6 (incl. 1 documented exclusion) |
| coordinator_private_reach | 19 | 8 spellings in findings 6, 7 | 11 |
| import_cycle_modules | 10 | 3 spellings in finding 5 | 7 (incl. 1 documented exclusion) |
| unloaded_package_imports | 10 | 4 spellings in findings 3, 4, 5 | 6 (incl. 1 documented exclusion) |
| name_kept_members (37) | all 37 checked for a reader | 2 dead (finding 9) | 35 live |
| exemption tables | every entry's hits in the package | finding 1 (PLATFORMS; 5 unused names) | ConfigFlow/OptionsFlow 2/2, DYNAMIC_REFERENCES 4/4, coordinator/store convention members 4/4 |

Each control plant moved its row (harness `arm=control` lines), so every hole was measured against
a working harness. Fast mode (unrelated rows stubbed) was cross-checked against `--full` on one case.

## Not reached

- Step M7 (arch-score opportunities) for all 128 cells: not part of this sub-seat's assignment
  (M1 floor counters only); owned by the other slice-1 sub-seats.
- M1 for the non-zero rows (class_excess_loc, seam_cut_total, ...): outside the assignment
  ("counters at their floor").
- The arch-score twins of these counters in `tools/audit/archscore/` (`dead_members`,
  `public_unused`, `unused_boundary_imports`, `import_cycle_modules`, `coordinator_private_reach`
  in `vector.py`): not re-planted; a hole that lives in shared code (`tests/structure.py`) carries
  over where the vector imports it, not verified per metric.
- Reflective private-reach spellings (`vars()`, `__dict__`, `object.__setattr__`, `attrgetter`): judged
  outside the realistic set (nonfindings.md, "Not tried").

## Exposure

None: no docs/ or GitHub read. Earlier rounds' reports not opened.
