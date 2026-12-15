Fix review: blocked 8c157394cf403e23b8e4dcb712815bc40e152b7a class-open: axis learner/fold/observe/ingest/refit/split-consumer unenumerated (e.g. coordinator.py::_settle_defrost, sysid.py::SystemIdentification.identify_slab)

bus-nonce: 90f6013d7e555dd1da02d1853da0220a

## Summary (Review Round 1)

Adversarial `fix-review` of PR `#4308` (`fix/r11-n-confounded-learner`, `R11-N-CONFOUNDED-LEARNER`, Refs `#3760`) at head `8c157394cf403e23b8e4dcb712815bc40e152b7a` (merge-base `2eef5317ed7c899d092e093bcd59977ccd6338fa`).

The targeted runtime fixes in `heat_energy.py` (`interval_space_heat_kw`, `slab_space_split`, `pending_unplanned_charge`) and `coordinator.py` (`_interval_measured_heat_kw`, `_propagated_slab`, `_accuracy_freeze_allows_sample`, `_record_accuracy`) fix the three named seams and pass the added value probes (`tests/features_model.py`, `220/220` checks). However, PR `#4308` cannot be approved because:
1. The PR marks class `N-confounded-learner` as `barriered` (`done`) across `custom_components/heatpump_optimizer/`, yet leaves live unplanned-DHW consumer/learner seams unguarded (`coordinator.py::_settle_defrost`, `coordinator.py::_settle_interval_diag`), leaves major online parameter learners and split consumers unenumerated in `tests/entities.py` (`_r11_confounded_learner_seams`), misses planted consumer additions, and checks vacuous AST guard tokens on registered learners.
2. Since `2eef5317ed7c`, `origin/main` advanced to `0e8b08c803ef52abd07145d24cd256e893284219` (PR `#4294`), causing a content merge conflict in `tests/entities.py` (`mergeable=CONFLICTING`, `mergeStateStatus=DIRTY`).

## Block

1. **Live unguarded unplanned-DHW parameter learner — `coordinator.py::_settle_defrost`** (class-open, Carry: R11-N-CONFOUNDED-LEARNER):
   - In `custom_components/heatpump_optimizer/coordinator.py:9835-9847` and `9691-9735`, `_record_accuracy()` skips `self._accuracy.record(sample)` via `_accuracy_freeze_allows_sample(..., meter.pending_unplanned_charge(...))`, then calls `self._settle_defrost(sample, defrost_window)` under `power_frozen in (None, "defrosting")`.
   - `_settle_defrost` calls `delivered_ratio(sample)` (where `sample.predicted_power_kw` is planned space power and `sample.actual_power_kw` is measured pump power) and folds `self._defrost.observe(outdoor, sample.humidity, ratio)` gated only by `Sample.DELIVERED_RATIO` (`learning_freeze.py:129, 146`), which skips `_shared` and never checks `REASON_UNPLANNED_CHARGE`.
   - Live reproduction at `8c157394cf40` (`outdoor=2.0 C` frost band, `tank_c=(50.0, 54.0)`, planned `(1.5, 0.0)`, `measured=3.0 kW`, no defrost flag): `accuracy_samples=0`, yet `self._defrost.counts[3][0]=1` and `self._defrost.factors[3][0]=0.9775` fold a false derate into persisted `DefrostDerate` (`defrost` is enumerated in `dev/audit/rounds/round11/D7/s2/enum_m3.py`).
   - `_settle_defrost` is also omitted from `_r11_confounded_learner_seams` / `_R11_CL_REGISTRY`.

2. **Live unguarded unplanned-DHW split consumer — `coordinator.py::_settle_interval_diag`** (class-open, Carry: R11-N-CONFOUNDED-LEARNER):
   - `coordinator.py:1355-1388` calls `heat_energy.meter_of(coord).attribution(_planned_split(pending))` and `draw_range.space_share(a.space, a.dhw)`, assigning `sample.actual_power_kw * share` as space `electrical_power` in `coord._last_interval_record` without checking `pending_unplanned_charge` or `booked_dhw_share`. Also omitted from `_r11_confounded_learner_seams`.

3. **Class barrier `tests/entities.py` (`_r11_confounded_learner_seams` / `_R11_CL_REGISTRY`) does not cover its quantified set (`axis learner/fold/observe/ingest/refit/split-consumer unenumerated`)** (Carry: R11-N-CONFOUNDED-LEARNER):
   - `dev/audit/config/bugclasses.json` sets `N-confounded-learner` to `"barriered"`, and `dev/audit/rca/R11-N-confounded-learner.md` claims `_r11_confounded_learner_seams` scans every module in `custom_components/heatpump_optimizer/` for every learner, fold, observe, ingest, refit, and split-consumer seam and that any new learner, fold, or split-attribution consumer added without a registry entry, executable guard tokens, and live probe fails `tests/entities.py`.
   - `_R11_CL_CALLS` omits `_interval_measured_heat_kw`, `_interval_space_power`, `booked_dhw_share`, `served_space_alone`, `attribution`, `recount_dhw`, `cop_duty`, `dhw_share`, `space_share`, `replay_gate`, and `delivered_ratio`; `_R11_CL_NAME_RE` omits `identify`, `identify_slab`, `step`, `book_measured`, `_settle_*`, `record_day`, `record_miss`, `async_adopt_*`, and `attribute`.
   - Unenumerated existing seams include:
     - All of `sysid.py` (`SystemIdentification.identify`, `identify_slab`, `step`, `book_measured`, `_finish`, `_fdjac`, `_lm_solve`) and `coordinator.py::HeatPumpOptimizerCoordinator._run_system_identification` (which consumes `_interval_measured_heat_kw`), even though `sysid.py::{identify_slab, _fdjac, _lm_solve}` were in Round 10's `enumerate.py`.
     - R10 `enumerate.py` seams `diagnosis.py::attribute` and `drift.py::update`.
     - Split/attribution/learner consumers `coordinator.py::{_settle_defrost, _settle_interval_diag, _replay_gate, _accumulate_energy, _close_fabric_interval, _cop_reference_curve, _async_update_data, async_adopt_heat_loss_refit}`, `curve_learning.py::CurveLearner.{record_day, record_miss}`, `accuracy.py::{_refit_start, _refit_pair, _clipped_refit_scale}`, `heat_energy.py::HeatEnergyMeter.{dhw_heat_step, attribution, settle}`, `room_history.py::note`, `draw_range.py::space_draw_kw`, `dhw_planner.py::DhwPlanner._baseline_dhw_economics`, and `optimizer.py::_combi_flux_exchange`.
   - Planted consumer escapes: in-memory AST checks injecting a new caller of `_interval_measured_heat_kw`, `booked_dhw_share`, `served_space_alone`, `attribution`, or `delivered_ratio`, or a new function named `identify`, `identify_slab`, `_settle_defrost`, `record_day`, or `attribute`, produce `in_seams=False` and `errs=[]` (`tests/entities.py` stays green).
   - Vacuous AST guard-token checks: `_r11_confounded_learner_refusals` checks plain substring containment (`tok in body`) and admits fold/parameter tokens rather than guard logic. Deleting **all** guard branches inside `DrawRange.observe_ceiling` (leaving only `self.ceiling.append(1.0)`) or deleting **all** guard checks inside `accuracy.heat_loss_refit` (leaving `_ = (min_delta, max_residual); return ...`) produces `errs=[]`.

4. **Merge conflict against `origin/main` in `tests/entities.py`** (Carry: R11-N-CONFOUNDED-LEARNER):
   - `git merge-tree --write-tree origin/main 8c157394cf403e23b8e4dcb712815bc40e152b7a` exits `1` with `CONFLICT (content): Merge conflict in tests/entities.py` against `origin/main` `0e8b08c803` (PR `#4294`, non-claim file). `gh pr view 4308` reads `mergeable=CONFLICTING, mergeStateStatus=DIRTY`.

## Non-blocking observations

- `_async_update_data` runs `async_run_optimization()` (updating `self._current_action`) before `_record_accuracy()` -> `_fold_flow_lift(self, now)` (`coordinator.py:9756`), so `_fold_flow_lift` evaluates `coord._commanded_split()` (next cycle) rather than `pending["split"]` (closed cycle). Under closed cycle planned DHW `(0.0, 2.0)` (`supply=55 C`, `tank_c=(54.0, 54.0)`) followed by next cycle space `(2.0, 0.0)`, `_fold_flow_lift` folded `flow_bias={'bias_k': 31.557142857142857, 'samples': 1}`. Carry: R11-N-CONFOUNDED-LEARNER
- Under idle plan `(0.0, 0.0)` with `measured=2.0 kW` and `tank_c=(50.0, 54.0)`, `unplanned_charge` returns `False` per `#3835` (`tests/features.py:105385`), yielding `slab=25.0265`, `acc_samples=1`, `dhw_kwh=0.0`, `space_kwh=1.0`. Carry: dismissed: pre-existing #3835 design boundary pinned in tests/features.py


## Evidence

### Verification Commands & Harnesses (Executed at `8c157394cf403e23b8e4dcb712815bc40e152b7a`)
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 220 FEATURE CHECKS (MODEL SEAM) PASSED` (incl. 4 `R11-N-CONFOUNDED-LEARNER` checks).
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 107 FEATURE CHECKS (inputs) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 602 GUARD PIN CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`module_excess_loc=21576`, `seam_cut_total=416`, `max_class_loc=7499`, `coordinator_attrs=133`).
- `venv-ha` `tests/typing_ruler.py --mypy`: `ALL 9 typing-ruler checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/comment_ratchet.py --base origin/main`: `RESULT base=2eef5317ed7c files=229 long_units_base=2261 long_units_head=2261`, `comment_ratchet: OK`.
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only`: `claims hygiene: origin/main ok` (`--all` exceeded 600 s per-command limit on 2 vCPUs).
- `tests/entities.py` (`R11 N-confounded-learner barrier` slice): `Executed R11 barrier slice: failures=0` (full `tests/entities.py` recorded `2481.5 s` in `tests/closures.json`, omitted under 600 s cap).
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`.
- `python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 2eef5317ed7c (a data-file read is not seen)`.
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tools/audit/fold_ledger.py check`: `fold_ledger: 85 classes, 1226 instances, 336 in-tree judge survivors (rounds [8, 10, 11]), 189 rca entries`, `fold_ledger: 0 violation(s)`.
- `python3 -I tools/policy/budget_raise_gate.py --base 2eef5317ed7c --head 8c157394cf40 --pr 4308`: `RESULT budget_raises=0 count`, `PASS: no budget raise; no owner review is owed`.
- `python3 -I tools/audit/carry_audit.py pr 4308`: `CARRY-AUDIT #4308: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)`.
- `dev/audit/rounds/round11/D12/s3/counter_spans.py --sees-dhw --no-mode`: `cycles_ok=16 (of 16)`, `inflated_spans_folded=0 count`, `dhw_cop_records_unseen=0 count`.
- `dev/audit/harnesses/r11_dhw_unflagged_charge_heat.py`: `RESULT learner_takes_heat=True`, `booked_kwh_unplanned_counter_max=0.0000 kWh`, `booked_kwh_draw_then_charge_counter_min=0.9280 kWh`, `booked_kwh_planned_counter_max=0.0000 kWh`.
- `dev/audit/rounds/round11/D7/s2/m3_learner_freeze.py`: `learners_universe=21`, `learners_examined=19`, `contaminated_ingest=0`.
- `dev/audit/rounds/round11/D2/s3/m5_drawrange.py --run-samples 200`: `narrowing_censored_kw=0.000 kW`, `narrowing_uncensored_agree_kw=0.000 kW`, `uncensored_overstated_learned_max_kw=4.000 kW`.
- `dev/audit/intake/4239/repro_slab_restart.py`: `VERDICT slab_estimate=kept null_control_scale=kept`.
- `dev/audit/harnesses/r11_sysid_measured_heat.py`: `measured r=0.85/1.15 lo=-0.00 hi=+0.00` (all controls held).
- `dev/audit/harnesses/twozone_lower_carry.py --restart-every 24 --cycles 96 --no-oracle-slab --power-entity`: `CELL no_lower house_scale=0.8853 min_scale=0.8539`, `CELL lower house_scale=1.0000 min_scale=1.0000`.
- `mutant_run.py --probe` (`tests/features_model.py`): `PROOF` killed on all 4 unpinned PR hunks (`coordinator.py:1168 LINE_REVERT`, `coordinator.py:1170 LINE_REVERT`, `coordinator.py:1340 LINE_REVERT`, `heat_energy.py:598 RETURN_DEL`; see `ev/02_checks_and_harnesses.txt`).
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched in `2eef5317ed7c...8c157394cf40`.
- Live CI (`gh api .../check-runs` and `merge_train.py classify` at `0e8b08c803` main): `RED 8c157394cf403e23b8e4dcb712815bc40e152b7a ... cause: conflict`; `tests / replay` (`152344094077`) `in_progress` at review close; `tests / nightly-status` (`152344093488`) `failure` (non-gating).
