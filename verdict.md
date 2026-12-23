Fix review: merge 27a0780521b69252894898ab5947a920cd4231b9

Round 1, full scope: no earlier verdict exists for #4880. Merge base `0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d`, equal to `origin/main` when measured. The reviewed head is the one the body names. `git merge-tree --write-tree origin/main <head>` is clean.

## Harness

No finder harness for the five findings is on origin; the group's brief records each metric and perturbation in words only. The harness below is the reviewer's own, built from those metrics. It adopts a step, lays the real overlay (`boost.adopt_plan`, `_overlay_boost`), publishes through `_build_data_dict`, and reads only entity properties. It is not in the tree.

| finding | base | head |
|---|---|---|
| D8-s1-02, rows heating at 0.0 kW, of 280 (7 configurations, 5 steps, 4 blocks, plan or none) | 42 | 0 |
| D8-s1-02, rows with a mode the remaining draws contradict | 84 | 0 |
| D8-s1-03, wrong flag, of 16 | 2 | 0 |
| D8-s1-05, displacement differs from the one in force, of 20 | 4 | 0 |
| D8-s1-06, wrong set-point, of 16 | 8 | 0 |
| D8-s2-01, languages splitting the `heat` family (`tests/entities.py` with the device name reverted, then at head) | 5 | 0 |

Null controls: over the 280 rows, the unblocked action and mode, and the `heat_pump_on` attribute of every row, are identical at both ends.

## Steps

1. Mutation. `mutant_run.py --diff origin/main...HEAD` under `tests/features_actuation.py` left two survivors, both in `coordinator.py: device_info` (4302 LINE_REVERT, 4300 STMT_DEL), which that script does not read. The revert at 4302 was then applied by hand: `tests/entities.py` fails two of the shown-name checks, as the body says. The deletion at 4300 also ends `tests/entities.py` red, on its first read of the mapping. So neither survives the suite. The body's probe at `climate.py:218` is killed.
2. Both ends. The PR's new checks on the base's production code, without the `action_mode` clause: 8 of 11 fail, with 18 of 72, 12 of 72, 2, 4 and 8 rows, as the body states. The supply-command control passes at both ends.
3. Drift. `env_drift.py --all`: 57 scenarios, no unclaimed drift and no stale fixture. The claim files are untouched.
4. `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched.
5. Configurations tried beyond the PR's own: no hot water with one and two zones, buffer tank, wood furnace, solar collector, mixing valve, the `off`, `boost` and `comfort` modes, and a disinfection cycle under a space block. All show what still draws.
6. Class. The body's two greps were run at head. Every place they return is changed, a command or learner read, or gated on hot water, as the body disposes. The card reads `dhw_setpoint` and `dhw_heating_active` from sensors that carry that gate. No seam is left open.
7. Device name. The body says this was read and not run. It was run here on Home Assistant 2026.12.3, with the real device and entity registries and the shipped catalogues, in six languages, for a new and an existing installation. The climate entity shows the translated device name, English shows no repeated name, and both entity ids tried are unchanged. For 2025.6.0 only the source was read; it resolves the same translation key.
8. Budgets. `module_excess_loc` is 21513 at the base and 21502 at head, the body's difference of 11 on a later base. It comes from moving the heat-curve slot table to `entity.py`, whose new helper reads it. No budget is raised.
9. Actuator writes: the diff adds no refusal and changes no command.

## Runs at head

- `tests/features_actuation.py`: 219 of 219. `tests/structure.py`: passed. `tests/doc_claims.py`: 484 of 484. Architecture score: dS +0.0000.
- `tests/entities.py`: 3258 of 3259. The one failure, "a stand-in on PATH wins in a bash -c under a BASH_ENV" (#2835), also fails on the merge base in the same container. The diff does not touch that check, so it is the reviewer's environment.
- CI at this head was not finished when this was written: the `fast`, `closures`, `coverage`, `typing`, `replay`, `browser` and `gate` jobs were queued, and `mutation` and `instrument-self-tests` were running. No finished check was red. This verdict does not vouch for the unfinished ones.

## Residuals

- Note: harness-not-committed: the five findings have no committed finder harness, so their readings rest on the brief's text, the PR's checks and the reviewer's harness.
  Carry: dismissed: the PR's checks drive the same publish path and fail on the base

- Note: docs-wording: the Heat Pump Action row in `README.md` gives `idle` only as "before there is a plan to run or once it is empty". It also shows while a block leaves nothing drawing, which a full block already did before this PR.
  Carry: dismissed: a wording gap that predates this change
