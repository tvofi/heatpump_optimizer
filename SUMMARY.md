STATUS: FINAL
# R12 pre-intake finder — D7 slice 2 of 3

Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (detached worktrees).
Slice: `dev/audit/config/scopes.json` D7 `seats`, index 1 (`s2`; 1 mod 3 = k-1): steps M2 sysid plant, M3 learner freeze, M4 implied order.
Cells enumerator: `python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D7-s2` -> universe=128 files x {M2,M3,M4}; examined=128 per step.

Findings: 5 (findings.jsonl): D7-k2-1 low (M4), D7-k2-2 medium (M3), D7-k2-3 medium (M3), D7-k2-4 medium (M2), D7-k2-5 medium (M2).
Every finding's baseline and perturbed (or null) reading was re-run by the slice seat, as well as by the sub-seat. Harnesses are in `harnesses/<step>/`; copy each into `dev/audit/rounds/round12/D7/k2/<step>/` of a baseline checkout and run from the root with PYTHONPATH=tests/hastub.
DX0 (security/privacy) findings: 0.
Exposure: none (no docs/ or GitHub reads beyond the briefs ref).

Coverage gaps:
- M3: VVC circulation pump x DHW standby not measured (no gate exists; contamination via the lower-envelope fold is judged unlikely). Lower-floor loss shares the house gate (coordinator.py:5852) and was not measured on its own.
- M3 lead (no harness): away x house heat-loss / solar aperture replay uses the occupied internal-gains profile (thermal_model.py:3424); the bias size is not measured.
- M4 lead (no harness): coordinator.py:5722-5786 _async_learn_house_heat_loss holds a params copy across the _replay_fabric await. Not measured for lack of time.
- M4: solve_order --perturb-seed reads 0 (install-specific detector gap).

## M2 sysid plant — DONE
Findings: 2 (D7-k2-4, D7-k2-5; both medium, bug).
Premise note: production fit is two-state `identify_slab` (sysid._finish ~2203-2240), not first-order; first-order `identify()` measured as a comparison arm.
Non-findings: first-order identify() "implausible signs" in every cell (27 grid, 12 onset, 3 null), refused by adoption_decision, never entered by production. Free-slab two-exponential arm |bias| 7.62-12.95 % (heavy_old, typical_slab), 3.8-4.6 % (light_new), C_s not identifiable in one night (fit/true 0.18-2.23). light_new refused pre-fit everywhere (±19 %); with --no-prefit-gate fits -15.05..+12.53 % all refused. Declared plant: bias 0.00 % (rollout truth), +1.23/-0.31 % (15-min truth).
Coverage: `m2_cells.py` touching=10 of 128; universe=128 examined=128 not_reached=0. Presets = tests/stress.py BUILDINGS via presets.derive; truth plant ThermalModel.simulate_step.

## M3 learner freeze — DONE
Findings: 2 (D7-k2-2, D7-k2-3; both medium, bug).
Non-findings: `m3_learner_freeze_matrix.py` cells=96 refused=69 admitted=27 clean_refused=0; control `--perturb-away-space` refused 69->74. Refused on all contaminating signals: house heat-loss (+solar aperture, room_source), sysid, flow bias, draw_range/approach, accuracy, curve, comfort quiet period, internal gains (window, pump_signals, external_heat, hybrid, defrost; the last three also away); buffer cooling and COP scale; DHW standby/accuracy on pump_signals/external_heat/defrost; DHW usage/draw stats also away; freq map on pump_signals/defrost; defrost derate on window/pump/external/hybrid. 27 admitted cells judged by-design (signal does not contaminate that kind).
Learner-freeze-vs-COP-flow: `m3_cop_flow_freeze.py` cop_freeze_refused=1 for pump_signals/external_heat/hybrid/defrost, 0 clean; window/away 0 by design; anded=0 (heat_energy.py:684); `--perturb` all 0. Held.
Code-read only: duty_switch/dhw_approach void on defrost; price model, peak tracker, wear, ledger, debugger ingest no plant/room sample; buffer learner kinded ROOM_AIR (over-freezes only).
Lead (no harness): away x house heat-loss/solar aperture replays with the occupied internal-gains profile (thermal_model.py:3424) while internal-gains learner refuses (coordinator.py:9173); bias unmeasured; owner learning_freeze/fabric learners.
Coverage: enumerator `m3_enumerate.py --list` (46 ingest methods, 31 freeze-consult sites); matrix 16 learners x 6 signals (+clean) universe=96 examined=96; file cells universe=128 examined=128. not_reached: VVC circulation pump x DHW standby; lower-floor loss shares house gate (coordinator.py:5852), not separately measured.

## M4 implied order — DONE
Findings: 1 (D7-k2-1, low, bug).
Non-findings:
- last_buffer_trajectory removed by e1a14f9f24 (#438); buffer_temps returned from simulate_trajectory and passed to terminal_cost (optimizer.py:5641-5679). `solve_order.py`: second call / reorder / optimize-after-other-solve diffs all 0.000e+00; null (two fresh optimizers) 0; detector check `--perturb` buffer diff 24.20 degC, terminal 2.256; `--perturb-warm` space 0.1602 kW. Gap: `--perturb-seed` reads 0 (install-specific).
- Optimizer per-solve attrs re-set each optimize() (optimizer.py:4795,4866,5039,5067-5069,5271/5286,5991; try/finally 5814-5821; thermal_model.py:3985-3988; valve_store.py:603).
- Old-context readers across an await: ctx_holders.py stale_across_await=17, all read-only consistent snapshots.
- async_update_thermal_params: no await between read (6472) and replace (6473).
- Construction-time holders: attr_holders=1 (coordinator.py:5667, deliberate baseline); 5 config consumers read no quiet keys; stale holders 0.
Coverage: seams universe=20 (ctx_holders.py) examined=20; file cells universe=128 examined=128 (cells.py). not_reached: lead only — coordinator.py:5722-5786 _async_learn_house_heat_loss keeps a params copy across _replay_fabric await; unmeasured for time.
