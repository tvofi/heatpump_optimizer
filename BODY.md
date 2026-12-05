R11-D12-wood-hp-tank-probe, round 11 D12 survey gap G1 (survey at 645103d828, `dev/audit/rounds/round11/D12-survey/SURVEY.md`). `HeatPumpOptimizerCoordinator._update_external_heat_detection` handed the external-heat detector `hp_tank_temp=ctx._current_state.buffer_tank_temperature` on every install. Without a buffer probe reading ok, that field holds the previous plan's open-loop seed, or the `ThermalState` default of 40 degC before any plan. The detector's contract (`ExternalHeatDetector._update_displacement`'s docstring: "zero when any needed sensor is missing") was broken. The free heat it hands the solve and the published `wood_energy_kwh` followed a modelled number.

The level is now `tank_levels(combi, dhw, buffer, result if two_tank_modelled else None, now)[1]`, the existing seed primitive:
- a buffer probe reading ok wins (`_seed_store`);
- in combi, the hot-water probe reads the same store (`combi_tank_seed`), so it counts as measured;
- under the two-tank model (`TOPOLOGY_TWO_TANK_4WAY`), the previous plan's own buffer trajectory at the step covering now: the two-tank model's own state. With no plan it is `None`, never the dataclass default;
- otherwise `None`, which the detector turns into displacement 0, free heat 0 and `wood_energy_kwh` None.

Alternatives considered:
- A new helper in `external_heat.py` over floats. It would duplicate the probe-else-seed rule `tank_levels` already owns and add a function.
- Passing `ctx._current_state.buffer_tank_temperature` under two-tank only. That keeps the 40 degC default before the first plan, which is the same defect.

`coordinator.py` is net 0 lines (the comment shrinks by one line, the call grows by one), so the zero-headroom `max_class_loc` and `module_excess_loc` do not move.

The R10-BUFFER-OPENLOOP wood_seed checks in `tests/features.py` pinned the old behaviour ("reads the best level estimate (the seed), never None", "no seed and no reading keeps today's 40 degC level"). They are replaced by the combination matrix below. No owner ruling backs them (`grep -n "hp_tank\|wood_seed" dev/programme/RULINGS.md`: no match).

Repair of the review blocked at 0ba97e6861 (`class-open: axis d12 unenumerated (e.g. dhw_probe_non_combi ...)`). The eleven named rows become every cell of the product of the five axes the changed line branches on: two-tank model x combi store x buffer probe x hot-water probe x plan seed, 2 x 2 x 3 x 3 x 2 = 72 cells. Each cell's expected level is a literal in a per-quadrant code string (`_r11wp_grid`), not a formula. The check asserts its own precondition (`len(_r11wp_cells) == 72`), so a dropped axis value refuses. The production line is unchanged from 0ba97e6861 (`git diff 0ba97e6861 HEAD -- custom_components/` prints nothing). Every cell at head reads its documented level, so no row showed a defect.

## Head

cba05c038ba1f70acfdaafb8d1e9d96d6520140d, one commit on 0ba97e6861 (`git diff --stat 0ba97e6861 HEAD`: `tests/features.py` only). Merge base f1c21527c0b8e4996db358ed743ea663363dcb8e. origin/main was 004f30d3f5 at 2026-12-05T19:26Z, 15 commits past the merge base. `git merge-tree --write-tree origin/main HEAD` reports no conflict, so main is not merged. Every figure below was taken at cba05c038b unless a line names another tree.

## Mutation proof

The killing check is the R10-BUFFER-OPENLOOP block of `tests/features.py`: `PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude 'import asyncio as _r9f12_aio' --prelude 'from harness import FakeEntry as _r9f12_entry' --prelude 'from homeassistant.util import dt as _r9f12_dt' --prelude 'from types import SimpleNamespace as _r9f12_ns' 'R.section("R10-BUFFER-OPENLOOP' '# --- R10-DEMAND-OVERBOOK'`. Each mutant ran through `mutant_run.py --probe --diff f1c21527c0...HEAD --spec <spec> --cmd '<that block>'`. `--list` draws no `LINE_REVERT` (two lines replace one), so every mutant is a hand spec.

Mutants on the diff's line (`coordinator.py`, `_update_external_heat_detection`), each `PROOF <name>: killed by tests/features.py, ... green on the head and on an inert edit`:
- `revert`: the base line `hp_tank_temp=ctx._current_state.buffer_tank_temperature,`. 30 cells red, every cell expecting None.
- `combi_true`: `tank_levels(True, dhw, ...`. This is the reviewer's survivor. 8 cells red, the non-combi cells with the hot-water probe ok and no buffer reading: rows 3, 4, 15, 16, 39, 40, 51, 52. It survived the 0ba97e6861 matrix (`ALL 8 FEATURES BLOCK PASSED`).
- `combi_off`: `tank_levels(False, dhw, ...`. 8 cells red: combi, hot-water probe ok, no buffer reading.
- `two_tank_gate_off` (`if False else None`): 10 cells red, two-tank with a seed and no buffer reading.
- `two_tank_gate_always` (`if True else None`): 10 cells red, single-tank with a seed and no buffer reading.
- `dhw_index` (`[1]` to `[0]`): 24 cells red.
- `args_swapped` (`combi_tank_active, buffer, dhw,`): 24 cells red.

Mutants on the primitive the line calls (`combi_tank_seed`; `mutant_run` prints `ADVISORY rule C`, no added line, each also `PROOF`):
- `combi_seed_planless` (`_seed_store(dhw, None, ...)`): 4 cells red, rows 55, 59, 67, 71 (combi on the two-tank model, seed, no reading). It survived the 0ba97e6861 matrix.
- `combi_seed_dhw_trajectory` (`"dhw_temp_trajectory"`): the same 4 cells red. It survived the 0ba97e6861 matrix.
- `combi_hot_water_first` (the buffer reading no longer wins in combi): 4 cells red, rows 27, 28, 63, 64.

The red cells per mutant come from the block's `_r11wp_bad`, printed in a `git archive` copy of the head, one mutant at a time. The same ten mutants on the 0ba97e6861 matrix leave `combi_true`, `combi_seed_planless` and `combi_seed_dhw_trajectory` alive. The new cells kill those three, and no carried row does.

Fix reverted: the head's block run with `coordinator.py` at f1c21527c0 prints `2 of 8 FEATURES BLOCK FAILED`. 30 of the 72 cells are red, and the gated-off arms check is red too. No pinned check passes with the fix reverted.

## Null control

- Owner's install (buffer probe mapped and ok): every cell with the buffer probe ok reads 38/38, on all four quadrants (rows 7 to 12, 25 to 30, 43 to 48, 61 to 66 by the table's order). In the carried harness, `cycle:probe` prints `hp_tank_temp=45.0 free_heat_kw=0.400 displacement=0.167 wood_energy_kwh=10.44` at both f1c21527c0 and head.
- No wood furnace: in the gated-off arms check, which is unchanged from 0ba97e6861, `no_wood_probes` reads wood energy None, and `furnace_off` and `detection_off` read displacement 0 and free heat 0, as at base. The gate `wood_furnace_on(config) and external_heat_detection_enabled` is unchanged.
- Goldens: the scoped gate selects `tests/golden.py` and `tests/env_drift.py`. Production is byte-identical to 0ba97e6861, whose CI was green (reviewer's `classify: GREEN`). No claim file is touched (`git diff f1c21527c0...HEAD -- tests/golden/` prints nothing).

## Figures

- D12 combination matrix. The axes the changed line branches on are: `two_tank_modelled` (whether the plan is passed), `combi_tank_active`, the buffer probe (unmapped, ok, unavailable), the hot-water probe (unmapped, ok, unavailable) and the plan seed (present, absent). The cross-product rule is `_r11wp_cells` in `tests/features.py`. It yields 72 cells. Combi on the two-tank model is reachable (rows 55 to 72 read `two_tank_modelled` and `combi_tank_active` both true), so that quadrant is tested, not ruled out. Each cell's wood energy, displacement and free heat equal `_r10bo_wood_expect(level)`, that is `(None, 0.0, 0.0)` for None. Each cell asserts both flags, so a config that fell back to another layout fails its cell. The table below was produced by printing `_r11wp(...)` for every `_r11wp_cells` entry at head. Expected and result are the per-cycle `hp_tank_temp`, plan seeds 41.0 and 43.0, buffer reading 38.0 and hot-water reading 47.0. "Carried row" names the 0ba97e6861 row the cell replaces. The verdict's `dhw_probe_non_combi` is row 3 and its two-tank twin is row 39.

  | # | two-tank | combi | buffer probe | hot-water probe | plan seed | test | expected hp_tank_temp | result at head | mutants it kills | carried row |
  |---|---|---|---|---|---|---|---|---|---|---|
  | 1 | off | off | unmapped | unmapped | present | matrix check | None | None | revert, two_tank_gate_always | unmapped_seed |
  | 2 | off | off | unmapped | unmapped | absent | matrix check | None | None | revert | unmapped_no_plan |
  | 3 | off | off | unmapped | ok 47 | present | matrix check | None | None | revert, combi_true, two_tank_gate_always, dhw_index, args_swapped | new |
  | 4 | off | off | unmapped | ok 47 | absent | matrix check | None | None | revert, combi_true, dhw_index, args_swapped | new |
  | 5 | off | off | unmapped | unavailable | present | matrix check | None | None | revert, two_tank_gate_always | new |
  | 6 | off | off | unmapped | unavailable | absent | matrix check | None | None | revert | new |
  | 7 | off | off | ok 38 | unmapped | present | matrix check | 38/38 | 38/38 | dhw_index, args_swapped | probe_ok |
  | 8 | off | off | ok 38 | unmapped | absent | matrix check | 38/38 | 38/38 | dhw_index, args_swapped | new |
  | 9 | off | off | ok 38 | ok 47 | present | matrix check | 38/38 | 38/38 | dhw_index, args_swapped | new |
  | 10 | off | off | ok 38 | ok 47 | absent | matrix check | 38/38 | 38/38 | dhw_index, args_swapped | new |
  | 11 | off | off | ok 38 | unavailable | present | matrix check | 38/38 | 38/38 | dhw_index, args_swapped | new |
  | 12 | off | off | ok 38 | unavailable | absent | matrix check | 38/38 | 38/38 | dhw_index, args_swapped | new |
  | 13 | off | off | unavailable | unmapped | present | matrix check | None | None | revert, two_tank_gate_always | probe_unavailable |
  | 14 | off | off | unavailable | unmapped | absent | matrix check | None | None | revert | new |
  | 15 | off | off | unavailable | ok 47 | present | matrix check | None | None | revert, combi_true, two_tank_gate_always, dhw_index, args_swapped | new |
  | 16 | off | off | unavailable | ok 47 | absent | matrix check | None | None | revert, combi_true, dhw_index, args_swapped | new |
  | 17 | off | off | unavailable | unavailable | present | matrix check | None | None | revert, two_tank_gate_always | new |
  | 18 | off | off | unavailable | unavailable | absent | matrix check | None | None | revert | new |
  | 19 | off | on | unmapped | unmapped | present | matrix check | None | None | revert, two_tank_gate_always | combi_no_probe |
  | 20 | off | on | unmapped | unmapped | absent | matrix check | None | None | revert | new |
  | 21 | off | on | unmapped | ok 47 | present | matrix check | 47/47 | 47/47 | combi_off | combi_dhw_probe |
  | 22 | off | on | unmapped | ok 47 | absent | matrix check | 47/47 | 47/47 | combi_off | new |
  | 23 | off | on | unmapped | unavailable | present | matrix check | None | None | revert, two_tank_gate_always | new |
  | 24 | off | on | unmapped | unavailable | absent | matrix check | None | None | revert | new |
  | 25 | off | on | ok 38 | unmapped | present | matrix check | 38/38 | 38/38 | - | new |
  | 26 | off | on | ok 38 | unmapped | absent | matrix check | 38/38 | 38/38 | - | new |
  | 27 | off | on | ok 38 | ok 47 | present | matrix check | 38/38 | 38/38 | args_swapped, combi_hot_water_first | combi_buffer_probe |
  | 28 | off | on | ok 38 | ok 47 | absent | matrix check | 38/38 | 38/38 | args_swapped, combi_hot_water_first | new |
  | 29 | off | on | ok 38 | unavailable | present | matrix check | 38/38 | 38/38 | - | new |
  | 30 | off | on | ok 38 | unavailable | absent | matrix check | 38/38 | 38/38 | - | new |
  | 31 | off | on | unavailable | unmapped | present | matrix check | None | None | revert, two_tank_gate_always | new |
  | 32 | off | on | unavailable | unmapped | absent | matrix check | None | None | revert | new |
  | 33 | off | on | unavailable | ok 47 | present | matrix check | 47/47 | 47/47 | combi_off | new |
  | 34 | off | on | unavailable | ok 47 | absent | matrix check | 47/47 | 47/47 | combi_off | new |
  | 35 | off | on | unavailable | unavailable | present | matrix check | None | None | revert, two_tank_gate_always | new |
  | 36 | off | on | unavailable | unavailable | absent | matrix check | None | None | revert | new |
  | 37 | on | off | unmapped | unmapped | present | matrix check | 41/43 | 41/43 | two_tank_gate_off, dhw_index | two_tank_seed |
  | 38 | on | off | unmapped | unmapped | absent | matrix check | None | None | revert | two_tank_no_plan |
  | 39 | on | off | unmapped | ok 47 | present | matrix check | 41/43 | 41/43 | combi_true, two_tank_gate_off, dhw_index, args_swapped | new |
  | 40 | on | off | unmapped | ok 47 | absent | matrix check | None | None | revert, combi_true, dhw_index, args_swapped | new |
  | 41 | on | off | unmapped | unavailable | present | matrix check | 41/43 | 41/43 | two_tank_gate_off, dhw_index | new |
  | 42 | on | off | unmapped | unavailable | absent | matrix check | None | None | revert | new |
  | 43 | on | off | ok 38 | unmapped | present | matrix check | 38/38 | 38/38 | dhw_index, args_swapped | probe_ok_two_tank |
  | 44 | on | off | ok 38 | unmapped | absent | matrix check | 38/38 | 38/38 | dhw_index, args_swapped | new |
  | 45 | on | off | ok 38 | ok 47 | present | matrix check | 38/38 | 38/38 | dhw_index, args_swapped | new |
  | 46 | on | off | ok 38 | ok 47 | absent | matrix check | 38/38 | 38/38 | dhw_index, args_swapped | new |
  | 47 | on | off | ok 38 | unavailable | present | matrix check | 38/38 | 38/38 | dhw_index, args_swapped | new |
  | 48 | on | off | ok 38 | unavailable | absent | matrix check | 38/38 | 38/38 | dhw_index, args_swapped | new |
  | 49 | on | off | unavailable | unmapped | present | matrix check | 41/43 | 41/43 | two_tank_gate_off, dhw_index | probe_unavailable_two_tank |
  | 50 | on | off | unavailable | unmapped | absent | matrix check | None | None | revert | new |
  | 51 | on | off | unavailable | ok 47 | present | matrix check | 41/43 | 41/43 | combi_true, two_tank_gate_off, dhw_index, args_swapped | new |
  | 52 | on | off | unavailable | ok 47 | absent | matrix check | None | None | revert, combi_true, dhw_index, args_swapped | new |
  | 53 | on | off | unavailable | unavailable | present | matrix check | 41/43 | 41/43 | two_tank_gate_off, dhw_index | new |
  | 54 | on | off | unavailable | unavailable | absent | matrix check | None | None | revert | new |
  | 55 | on | on | unmapped | unmapped | present | matrix check | 41/43 | 41/43 | two_tank_gate_off, combi_seed_planless, combi_seed_dhw_trajectory | new |
  | 56 | on | on | unmapped | unmapped | absent | matrix check | None | None | revert | new |
  | 57 | on | on | unmapped | ok 47 | present | matrix check | 47/47 | 47/47 | combi_off | new |
  | 58 | on | on | unmapped | ok 47 | absent | matrix check | 47/47 | 47/47 | combi_off | new |
  | 59 | on | on | unmapped | unavailable | present | matrix check | 41/43 | 41/43 | two_tank_gate_off, combi_seed_planless, combi_seed_dhw_trajectory | new |
  | 60 | on | on | unmapped | unavailable | absent | matrix check | None | None | revert | new |
  | 61 | on | on | ok 38 | unmapped | present | matrix check | 38/38 | 38/38 | - | new |
  | 62 | on | on | ok 38 | unmapped | absent | matrix check | 38/38 | 38/38 | - | new |
  | 63 | on | on | ok 38 | ok 47 | present | matrix check | 38/38 | 38/38 | args_swapped, combi_hot_water_first | new |
  | 64 | on | on | ok 38 | ok 47 | absent | matrix check | 38/38 | 38/38 | args_swapped, combi_hot_water_first | new |
  | 65 | on | on | ok 38 | unavailable | present | matrix check | 38/38 | 38/38 | - | new |
  | 66 | on | on | ok 38 | unavailable | absent | matrix check | 38/38 | 38/38 | - | new |
  | 67 | on | on | unavailable | unmapped | present | matrix check | 41/43 | 41/43 | two_tank_gate_off, combi_seed_planless, combi_seed_dhw_trajectory | new |
  | 68 | on | on | unavailable | unmapped | absent | matrix check | None | None | revert | new |
  | 69 | on | on | unavailable | ok 47 | present | matrix check | 47/47 | 47/47 | combi_off | new |
  | 70 | on | on | unavailable | ok 47 | absent | matrix check | 47/47 | 47/47 | combi_off | new |
  | 71 | on | on | unavailable | unavailable | present | matrix check | 41/43 | 41/43 | two_tank_gate_off, combi_seed_planless, combi_seed_dhw_trajectory | new |
  | 72 | on | on | unavailable | unavailable | absent | matrix check | None | None | revert | new |

  The test column is the check `R11-D12-wood-hp-tank-probe: ... (all 72 matrix cells)`. Its command is the block in `## Mutation proof`, which prints `ALL 8 FEATURES BLOCK PASSED` at head, under every kernel `cloud-setup.sh --kernels` draws (`ran SkylakeX Haswell Sandybridge Nehalem; red on none`).
- Cells that kill no mutant the others miss: each is the same predicate path as a cell that does, through the same `tank_levels` branch with one axis the branch ignores varied. On a non-combi store the hot-water probe is ignored (`_seed_store(buffer, ...)` alone). A buffer reading ok wins over the plan and the hot-water probe. Off the two-tank model the plan is not passed, so the seed axis is inert. These cells stay in the product because the product is the D12 enumeration rule. Leaving one out would make the set a list of examples (fixer.md step 8).
- Axes the changed line does not reach: the mixing valve (the rig configures one; without it the plan publishes no `buffer_temp_trajectory`, which is the "plan seed absent" cells), emitters, zones beyond the two-tank precondition, cooling, secondary heat other than wood, and the control surface. `hp_tank_temp` has one reader (`grep -n "hp_tank_temp" custom_components/heatpump_optimizer/*.py`: `external_heat.py`, plus this one coordinator writer). The wood gating (furnace off, detection off, no wood probes) is the gated-off arms check, unchanged.
- Carried harness `dev/audit/harnesses/wood_hp_tank_level.py` (sha1 bc356163845ffa900e0583b6faa05b8224f6d1c8, unchanged), run as `PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/wood_hp_tank_level.py`. At head: `cycle:unmapped hp_tank_temp=None free_heat_kw=0.000 displacement=0.000 wood_energy_kwh=None`. The same file run in a `git archive` of f1c21527c0 gives `cycle:unmapped hp_tank_temp=40.0 free_heat_kw=0.686 displacement=0.286 wood_energy_kwh=13.34`. The survey's detector arms read the same at both ends, because the fix leaves the detector alone: `probe` 1.000/10.44, `absent` 0.000/None, `default` 1.714/13.34, `seed30` 2.667/19.14 (survey harness `$EXPORT/dev/audit/rounds/round11/D12-survey/wood_hp_tank_level.py` at 645103d828, sha1 b09597180efeac20fb15b501d219048d20fd6273).
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` gives `MODE: SCOPED -- 29 script(s) run, 11 scoped out`. This delta touches `tests/features.py` alone. At head, `PYTHONPATH=tests/hastub python3 tests/features.py` prints `ALL 6460 FEATURE CHECKS PASSED` (rc 0), and `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `ALL 2896 ENTITY CHECKS PASSED`, which carries the features freeze. The other scoped scripts read no line this delta changed. They ran green in CI at 0ba97e6861, whose production and other files this head keeps byte-identical.
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`. `wc -l tests/features.py` is 106451, under the frozen 106452, so the cap is not raised.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff f1c21527c0 HEAD`: `Architecture score: dS +0.0000 NULL`.

## Red checks

none

## Forward-carry

- D12 gap outside this diff: on a single-tank layout, a wood install now gets no mix credit (free heat 0, wood energy None) unless a buffer probe is mapped, and no surface says so. The `valve_outlet_temp_entity` description in `translations/en.json` says "With the tank sensors it tells the plan how much of the heating a fire is covering". The `buffer_tank_temp_entity` description names only standing-loss learning (`grep -n "buffer_tank_temp_entity\|valve_outlet_temp_entity" custom_components/heatpump_optimizer/translations/en.json`). The wood plant's setup surface should name the buffer probe as the mix's cold side outside the two-tank layout. Carry: R11-D12-wood-plant

## Friction

- `prepr.sh`: unenforced: at df0b1be57d `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body>` exited rc=0 while `tests/features.py` was 38 lines over its frozen `lines` cap. Only `tests/entities.py` caught it, after 891 s in the scoped gate. `python3 dev/audit/harnesses/features_freeze.py --check` alone refuses it in 20 s on this host. Proposal: a prepr step running that check when the diff touches `tests/features.py`. Carry: dismissed: proposal for round-end instrument triage, which owns new tooling
- `handoff-wip`: contradiction: the repair brief asks for fast-forward-only step pushes to `refs/heads/handoff-wip/r11-d12-wood-hp-tank-probe`. That ref still held the previous seat's stop record b6e11cced3 (`BLOCKED: body_push REFUSED CARRY-LANDED`), whose ancestry is 5af3fc5e52, not the frozen head 0ba97e6861. No repair commit fast-forwards it, and replacing it was refused. So this repair made no step push and ran every wait in the foreground. Carry: dismissed: a repair dispatch should clear or re-point the WIP ref when it re-dispatches; the orchestrator owns that ref's lifecycle

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
