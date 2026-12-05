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

## Head

5af3fc5e523d608b72b5d52991921607fe005eb7, merge base a181b4980afbc8872e431c4f27b75932fdfd3599, which was origin/main's tip at 2026-12-05T12:39Z. At 2026-12-05T13:35Z origin/main was 7eec6bb935, three record commits later (`ci: record delivery rows` twice, and the merge of #4082). `git merge-tree --write-tree origin/main HEAD` reports no conflict. Figures were taken at this head unless a line names df0b1be57d, the previous head. The only difference between the two heads is `tests/features.py` (`git diff --stat df0b1be57d 5af3fc5e52`: 1 file).

## Mutation proof

`mutant_run.py --list --diff a181b4980a...HEAD` draws no `LINE_REVERT` (two lines replace one), so all five mutants are by hand. Each ran at 5af3fc5e52 through `mutant_run.py --probe --diff a181b4980a...HEAD --spec <spec> --cmd '<block>'`. The killing check is the R10-BUFFER-OPENLOOP block of `tests/features.py`: `python3 tools/audit/seat/features_block.py --prelude 'import asyncio as _r9f12_aio' --prelude 'from harness import FakeEntry as _r9f12_entry' --prelude 'from homeassistant.util import dt as _r9f12_dt' --prelude 'from types import SimpleNamespace as _r9f12_ns' 'R.section("R10-BUFFER-OPENLOOP' '# --- R10-DEMAND-OVERBOOK'`.

- `revert` (`hp_tank_temp=ctx._current_state.buffer_tank_temperature,` restored): `PROOF revert: killed by tests/features.py, which the diff changed; green on the head and on an inert edit`. The rows that go red are `probe_unavailable`, `unmapped_seed`, `unmapped_no_plan`, `two_tank_no_plan` and `combi_no_probe`: the base passes the seed or 40.0 in each.
- `two_tank_gate_off` (`if False else None`): PROOF. Red rows: `two_tank_seed` and `probe_unavailable_two_tank`, the model's own state dropped.
- `two_tank_gate_always` (`if True else None`): PROOF. Red rows: `unmapped_seed`, `probe_unavailable` and `combi_no_probe`, a seed reaching a single-tank install.
- `combi_off` (`tank_levels(False, ...)`): PROOF. Red row: `combi_dhw_probe`, the hot-water probe of the combi store ignored.
- `dhw_index` (`[1]` to `[0]`, the hot-water level): PROOF. Red rows: `probe_ok`, `probe_ok_two_tank`, `two_tank_seed` and `probe_unavailable_two_tank`.

The rows each mutant turns red were read from the block's failure detail in a `git archive` copy of the head, one mutant at a time. In every case they are exactly the rows the mutated predicate decides. At base a181b4980a, with the new test and production unchanged, the block prints `2 of 8 FEATURES BLOCK FAILED`, failing on the five `revert` rows. No pinned check passes with the fix reverted.

## Null control

- Owner's install (buffer probe mapped and ok): the `probe_ok` and `probe_ok_two_tank` rows read the probe at both ends. In the carried harness, `cycle:probe` prints the same at base and head: `hp_tank_temp=45.0 free_heat_kw=0.400 displacement=0.167 wood_energy_kwh=10.44`. The survey's detector `probe` arm prints `free_heat_kw=1.000 ... wood_energy_kwh=10.44` at both ends.
- No wood furnace: the `no_wood_probes` arm reads `(None, 0.0, 0.0)` for wood energy, displacement and free heat. `furnace_off` and `detection_off` read displacement 0 and free heat 0, as at base. The detector is gated off by `wood_furnace_on(config) and external_heat_detection_enabled` (`_external_heat_config`), and that gate is unchanged.
- Goldens: the scoped gate ran `tests/golden.py` and `tests/env_drift.py --all origin/main` under `GOLDEN_MODE=drift`, both ok. No claim file is touched (`git diff a181b4980a...HEAD -- tests/golden/` prints nothing).

## Figures

- D12 combination matrix. The axes the change reaches are: buffer probe (mapped ok, mapped unavailable, unmapped), two-tank model (on, off), plan seed (present, absent), combi DHW store (on with hot-water probe, on with both probes, on with none, off), wood furnace (on, off), external-heat detection (on, off), and wood probes (mapped, none). Each row is tested in `tests/features.py`'s two `R11-D12-wood-hp-tank-probe` checks, driving `_update_current_state` through the `_r10bo_run` rig. Plan seeds are 41.0 and 43.0 at the two cycles. Each row lists the `hp_tank_temp` per cycle at head, then at base:
  - `probe_ok` 38/38, base 38/38
  - `probe_ok_two_tank` 38/38, base 38/38
  - `probe_unavailable` None, base 41/43
  - `probe_unavailable_two_tank` 41/43, base 41/43
  - `unmapped_seed` None, base 41/43
  - `unmapped_no_plan` None, base 40/40
  - `two_tank_seed` 41/43, base 41/43
  - `two_tank_no_plan` None, base 40/40
  - `combi_dhw_probe` 47/47, base 47/47
  - `combi_buffer_probe` 38/38, base 38/38
  - `combi_no_probe` None, base 41/43
  - `furnace_off`, `detection_off`: free heat 0 at both ends
  - `furnace_off_probe`: wood energy from the probe at both ends
  - `no_wood_probes`: wood energy None at both ends

  Each row's wood energy, displacement and free heat equal `_r10bo_wood_expect(level)`, that is `(None, 0.0, 0.0)` for None. The rows that read `two_tank_modelled` and `combi_tank_active` assert those flags, so a config that silently fell back to another layout fails the row. Command: the `features_block.py` command in `## Mutation proof`, `ALL 8 FEATURES BLOCK PASSED` at head and `2 of 8 FEATURES BLOCK FAILED` at base.
- Axes the change does not reach: emitters, zones beyond the two-tank precondition, cooling, secondary heat other than wood, and the control surface. `hp_tank_temp` has one reader (`grep -n "hp_tank_temp" custom_components/heatpump_optimizer/*.py`: `external_heat.py` only, plus this one coordinator writer).
- Carried harness `dev/audit/harnesses/wood_hp_tank_level.py` (sha1 bc356163845ffa900e0583b6faa05b8224f6d1c8), run as `PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/wood_hp_tank_level.py`:
  - The detector arms are the survey's (`$EXPORT/dev/audit/rounds/round11/D12-survey/wood_hp_tank_level.py` at 645103d828, sha1 b09597180efeac20fb15b501d219048d20fd6273). They read the same at both ends, because the fix leaves the detector alone: `probe` 1.000 kW / 10.44 kWh, `absent` 0.000 / None, `default` 1.714 / 13.34, `seed30` 2.667 / 19.14.
  - The companion `cycle` arm applies the coordinator's own path to the same inputs. `cycle:unmapped` reads `hp_tank_temp=40.0 free_heat_kw=0.686 displacement=0.286 wood_energy_kwh=13.34` at base and `hp_tank_temp=None free_heat_kw=0.000 displacement=0.000 wood_energy_kwh=None` at head.
  - Survey figures re-measured at this merge base: the detector's `default` arm still reads 1.714 kW and 13.34 kWh. Main had not answered G1.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` gives `MODE: SCOPED -- 29 script(s) run, 11 scoped out`. `GATE_SCOPE=auto GOLDEN_MODE=drift PYTHONPATH=tests/hastub bash tests/run.sh` at df0b1be57d: every script ok except `tests/entities.py`, which printed `4 of 2896 ENTITY CHECKS FAILED`. All four were the features.py freeze ("tests/features.py has 106490 lines, above the 106452 tests/features_frozen_budgets.json records"). 5af3fc5e52 compacts the matrix block so that `tests/features.py` is back at 106452 lines, without raising the cap. At 5af3fc5e52: `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `ALL 2896 ENTITY CHECKS PASSED`, `PYTHONPATH=tests/hastub python3 tests/features.py` prints `ALL 6460 FEATURE CHECKS PASSED`, and `python3 dev/audit/harnesses/features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff a181b4980a HEAD`: `Architecture score: dS +0.0000 NULL`.
- `python3 tools/pr/ci_predict.py --apply-inert`: it added `dev/audit/harnesses/wood_hp_tank_level.py` to `tests/harness_headers.py`'s inert reads in `tests/closures.json`, then `no closures, fast, governance or instrument red predicted`.

## Red checks

none

## Forward-carry

- D12 gap outside this diff: on a single-tank layout, a wood install now gets no mix credit (free heat 0, wood energy None) unless a buffer probe is mapped, and no surface says so. The `valve_outlet_temp_entity` description in `translations/en.json` says "With the tank sensors it tells the plan how much of the heating a fire is covering". The `buffer_tank_temp_entity` description names only standing-loss learning (`grep -n "buffer_tank_temp_entity\|valve_outlet_temp_entity" custom_components/heatpump_optimizer/translations/en.json`). The wood plant's setup surface should name the buffer probe as the mix's cold side outside the two-tank layout. Carry: R11-D12-wood-plant

## Friction

- `prepr.sh`: unenforced: at df0b1be57d `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body>` exited rc=0 while `tests/features.py` was 38 lines over its frozen `lines` cap. Only `tests/entities.py` caught it, after 891 s in the scoped gate. `python3 dev/audit/harnesses/features_freeze.py --check` alone refuses it in 20 s on this host. Proposal: a prepr step running that check when the diff touches `tests/features.py`. Carry: dismissed: proposal for round-end instrument triage, which owns new tooling

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
