STATUS: READY

# Pre-work for #4457 (D17-k3-7): a thermostat override never reaches the comfort learner

- Base SHA (origin/main when the branch was cut): `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34`
- Head SHA measured (the code head; this file's commit sits on top and changes no code): `8b53d224cb882d015ba3d9eba39da4f4e40fa797`
- Branch: `prework/r12/4457`. Every figure below was taken at 2026-12-19 (UTC) against that base. If `origin/main` has moved since, the round-12 fixer re-takes them (fixer.md step 6).

## Cause

`climate.HeatPumpOptimizerClimate.async_set_temperature` awaited `coordinator.async_set_target_temperature`, which writes the target into the entry options with `async_update_entry`. Only after that did it call `record_setpoint_override`, and that call records in memory only. The options write fires the entry's update listener (`async_update_options`), and the listener reloads the entry. The reload tears the coordinator down without saving the accuracy store (`_async_save_accuracy` runs from the cycle, not at unload), so the successor coordinator loads a store that holds no override.

## Fix (the commits on this branch, three-dot diff against the base)

1. `coordinator.async_set_target_temperature(temperature, *, override=False)`: once the comfort band has accepted the target, an `override=True` call runs `record_setpoint_override` and **awaits `_async_save_accuracy()` before** `async_update_entry`. A refused target raises before anything is recorded, so the existing "a refused setpoint trains nothing" rule still holds. The learner's own gate (`comfort_learning_enabled`) stays in `record_setpoint_override`. No caller repeats it.
2. `climate.async_set_temperature` calls `async_set_target_temperature(float(temp), override=True)` and no longer calls `record_setpoint_override` itself.
3. Payment, and one owner for the concept: the override event's price-relative arithmetic moves from the coordinator into `comfort_learning.OverrideEvent.from_setpoint`, a pure classmethod. The arithmetic and the evaluation order are unchanged, and the moved guard line is byte-identical (mutant digest `1b2d9dbb` is kept). The coordinator passes its inputs in.
4. Docstring of `async_set_target_temperature` rewritten: it keeps what the method does and drops the history it recounted.
5. Test fixtures: `tests/harness.py` `FakeCoordinator.async_set_target_temperature` takes `override` and records through `record_setpoint_override` as the real method does. `tests/entities.py`'s `_refuse` takes the keyword.

Alternatives considered:
- **Record and save in `climate.py` before calling the coordinator.** Rejected: the band check runs inside the coordinator, so this order would train the learner on a refused setpoint.
- **Hand the event to the successor coordinator through the reload handover.** Rejected: it adds a second persistence channel next to the store (fixer.md step 17, "the existing mechanism, never a parallel one").
- **The harness's perturbation as the fix (save after the write).** Rejected: real Home Assistant schedules the listener as a task that can start eagerly, so a save after the write races the unload. Saving before the write has no such race.

## Harness, both ends

Harness: `harnesses/entA_comfort_override_lost.py` from `refs/heads/r12pre/find/D17-k3` (finder ref at `1ccbb7645ee0c7ff5092ea0e19c2590a3624df5d`), sha1 `dfd97a4b9e9abea759d5f3de1bb8ce3533cebdfb`. Run from the repo root as `PYTHONPATH=tests/hastub python3 <export>/entA_comfort_override_lost.py [--perturb]`. Metric: the live coordinator's `_comfort_learner.overrides` after 8 thermostat sets, each followed by the update listener and a refresh.

| tree | baseline arm | `--perturb` arm | null: learning off | null: no reload |
|---|---|---|---|---|
| base `346ae68de9` | `overrides_counted=0` (`# reloads=8 published overrides=0`) | `overrides_counted=8` | 0 | 8 |
| head `8b53d224cb` | `overrides_counted=8` (`# reloads=8 published overrides=8`) | `overrides_counted=8` | 0 | 8 |

The perturbation (save after the set) reads 8 at both ends. At the head the save already happens before the write, so the perturbation adds nothing, which is what a closed defect predicts. The nulls are the same at both ends: with learning off nothing is counted, and with no reload the record itself works.

## Tests (failing first)

- `tests/features_actuation.py`, span `#4457: a thermostat override reaches the comfort learner's store before the reload`. The span's home is actuation by `python3 dev/audit/harnesses/features_freeze.py --seam tests/features_actuation.py`. It drives the real climate entity over a real coordinator. A store records what was saved, and the entry write reads that record at the moment it happens.
  - At base (the new test file laid over `origin/main`): `FAIL a thermostat override is on disk before the options write that reloads the entry (#4457) [learning on: saved overrides at the write / live = ([None], 1); learning off (null): ([None], 0) ...]`, `1 of 207 FEATURE CHECKS (ACTUATION SEAM) FAILED`.
  - At head: `ALL 208 FEATURE CHECKS (ACTUATION SEAM) PASSED`. That includes the check above and `a target set without override=True records no override and saves nothing (#4457)`.
  - The same check, first written in `tests/features.py` at commit `e9d14bfe64` (test only, before any fix), read `1 of 6489 FEATURE CHECKS FAILED` (that check alone). With the fix at `50dbda7de5` it read `ALL 6489 FEATURE CHECKS PASSED`. It was then moved out because `tests/features.py` is frozen.
- `tests/features_model.py`, span `#4457: an override's relative price, built by OverrideEvent.from_setpoint` (home: model).
  - A mean of exactly `1e-6` records the neutral 1.0. Null: `2e-6` takes the ratio, `500000.0`. No spot records 1.0.
  - A row with no `total`, or a NaN `total`, counts as zero in the mean (control: a `0.0` row).
  - At base: `AttributeError: type object 'OverrideEvent' has no attribute 'from_setpoint'`. At head: `ALL 258 FEATURE CHECKS (MODEL SEAM) PASSED`.
  - This closes the CMP_BOUND gap that `tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator.record_setpoint_override.CMP_BOUND.1b2d9dbb.json` recorded ("an arm on the boundary itself"), so that triage file is deleted.
- `tests/features.py` is byte-identical to the base (`git diff 346ae68de9...HEAD -- tests/features.py` is empty).

## PROOF

`mutant_run.py --probe --diff 346ae68de9...HEAD` was run on **every** mutant `--list` draws on production lines (16). There is no `LINE_REVERT` among them because every fix line is an added line. All 16 print `PROOF`. The fix's own revert (delete the save before the write):

`PROOF custom_components/heatpump_optimizer/coordinator.py:4337 CALL_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

The other 15, by `--cmd`:
- `python3 tests/features_actuation.py`:
  - `climate.py:329` CALL_DEL and CONST_SWAP (`override=False`)
  - `coordinator.py:4318` CONST_SWAP (default `True`)
  - `coordinator.py:4328` STMT_DEL
  - `coordinator.py:4335` GUARD_OFF (`if override:`)
  - `coordinator.py:4336` CALL_DEL (the record)
  - `coordinator.py:10662` STMT_DEL
- `python3 tests/features_model.py`:
  - `comfort_learning.py:90` CONST_SWAP and STMT_DEL
  - `comfort_learning.py:91` CONST_SWAP and STMT_DEL
  - `comfort_learning.py:92` CMP_BOUND, CONST_SWAP and STMT_DEL
  - `comfort_learning.py:93` STMT_DEL

Three mutants survived the first pass: `comfort_learning.py:90/91` CONST_SWAP and `coordinator.py:4318` CONST_SWAP. They are killed by the checks added in the last test commit, re-probed `PROOF`. Run with `PYTHONPATH=tests/hastub` exported; `--cmd` takes no shell prefix. `stress.py` was left to CI's required mutation check, as fixer.md step 5 says.

## Class enumeration (fixer.md step 8)

Rule: `grep -n 'async_update_entry' custom_components/heatpump_optimizer/coordinator.py`, crossed with learner state recorded around each write. The issue names this rule. At head it returns 3 sites:

| site | disposition |
|---|---|
| `_async_rewrite_entry` (`async_update_entry(entry, data=..., options=...)`) | already guarded: it unloads first, writes the stores, then the options, then sets up again. No learner state is held in memory across it. |
| `async_set_target_temperature` | **closed in this diff** |
| `set_thermal_parameters` (`options={**self.entry.options, **params}`) | **open, outside this group's seam.** It resets `_house_heat_loss_samples`, `_buffer_cooling_samples` and the DHW standby learner in memory, writes the options, and only then awaits `_async_save_thermal_learning()` / `async_save_profile()`. That is the same ordering shape. The finder ref carries a separate `harnesses/svcB_set_thermal.py`. The round-12 fixer or orchestrator should check whether a judged finding already owns it before it is carried. Not measured here. |

`grep -c 'record_setpoint_override' custom_components/heatpump_optimizer/climate.py` reads 0 at head (1 at base): no entity records after a write any more. The other `async_update_entry` callers (`services.py`, `away.py`, `debugger.py`, `repairs.py`, `config_flow.py`, `__init__.py`) record no learner state within 12 lines of their write (read by hand, not a census).

## D12 matrix over the axes reached

| comfort learning | caller | band | behaviour | pinned by |
|---|---|---|---|---|
| on | thermostat (`override=True`) | accepted | recorded, saved before the options write | actuation span, check 1 |
| off | thermostat | accepted | nothing recorded (`overrides=0`) | actuation span, check 1 null |
| on | other caller (`override=False`) | accepted | nothing recorded, nothing saved | actuation span, check 2 |
| any | thermostat | refused | raises before the record | `tests/entities.py` "a refused setpoint trains nothing" (fake coordinator) + the coordinator's code order |

Null control for installs that do not set the key: `GOLDEN_MODE=drift GOLDEN_REF=346ae68de9 python3 tests/golden.py` gives `NO STALE FIXTURE: 57 committed fixture(s) still match`, and `tests/env_drift.py` gives `NO STALE FIXTURE: 5`. No claim file is touched. The learner arithmetic is unchanged, so its both-ends rule (zero evidence and the clamp) is met by the harness from an empty store and by the existing cheap-hour, zero-mean and sub-threshold override checks in `tests/features.py`, which pass unchanged.

## Ratchet and score

- `python3 tests/structure.py`: no FAIL. `class_excess_loc` 16409 -> 16386, `max_class_loc` 7439 -> 7416, `module_excess_loc` 21492 -> 21469 (each -23, "not yet recorded"). **No budget file was edited.** The round-12 fixer decides whether to re-record these gains (`--record`, reason in the commit message).
- `python3 tools/audit/archscore/score.py --diff 346ae68de9`: `Architecture score: dS +0.0017 IMPROVES` (`coord_footprint 2518 -> 2515`). The first cut of the fix read `dS -0.0011 WORSENS` (2518 -> 2520). Moving the event construction into `comfort_learning` paid for it.
- No new coordinator method, so `tests/seam_map.json` is unchanged. No budget raise or policy change is needed.

## Tests run (head `8b53d224cb` or `9f75710c5b`; the step between them is docstring-only)

The scoped gate (`tests/closure.py select --diff 346ae68de9`) gives `MODE: SCOPED -- 36 script(s) run, 7 scoped out`. Each script was run with `PYTHONPATH=tests/hastub`. The one not run locally is `tests/stress.py`, which CI runs (fixer.md step 5).

| script | result |
|---|---|
| entities.py | `ALL 3238 ENTITY CHECKS PASSED`. Its `FAIL`-prefixed negative-control lines match the base's run exactly. |
| features.py | `ALL 6488 FEATURE CHECKS PASSED` |
| features_actuation.py | 208 passed |
| features_model.py | 258 passed |
| features_surface.py | 828 passed |
| features_plan.py | 354 passed |
| features_inputs.py | 157 passed |
| features_dhw.py | 29 passed |
| features_cycle.py | 3 passed |
| block_duty.py | 282 passed |
| boost_duration.py | 72 passed |
| guard_pins.py | 606 passed |
| doc_claims.py | 476 passed |
| finite_boundary.py | 138 passed |
| manual_plan.py | 159 passed |
| plan_view.py | OK |
| wood_advisor.py | 28 passed |
| solar_alignment.py | passed |
| config_flow_steps.py | 1039 passed |
| cycle_lane.py | 25 passed |
| debug_collect.py | 200 passed |
| deployment_shape.py | passed |
| assistant.py | 172 passed |
| golden.py (drift) | no stale fixture (57) |
| env_drift.py | no stale fixture (5) |
| typing_ruler.py | 12 passed |
| arch_score.py | 280 passed |
| arch_score_head.py | 18 passed |
| optimality.py | 97 passed |
| backtest.py | 25 passed |
| boost_drift_replay.py | 46 passed |
| harness_headers.py | 112 passed |
| structure.py | no FAIL |
| card.mjs (after plan_view.py) | all passed |
| card_drift.mjs | identical in all 50 states |
| features_freeze.py --check | `HOLDS (0 refusal(s))` |

## What the round-12 fixer must still do to open the PR

1. **Drop this file**: `git rm PREWORK.md` on the PR branch. As a new unclassified tracked file it would turn `tests/entities.py`'s classification check red. Cut the PR branch from this branch's code head, or merge `origin/main` into it if main has moved (never rebase), and re-execute fixer.md steps 2–8 on the merged tree.
2. **Mutation ledger.** `tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.record_setpoint_override.BOOLOP.1b2d9dbb.json` still names the coordinator anchor. That mutant's line now lives at `comfort_learning.py:OverrideEvent.from_setpoint`, with the same digest. `tests/entities.py`'s mark check passes at head, but the pin is for `mutation-autofix` (`--pin-killed`, ci-autofix.md) or for the fixer to move after re-measuring. It was not moved by hand here.
3. Run `tools/pr/prepr.sh` scoped (`PREPR_SKIP_CLOSURES=1`) on the committed tree. Also run `node tools/policy/brief_lint.mjs`. Both were not run here, because they may reach GitHub.
4. Re-take the harness, archscore and structure figures if `origin/main` moved. Stamp the body with the tip and `date -u`. Cite the harness as `$EXPORT/harnesses/entA_comfort_override_lost.py` with sha1 `dfd97a4b9e9abea759d5f3de1bb8ce3533cebdfb`.
5. Disposition the `set_thermal_parameters` seam in the body (the enumeration table above): a distinct finding by id if one exists, otherwise by finding-propagation.md.
6. Body `Closes #4457`, then hand off through `seat/body_push.sh` / `handoff_push.sh` as the `hpo-author` App (decision 0011).
