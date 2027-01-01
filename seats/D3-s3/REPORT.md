# D3-s3, round 13: test-suite gaps

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: Linux 6.18 x86-64, 4 cores, Python 3.14.7 (cloud container). Wall numbers are provisional.

## Method

Every site of the seat's cells was mutated. forkmut.py runs a script statement by statement and, before a statement that executes the site, forks with the production function's code swapped; a kill stands only where the same fork with unmutated code is green. Sites left open went to runs with the mutant on disk: group.py splits a red group until one mutant is named, allopen.py puts all open sites on disk and runall.py goes on past a raising statement. typemut.py drives mypy. A green script clears every site on disk with it, unless two mutants mask each other.

Twenty-six kills are attributed from a failing check that names the site's subject, not from a run of that site alone.

## Findings

### D3-s3-01 (medium) No gate check pins the 5 K cap on the dip a hot-water charge may take back from learned draws

With ChargeSettle.advance's cap removed (dhw_learning.py:140) or doubled (dhw_learning.py:85), no script that was run of the file's closure fails a check.

The cap is what keeps an unheated rise after a charge from cancelling more than DHW_CHARGE_DIP_MAX_K of deferred real draw; without it a 7 K rise takes back 7 K instead of 5 and leaves the credit at -2 (deltas.py), so the usage learner would under-read hot-water use. The ledger records both sites as killed by tests/features.py, which stays green on them. One run of every other dynamic script of the file's closure with this site on disk (allopen.py, runall.py) and real runs of env_drift.py --all, golden.py, structure.py, class_ratchet.py, doc_claims.py, deployment_shape.py, arch_score_head.py and typing_ruler.py (mypy on) failed no check for it; harness_headers.py and the two card .mjs scripts were not run, nor the quiet-window full gate.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/gaps.py dhw_learning.py:140 tests/features_inputs.py,tests/guard_pins.py,tests/config_flow_steps.py,tests/features_dhw.py dhw_learning.py:85` = 0 red scripts. Perturbation: drive a neighbouring site these scripts do pin (dhw_learning.py:209:BOOLOP) through the same harness: 1.

### D3-s3-02 (medium) No gate check pins the lower clamp of a heat-curve offset to the entity's own minimum

With the lower clamp of heat_curve.offset_target disabled (heat_curve.py:406), no script that was run of the file's closure fails a check.

For an entity declaring min -2 and a wanted -3 K the shipped line targets -2.0 and says it saturated; the mutant targets -3.0 unsaturated (deltas.py), a write under the entity's declared range. The line after it (407) is pinned, the guard is not. The ledger records the site as killed by tests/features.py, which stays green on it. One run of every other dynamic script of the file's closure with this site on disk (allopen.py, runall.py) and real runs of env_drift.py --all, golden.py, structure.py, class_ratchet.py, doc_claims.py, deployment_shape.py, arch_score_head.py and typing_ruler.py (mypy on) failed no check for it; harness_headers.py and the two card .mjs scripts were not run, nor the quiet-window full gate.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/gaps.py heat_curve.py:406 tests/features_inputs.py,tests/guard_pins.py,tests/config_flow_steps.py,tests/features_dhw.py` = 0 red scripts. Perturbation: drive a site these scripts do pin (heat_curve.py:509:RETURN_DEL) through the same harness: 1.

### D3-s3-03 (medium) Mutation-ledger killed_by rows name scripts that do not kill their mutant

18 of the 23 ledger rows the harness drives name a script that stays green on the row's own mutant at the baseline; 29 rows of the seat's 5619 do so in all.

The ledger's state for a site is the recorded row, and enumerate.py d3-sites prints it as killed; a row stays valid while the anchor and line text match, whatever became of the check that killed it. All 28 sites this seat found surviving without a recorded gap carry such a row, so the two gaps above read as killed. The 29th, dhw_charges.py:650, is killed by features_model.py, not by the guard_pins.py its row names. Site list: data/verdicts.tsv, SURVIVED rows.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/stale_rows.py` = 18 rows. Perturbation: --control: drive one row per killer whose named script does kill it: 0.

### D3-s3-04 (low) mutation_table.run_script leaves a timed-out driver's child processes running

After run_script returns timed_out=True, 3 of 3 child processes the driver had started are still alive.

subprocess.run(timeout=) kills the direct child only. env_drift.py's --capture children outlived their timed-out parent in this seat's runs and kept about two of four cores busy, which slows every later drive toward its own timeout.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/timeout_orphans.py` = 3 processes. Perturbation: --perturb: run the driver in its own session and kill the process group on timeout: 0.

### D3-s3-05 (low) Scripts are scheduled for production files none of whose functions they execute

Over eight fast scripts, 306 of 1035 scheduled (file, script) pairs run no line of any function of the file.

A closure is recorded per file on import, so a script importing the package is scheduled for modules it never calls. Over the 24 recorded dynamic scripts and the seat's 129 package files the share is 456 of 2627. A module-level constant can still reach such a script, so this bounds the waste and does not prove each pair needless.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/m5_idle_pairs.py` = 306 pairs. Perturbation: --perturb: add every production file to open_meteo.py's closure in memory: 461.

## Prescreened candidates (M3) and the check that should have failed (M4)

Survivors of every script run; the last column is the ledger's killer, which stays green.

| site | line | mutant | script whose row claims it |
|---|---|---|---|
| boost.py:324 BOOLOP | `if settle and channel == CHANNEL_SPACE:` | `if settle or channel == CHANNEL_SPACE:` | tests/block_duty.py |
| boost.py:815 CMP_BOUND | `and dt_util.as_utc(parsed_block) > dt_util.as_utc(now)` | `and dt_util.as_utc(parsed_block) >= dt_util.as_utc(now)` | tests/block_duty.py |
| boost.py:994 GUARD_OFF | `if task is None:` | `if False:` | tests/features.py |
| config_flow.py:3987 GUARD_OFF | `if self._prefill_offer is not None:` | `if False:` | tests/config_flow_steps.py |
| cop_law.py:161 CMP_BOUND | `if not all(bounds[0] <= v <= bounds[1] for v in axis):` | `if not all(bounds[0] <= v < bounds[1] for v in axis):` | tests/features_model.py |
| debugger.py:144 GUARD_OFF | `if isinstance(value, (set, frozenset, tuple)):` | `if False:` | tests/debug_collect.py |
| debugger.py:1041 RETURN_DEL | `return bundle` | `pass` | tests/debug_collect.py |
| dhw_charges.py:45 CONST | `WALK_STEPS = 8` | `WALK_STEPS = 16` | tests/guard_pins.py |
| dhw_charges.py:87 CMP_BOUND | `on, low = plan > 0.0, (plan > 0.0) & (plan < floor - 1e-9)` | `on, low = plan > 0.0, (plan > 0.0) & (plan <= floor - 1e-9)` | tests/features.py |
| dhw_charges.py:532 GUARD_OFF | `if tank_shared(model):` | `if False:` | tests/features_model.py |
| dhw_charges.py:621 CLAMP_DROP | `least = min(lowest_kw, full)` | `least = (lowest_kw)` | tests/features_model.py |
| dhw_learning.py:85 CONST | `DHW_CHARGE_DIP_MAX_K = 5.0` | `DHW_CHARGE_DIP_MAX_K = 10.0` | tests/features.py |
| dhw_learning.py:140 CLAMP_DROP | `taken = left = min(-obs[1], self.credit_k)` | `taken = left = (-obs[1])` | tests/features.py |
| dhw_learning.py:372 CMP_BOUND | `if start_delta < DHW_COOLING_MIN_DELTA or end_delta < DHW_COOLING_MIN_` | `if start_delta <= DHW_COOLING_MIN_DELTA or end_delta < DHW_C` | tests/features_model.py |
| dhw_learning.py:796 CMP_BOUND | `if temp_drop < 0.15 or heated:` | `if temp_drop <= 0.15 or heated:` | tests/entities.py |
| dhw_schedule.py:841 GUARD_OFF | `if weekly_windows is None and day_windows is None:` | `if False:` | tests/features.py |
| early_cutoff.py:258 GUARD_OFF | `if inp.disinfecting:` | `if False:` | tests/features.py |
| external_heat.py:375 CMP_BOUND | `if dt_h < cfg.min_sample_hours or dt_h > cfg.max_sample_hours:` | `if dt_h <= cfg.min_sample_hours or dt_h > cfg.max_sample_hou` | tests/features_inputs.py |
| external_heat.py:562 CMP_BOUND | `if rate <= 0.0 or n_steps <= 0 or dt_hours <= 0.0:` | `if rate < 0.0 or n_steps <= 0 or dt_hours <= 0.0:` | tests/features_inputs.py |
| external_heat.py:562 CMP_BOUND | `if rate <= 0.0 or n_steps <= 0 or dt_hours <= 0.0:` | `if rate <= 0.0 or n_steps < 0 or dt_hours <= 0.0:` | tests/features_inputs.py |
| fabric_learning.py:261 GUARD_OFF | `if not np.isfinite(observed):` | `if False:` | tests/features_surface.py |
| freq_control.py:344 CMP_BOUND | `if not np.isfinite(ratio) or not 0 < ratio <= FREQ_MAX_KW_PER_HZ or co` | `if not np.isfinite(ratio) or not 0 < ratio <= FREQ_MAX_KW_PE` | tests/features_plan.py |
| freq_control.py:344 CMP_BOUND | `if not np.isfinite(ratio) or not 0 < ratio <= FREQ_MAX_KW_PER_HZ or co` | `if not np.isfinite(ratio) or not 0 <= ratio <= FREQ_MAX_KW_P` | tests/features_plan.py |
| heat_curve.py:406 GUARD_OFF | `if lo is not None:` | `if False:` | tests/features.py |
| hybrid_source.py:514 GUARD_OFF | `if not configured(config):` | `if False:` | tests/plan_view.py |
| published_plan.py:51 RETURN_DEL | `return value` | `pass` | tests/features.py |
| zone_groups.py:277 GUARD_OFF | `if len({group.from_house for group in groups}) > 1:` | `if False:` | tests/features_inputs.py |
| zone_learning.py:451 BOOLOP | `excess = max(0.0, (state.buffer_tank_temperature if params.slab_fed_di` | `excess = max(0.0, (state.buffer_tank_temperature if params.s` | tests/guard_pins.py |

Hangs (no clean kill): dhw_charges.py:444 CMP_BOUND, dhw_schedule.py:668 CMP_BOUND. Partly driven: draw_range.py:796 CMP_BOUND, duty_legs.py:130 CMP_BOUND.

Closure scripts not run on the survivors: harness_headers.py, card.mjs, card_drift.mjs, stress.py. For survivors other than D3-s3-01 and -02 the source-reading scripts were not all run either.

## Non-findings

- fold_buffer_cooling returning NaN does not persist: _apply_buffer_rate carries @_refuses_non_finite, so fabric_learning.py:261 is a survivor without a user effect by reading; its effect was not executed (`grep -n -A1 '_refuses_non_finite' custom_components/heatpump_optimizer/thermal_learning.py`: decorator stands on _apply_buffer_rate)
- the disinfecting guard of early_cutoff._exempt (line 258) has a second line behind it: supply_hold.tank_reason answers disinfecting next, so the survivor is near-equivalent (`sed -n 246,275p custom_components/heatpump_optimizer/early_cutoff.py`: read, not executed)
- env_drift.py --all kills none of the 152 triaged-equivalent sites, all on disk at once (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/group.py <work> <ids> tests/env_drift.py 1`: 135 and 16 and 1 sites: rc=0, 0 failed)
- 5618 of 5813 sites are noticed by some check (`cut -f3 dev/audit/rounds/round13/D3/s3/data/verdicts.tsv | sort | uniq -c`: 5592 killed, 26 by a failing check that names them)
- a lean run that skips heavy statements without their readers is void: its unmutated control broke 12700 statements; the runs were discarded and lean.py now refuses such a control (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/lean.py`: MAXMARKS=5)

## Resource use (M5, provisional wall)

features.py 2089 s (61 % in 36 statements over 10 s), features_plan.py 1212 s (74 %), features_model.py 830 s (81 %), doc_claims.py 435 s (93 %), golden.py 387 s, boost_drift_replay.py 275 s (97 %), optimality.py 244 s (95 %). Scheduled scripts execute the site's line in 26 % of (site, script) pairs over 8764 sites.

## Unfinished

- D3.M2: Partly driven, not run against every slow script: custom_components/heatpump_optimizer/draw_range.py:796 CMP_BOUND, custom_components/heatpump_optimizer/duty_legs.py:130 CMP_BOUND. The 152 triaged-equivalent sites were driven by forks, env_drift.py and typing only.
- D3.M3: GATE_SCOPE=full GOLDEN_MODE=drift gate for the survivors, first heat_curve.py:406, dhw_learning.py:140, dhw_learning.py:85; stress.py, edge.py, backtest.py and harness_headers.py on them.
- D3.M5: Kill-overlap matrix with no early stop (C22, C23); stress.py (C21); all wall numbers are provisional.

## Harnesses

- `dev/audit/rounds/round13/D3/s3/allopen.py`
- `dev/audit/rounds/round13/D3/s3/deltas.py`
- `dev/audit/rounds/round13/D3/s3/forkmut.py`
- `dev/audit/rounds/round13/D3/s3/gaps.py`
- `dev/audit/rounds/round13/D3/s3/group.py`
- `dev/audit/rounds/round13/D3/s3/lean.py`
- `dev/audit/rounds/round13/D3/s3/m5_idle_pairs.py`
- `dev/audit/rounds/round13/D3/s3/m5_table.py`
- `dev/audit/rounds/round13/D3/s3/mutants.py`
- `dev/audit/rounds/round13/D3/s3/pipeline.py`
- `dev/audit/rounds/round13/D3/s3/runall.py`
- `dev/audit/rounds/round13/D3/s3/stale_rows.py`
- `dev/audit/rounds/round13/D3/s3/target.py`
- `dev/audit/rounds/round13/D3/s3/timeout_orphans.py`
- `dev/audit/rounds/round13/D3/s3/typemut.py`

Exposure: none.
