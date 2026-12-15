`R11-N-CONFOUNDED-LEARNER`: guard the remaining `#3760` unplanned-DHW consumer seams in `coordinator.py` and `heat_energy.py`, add the static AST enumerator and guard/probe registration barrier for `N-confounded-learner` in `tests/entities.py`, and record `dev/audit/rca/R11-N-confounded-learner.md` (`bugclasses.json` `"status": "barriered"`).

Refs #3760. All remaining `#3760` instances are `0`, controls hold, and `dev/audit/rca/R11-N-confounded-learner.md` is complete (a closing keyword for `#3760` is withheld while `origin/main` still carries `#3760` under `R11-SEAM-learners`' `issues` with `fixes: []` rather than `R11-N-CONFOUNDED-LEARNER`'s `fixes: [3760]` on `origin/handoff/audit-r11-roster`, because `prepr.sh --body-check` and `pr-contract` derive `intended` from `origin/main`'s roster).

## Head

`cbd031684c81c215cea5d37d9e8c52116d3db21c` (merge base `f537f5b739fc7480f797ad7e8e5a57e4a70bfe46`).

What is built:
- `custom_components/heatpump_optimizer/heat_energy.py` (`SlabSplit`, `HeatEnergyMeter.interval_space_heat_kw`, `HeatEnergyMeter.slab_space_split`, `HeatEnergyMeter.pending_unplanned_charge`): single-source unplanned-DHW-charge guards for interval space heat (`integrated=False`), unsensed-slab split attribution, and settled accuracy-sample checks.
- `custom_components/heatpump_optimizer/coordinator.py`:
  - `_interval_measured_heat_kw`: delegates to `HeatEnergyMeter.interval_space_heat_kw`, withholding heat kW (`None`) on an unplanned DHW charge so `_replay_gate` keeps `UNMETERED_POWER_FREEZE` for both `_async_learn_house_heat_loss` and `_async_learn_lower_floor_loss` on unmetered heat-metered installs, and `_observe_hybrid_interval` receives `None` rather than DHW kW.
  - `_propagated_slab`: delegates to `HeatEnergyMeter.slab_space_split`, setting `space_served=False` (`0.0 kW`) on unplanned DHW charges under both power-only and heat-metered configs so DHW energy does not warm the unsensed slab prior.
  - `_accuracy_freeze_allows_sample` and `_record_accuracy`: skip `AccuracySample` (blocking `accuracy.heat_loss_refit` pollution) on unplanned pending splits while preserving `dhw_energy_kwh` accumulation in `_accumulate_energy`.
- `tests/features_model.py` (`R11-N-CONFOUNDED-LEARNER`): four failing-first behavior and null-control checks over `_interval_measured_heat_kw` (`_replay_gate`, `_async_learn_house_heat_loss`, `_async_learn_lower_floor_loss`), `_propagated_slab`, `_observe_hybrid_interval`, and `_record_accuracy` (`heat_loss_refit` + `_energy_totals`).
- `tests/entities.py` (`R11 N-confounded-learner barrier`): static AST scan `_r11_confounded_learner_seams` enumerating all `108` learner/fold/observe/ingest/refit and split-consumer seams across `custom_components/heatpump_optimizer/` against `_R11_CL_REGISTRY` (`guarded` vs `non_parameter`), requiring executable AST guard tokens (post-docstring) and live probe anchors in `tests/`.
- `dev/audit/rca/R11-N-confounded-learner.md` and `dev/audit/config/bugclasses.json`: class RCA record and `N-confounded-learner` transition from `"open"` to `"barriered"`.

## Mutation proof

- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --scope changed --base origin/main --scripts tests/features_model.py`: pinned all `8` newly introduced mutation sites across `coordinator.py` and `heat_energy.py` (`coordinator.py:1024 RETURN_DEL`, `1340 BOOLOP`, `1340 RETURN_DEL`, `9835 GUARD_OFF`; `heat_energy.py:580 GUARD_OFF`, `582 RETURN_DEL`, `598 BOOLOP`, `598 RETURN_DEL`), replacing the `3` invalidated anchors on edited lines.
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base origin/main --scripts tests/features_model.py`: `PIN RE-VERIFICATION: 6 reproduced, 0 not reproduced`; `0 survivor(s) of 6 evaluated = 0.0%, cap 20.0%` (`MUTATION TABLE PASSED`).
- `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff "$(git merge-base origin/main HEAD)...HEAD" --cmd 'python3 tests/features_model.py'` (`per-mutant timeout 104s`, baseline `34.7s`):
  - `PROOF custom_components/heatpump_optimizer/coordinator.py:1340 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/coordinator.py:9835 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/heat_energy.py:580 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/heat_energy.py:582 CONST_SWAP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/heat_energy.py:589 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `mutant_run.py --probe` (`--spec` reverting `not self.unplanned_charge(plan_split)` inside `HeatEnergyMeter.slab_space_split`): `PROOF slab_space_split_revert: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`.

## Null control

- Value probes (`tests/features_model.py`, `ALL 220 FEATURE CHECKS (MODEL SEAM) PASSED`):
  - `_interval_measured_heat_kw`: unplanned charge holds `None` and freezes both house/lower learners (`UNMETERED_POWER_FREEZE`, `0` samples); null controls `no_rise` and `observed_space` yield `6.0 kW` and fold `1` sample each, while `planned_dhw` and `observed_mixed` (dwell-observed 50/50 cycle) hold `None`.
  - `_propagated_slab`: unplanned DHW under power-only (`2.0 kW`) and heat-metered (`6.0 kW`) equals `no_heat_null` (`24.680 C`, `< 1e-6`), while `space_power_null` and `observed_space_null` warm the slab (`> 25.0 C`).
  - `_observe_hybrid_interval`: sees `[None]` under unplanned DHW rise and `[6.0]` on `no_rise` null (`observed.interval is not None` in both).
  - `_record_accuracy`: unplanned DHW records `0` `AccuracySample`s and `0` `heat_loss_refit` pairs while booking `dhw_energy_kwh = 1.0`, `space_energy_kwh = 0.0`; `no_rise_null` (`1, 0.0, 1.0, 1`) and `planned_share_null` (`1, 0.2, 0.8, 1`) record normally.
- R11 barrier controls (`tests/entities.py`, R11 N-confounded-learner barrier slice `ALL 2 R11 CL BARRIER PASSED`, `python3 -m py_compile` ok):
  - Live tree enumerates `108` seams with `0` unlisted/stale entries and `0` missing guard tokens or probe anchors; benign helper fixture returns `0` seams / `0` refusals; cohort covers R10 (`#2223`), R11 (`D12-s3-03`, `D2-s3-09`, `D2-s3-11`, `D7-s2-01`), and `#3760` consumer seams; planted `_fold_gain`, planted `learner_newton_step` caller, stripped `_interval_measured_heat_kw` guard, and removed `R11-N-CONFOUNDED-LEARNER` probe anchor each refuse cleanly.
- Full `tests/entities.py` (`2481.5s` recorded in `tests/closures.json`) and full `tests/run.sh` / `tests/features.py` were not run end-to-end under the per-command wall-clock limit and are deferred to CI (`tests/entities.py` R11 barrier slice and `features_block.py` passed locally).

## Figures

- Model seam checks: `ALL 220 FEATURE CHECKS (MODEL SEAM) PASSED` (`PYTHONPATH=tests/hastub python3 tests/features_model.py`)
- Input seam checks: `ALL 107 FEATURE CHECKS (inputs) PASSED` (`PYTHONPATH=tests/hastub python3 tests/features_inputs.py`)
- Guard pin checks: `ALL 602 GUARD PIN CHECKS PASSED` (`PYTHONPATH=tests/hastub python3 tests/guard_pins.py`)
- `#3835` unplanned-charge block checks: `ALL 27 FEATURES BLOCK PASSED` (`PYTHONPATH=tests:tests/hastub python3 tools/audit/seat/features_block.py 'R.section("R11-SEAM-learners: the one freeze predicate")' 'R.section("#3616 R11-OUTSIDE-ROOMS-3B:'`)
- Doc claims & comment ratchet: `ALL 473 checks PASSED` (`PYTHONPATH=tests/hastub python3 tests/doc_claims.py`); `long_units_head=2261 == 2261` (`python3 tests/comment_ratchet.py`)
- Structure, budgets & freeze: `STRUCTURE RATCHET PASSED` (`PYTHONPATH=tests/hastub python3 tests/structure.py`); `budget_raises=0` (`python3 tools/policy/budget_raise_gate.py`); `FEATURES FREEZE: HOLDS (0 refusal(s))` (`PYTHONPATH=tests/hastub python3 dev/audit/harnesses/features_freeze.py --check`); `GUARD: 0 refusal(s)` (`python3 tests/layout.py`); `TOTAL: 0 error(s)` (`node tools/policy/brief_lint.mjs`); `0` copy findings (`PYTHONPATH=tests:tests/hastub python3 tests/closure.py no-copies`); `NO UNCLAIMED DRIFT` (`python3 tests/env_drift.py origin/main`); `85 classes, 1226 instances, 189 rca entries, 0 violation(s)` (`python3 tools/audit/fold_ledger.py check`)
- Mutation inventory & sample: `475 unpinned site(s) of 9479 candidate sites` at both `origin/main` and `HEAD`, `0 survivor(s) of 6 evaluated = 0.0%` (`PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base origin/main --scripts tests/features_model.py`)
- D12-s3-03 counter spans: `inflated_space_spans=2`, `inflated_spans_folded=0`, `space_spans_folded=1`, `cop_records=3`, `dhw_cop_records=0` (`PYTHONPATH=tests:tests/hastub python3 dev/audit/rounds/round11/D12/s3/counter_spans.py --sees-dhw --no-mode`)
- D2-s3-09 draw range: `narrowing_censored_kw=0.000 kW`, `narrowing_uncensored_agree_kw=0.000 kW`, `uncensored_overstated_learned_max_kw=4.000 kW` (`PYTHONPATH=tests:tests/hastub python3 dev/audit/rounds/round11/D2/s3/m5_drawrange.py --run-samples 200`)
- D7-s2-01 learner freeze: `learners_universe=21`, `learners_examined=19`, `contaminated_ingest=0` (`PYTHONPATH=tests:tests/hastub python3 dev/audit/rounds/round11/D7/s2/m3_learner_freeze.py`)
- Carry #4239 slab restart & twozone lower carry: `VERDICT slab_estimate=kept null_control_scale=kept` (`PYTHONPATH=tests:tests/hastub python3 dev/audit/intake/4239/repro_slab_restart.py`); `no_lower house_scale=0.8853 min_scale=0.8539`, `lower house_scale=1.0000 min_scale=1.0000` (`PYTHONPATH=tests:tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --restart-every 24 --cycles 96 --no-oracle-slab --power-entity`)

## Architecture score

`Architecture score: dS +0.0000 NULL` (`python3 tools/audit/archscore/score.py --diff origin/main`): `SlabSplit` `NamedTuple` in `heat_energy.py` keeps `coord_footprint` unchanged at `2486`, `0` inadmissible rises.

## Unpinned sites

None (`0` unpinned sites added; `475` at `origin/main` `f537f5b739fc`, `475` at `HEAD`).

## Red checks

None (`tools/pr/ci_predict.py --base origin/main`: no closures, fast, governance or instrument red predicted).

## Forward-carry

- `#4290` carry (`Carry: #3760`, `dev/audit/intake/4239/repro_slab_restart.py` + `dev/audit/harnesses/twozone_lower_carry.py --restart-every 24 --cycles 96 --no-oracle-slab --power-entity`): verified `VERDICT slab_estimate=kept null_control_scale=kept` and `no_lower min_scale=0.8539 house_scale=0.8853`; this startup transient reflects the Cycle-0 cold `room + 1.0` slab seed and un-flushed restarts already covered by `tests/features_model.py`, not an open `N-confounded-learner` defect. Carry: dismissed: startup slab-seed transient outside N-confounded-learner and already covered in tests/features_model.py

## Friction

none

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
