# D2.M5 catch-up, round 12 (seat D2-s3)

Baseline c9e0387c07398f535ebda7fffde2991a4df09003 (#4882's merge). Cells: D2.M5 only, 29 of 29 examined. Findings are limited to the round-12 cut
(66 production files, `cut.py --base c9e0387c`). Finding ids start at 81 so they cannot meet the seat's own first-pass ids.

## Method

Each harness drives production code: live coordinators for the learners, the store round trip and the tank path;
`SystemIdentification` for the experiment. The simulated house in `m5_joint_gains.py` is the learner's own model with
other hourly gains and another heat-loss scale, and its slab state is given to the learner, so a real house would be harder.

## Findings

### D2-s3-81 (medium): Once the joint heat-loss fit engages, the internal-gains profile stops learning the hour of day

With internal-gains learning on, 42 simulated days leave the coordinator's hourly profile with 23 % of the true evening-to-night difference, where the per-hour fold it replaces reaches 102 %.

fold_joint_heat_loss_and_gains returns non-None on every dark interval once 192 effective samples and a dT variance of 4 K^2 have accumulated, so fold_house_heat_loss_step never calls the per-hour fallback again. The joint branch fits one gain level over all hours and shifts all 24 entries by the same amount; the interval's hour only selects g_cur. The shape is whatever the per-hour fold gathered between its own gate (about 114 samples) and the takeover. The mis-stated shape also biases the joint heat-loss scale, by +2 to +11 % in the shaped cells.

- Measured: 0.2279 ratio (learned / true evening-minus-night gain); under the perturbation 1.0207 (--legacy: JOINT_GAINS_MIN_SAMPLES = inf in memory, so the per-hour fold stays in charge).
- Null control: true gains equal every hour (0.3 kW): learned shape 0.000, prediction error 0.000 kW; at a flat 0.6 kW the joint fold is right (0.600 kW, scale 1.0000) and the legacy fold is not (0.269 kW, scale 0.9041), so a fix must keep the joint level.
- Command: `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/s3-catchup/m5_joint_gains.py`
- Fix scope: fabric_learning.fold_joint_heat_loss_and_gains / fold_house_heat_loss_step: keep the joint level and heat-loss fit, and fold the interval's remaining residual into its own hour.

### D2-s3-82 (medium): Room-sensor noise biases the joint heat-loss and gains fit upward, up to the gains clip

White room-reading noise of 0.1 degC raises the joint fit's learned heat-loss scale by 20 % on average over five weather runs (5 to 41 %), on a house that matches its configuration.

The opening reading's error e enters the regressor dT as +e and the target z as -e*C/dt, so the least-squares slope gains sigma^2*C/(dt*var(dT)), which the 192-sample and 4 K^2 gates do not bound. The gain intercept rises with it: 0.30 kW true reads 0.90 kW, the clip, in the 3 K weather cells. The #4668 check in tests/features_model.py adds the noise to the residual and passes the noise-free dT, so it cannot see this. 0.05 degC noise gives +5.2 % (1.5 to 10.1 %); 0.1 degC quantisation gives about +2 %.

- Measured: 0.2005 ratio (learned scale / true scale - 1); under the perturbation -0.0125 (--clean-dt: the same noisy residuals, with the true dT handed to the moments).
- Null control: noise 0: scale_err 0.0000 in all five cells.
- Command: `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/s3-catchup/m5_joint_gains.py --seeds --only w0.1`
- Fix scope: fabric_learning's joint moments: a regressor whose noise is independent of the residual's (an instrument such as a lagged or smoothed dT), or a noise-variance correction; extend the #4668 check so the noise reaches dT.

### D2-s3-83 (medium): Learned charging offset survives a change of the supply or tank sensor it was measured with

After the supply sensor is changed and the coordinator reloads, the hot-water charging offset learned with the old sensor still prices the plan, and takes 49 charging samples of the new one to come within 1 K.

flow_bias (charge_space, charge_dhw, coupling, bias_k) is stored with no record of the entities it was fitted on, and FlowCurveBias.from_dict restores it unconditionally. heat_loss_entity_voids covers only the indoor and lower-floor sensors. The offset is a median over 96 samples, so it moves only when more than half are new. The hot-water COP is misread by 7.0 % on average meanwhile (3.9 to 11.4 % for sensor differences of 3 to 9 K). docs/how-it-works.md states the rule for the heat-loss learners: evidence fitted against one sensor says nothing about another.

- Measured: 49.0 charging samples; under the perturbation 2.5 (--void: the stored flow_bias is dropped on the reload).
- Null control: covariate=none (same entities): stale offset 0 K, COP error 0, 0 samples; covariate=indoor shows the heat-loss void working (scale 1.3 to 1.0).
- Command: `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/s3-catchup/m5_cells.py`
- Fix scope: Stamp the supply, buffer, hot-water tank and wood tank entity ids beside flow_bias, and void the parts whose entity changed on load, as heat_loss_entity_voids does.

Internal-gains learning is off by default, so D2-s3-81 and D2-s3-82 affect only installs that turned it on.

## Non-findings

- booked-against-metered: a month's plan, ledger, meter, reason and cost sums agree in all 10 layout x emitter cells. identity_failures 0 of 10 cells (run per layout), largest error about 1e-11 kWh; its perturbations each fail both no_valve cells: overbook x1.1 moves plan_space by 122 kWh, skip-dhw-split moves space by 175 kWh, drop-spot-carve leaves 0.2875 kWh.
- sysid-bias: the adoption gate admits no fit more than 10 % off, over 8 presets, 3 true heat losses and clean, white, quantised 0.1 degC and drifting noise. 0 over the bar of 35 admitted in 264 nights (clean 15/24, white 0.02 12/48, white 0.05 2/48, quantised 5/48, drift 0.02 1/48, drift 0.05 0/48); worst admitted bias +6.6 %; with --no-gate, white 0.05 and quantised admit 22 over the bar.
- cross-covariate, quantised 0.1 degC and slow 0.2 K drift: the joint fit stays close, and closer than the fold it replaced. scale error +1.9 to +2.4 % quantised and +1.0 to +1.3 % drifting; --legacy reads -11.1 to -13.0 % and -0.8 to -1.8 %. White noise is D2-s3-82.
- learner-clamps: at zero evidence the joint fold, charging offset and coupling share return no estimate or the prior, and each walks off its clamp. zero: joint None, offset 10.0 (prior), coupling None; on the clamp: scale 3.0 to 1.0000, gains 0.9 to 0.3000 kW, offset 25.0 to 8.0 K, coupling 1.0 to 0.400.
- power-entity-own-estimate: an estimate is never counted as a measured COP; it does train cop_scale, which the owner ruled on 2026-11-07 (ThermalModel cop_sample docstring) and docs/how-it-works.md states. cop_estimated True, health baselines 0; cop_scale moves 1.0 to 1.6 on an estimate exactly as on a meter. The identity's wording (learns nothing) is stricter than the ruling.
- covariate-moved, indoor: the heat-loss evidence is voided. scale 1.3 and 400 samples become 1.0 and 0.
- tank-fall-after-charge: a 4 K dip at the start of a charge books no draw on any combi store. combi active in 3 of 3 types, learner calls 0, 0.0000 kWh booked; a plain tank books 0.0223 kWh net of the same path.
- draw-range-censored: samples censored at the pump's own minimum do not lower the top a solve books. solve_band top 5.0 kW censored and uncensored; the window's (1.5, 1.5) is read by diagnostics only (planned_range); the learned 1.5 kW floor is the pump's true minimum.

## Leads

- `custom_components/heatpump_optimizer/dhw_learning.py` `DhwProfileLearner.payload`: The hot-water profile, standby rate and draw store are also saved with no tank entity id, so a changed tank sensor would keep them. Read in code, not measured; the file is outside the round-12 cut.
- `custom_components/heatpump_optimizer/coordinator.py` `_async_load_thermal_learning`: In the outdoor-sensor cell the heat-loss scale (1.3, 400 samples) is kept after the outdoor entity changes. The documentation promises a reset for the indoor and lower-floor sensors only, so it is recorded here and not as a finding.

## Harnesses

- `dev/audit/rounds/round12/D2/s3-catchup/m5_joint_gains.py`
- `dev/audit/rounds/round12/D2/s3-catchup/m5_sysid_bias.py`
- `dev/audit/rounds/round12/D2/s3-catchup/m5_cells.py`

## Not finished

Nothing.

## Exposure

No earlier findings, registers or other finders' reports were opened. While locating the wall and the cut, this seat saw round-10 and round-11 file names and the first lines of round-11 D2 harness docstrings in a git grep, the names of round-12 handoff refs, and issue numbers in code comments. docs/how-it-works.md was read for the documented learner behaviour.
