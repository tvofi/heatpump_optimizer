# Verifier of D2, round 12: M5 catch-up (seat D2-s3)

Input 79c95552, baseline c9e0387c, main 0bd38e01. One verifier; nothing here was written by the finder.

| finding | vote | severity | finder | re-run | perturbed | my number | at main |
|---|---|---|---|---|---|---|---|
| D2-s3-81 | verify | medium | 0.2279 | 0.2279 | 1.0207 | 0.2427 | yes |
| D2-s3-82 | verify | medium | 0.2005 | 0.2005 | -0.0125 | 0.1649 | yes |
| D2-s3-83 | verify | medium | 49.0 | 49.0 | 2.5 | 288 foreign samples kept after a supply change; 96 after a tank or buffer change; 0 with the same entities | yes |

## D2-s3-81: Once the joint heat-loss fit engages, the internal-gains profile stops learning the hour of day

Vote: **verify**, medium. A learned value is wrong with no expiry, but only on installs that turned internal-gains learning on, and the worst open-loop room error I measured is 0.14 K over 6 evening hours.

- Metric: least-squares slope of the 18 learned dark-hour gains on the true ones after 42 days, mean of 6 occupancy shapes; 1 = learned, 0 = not.
- Against the finder: The finder reads (evening mean - night mean) learned over true on 6 shaped cells through the live coordinator. Mine uses every dark hour, six different shapes and a hand-written one-node plant that feeds fold_house_heat_loss_step directly. Comparable in meaning, not in cells.
- Method: harnesses/v_gains.py part A.
- My perturbation: --legacy: slope 0.2427 to 0.9984 (min 0.9837, max 1.0092)
- Main: yes; fabric_learning.py and flow_lift.py are byte-identical to the baseline; run outputs main against baseline: jg identical, jgl identical, vg identical.
- Owner: `custom_components/heatpump_optimizer/fabric_learning.py`; kind production; class: N-confounded-learner is a neighbour only. Mechanism: a second estimator replaces a first and drops a dimension the first learned. The judge decides between a new class and the nearest.
- Duplicates: none. Neighbours #4667 and #4668 (closed; their fix introduced the joint fold) and class issue #4750 (open). None names the lost hour of day. docs/how-it-works.md:1444 calls the learner per-hour.
- Seam rule: Yes: 3 lines at main, the two writes of the joint branch and the per-hour write.

Attacks:

- more time closes it: No: the slope after 180 days equals the slope after 42 in all 6 shapes.
- the household changes its hours after the takeover: The profile does not follow: slope on the new shape -0.087 after 60 more days, 0.9985 with the per-hour fold.
- the moments are not persisted, so a Home Assistant restart puts the per-hour fold back in charge until 192 samples: Partly true: with a weekly restart the slope is 0.32 to 0.96. The defect is worst on an instance that is not restarted, and the learned shape depends on when the user restarts.
- null control, flat true gains: 0.3 kW: spread 0, scale error 0. 0.6 kW: joint fold right (0.5995 kW, scale +0.0000), per-hour fold wrong (0.2575 kW, scale -0.081). A fix must keep the joint level.
- leave-one-out: 0.1905 to 0.3296 over 6 shapes; without the lowest cell 0.2532.
- reachable in real Home Assistant: Yes with internal_gains_learning_enabled (default off) and a dT variance of 4 K^2; the finder drives _async_learn_house_heat_loss itself. No executor or stub behaviour is involved.
- severity by consequence: Largest single-hour error 0.09 to 0.47 kW, scale error -5.3 to +5.7 %, worst room error 0.14 K. Bounded: medium at most.

Corrections:

- The scale bias is not always upward: a night-time peak gives -5.3 % in my cells; the finder states +2 to +11 % for evening peaks.
- The per-hour fold still runs for the first 192 samples after each restart, which the report does not say.

Carry: #4750

## D2-s3-82: Room-sensor noise biases the joint heat-loss and gains fit upward, up to the gains clip

Vote: **verify**, medium. Opt-in, and scale and gains errors cancel near the mean dT while the gains stay under the clip. In calm weather at 0.1 degC the clip breaks the cancelling and the heat need reads about 50 % high.

- Metric: learned / true heat-loss scale - 1 at white room-reading noise of 0.1 degC, mean over 10 weather and noise seeds, plant equal to its configuration.
- Against the finder: The finder averages 5 seeds over three weather widths. I average 10 seeds at one width (sd about 4 K) and report calm weather (sd 1.8 parameter) apart: +0.6264.
- Method: harnesses/v_gains.py part B, plus the closed form sigma^2 C / (dt var(dT) U).
- My perturbation: --clean-dt: +0.1649 to +0.0094; calm +0.6264 to +0.0151
- Main: yes; fabric_learning.py and flow_lift.py are byte-identical to the baseline; run outputs main against baseline: sd identical, cd identical, noise identical, noisel identical, vg identical.
- Owner: `custom_components/heatpump_optimizer/fabric_learning.py`; kind production; class: N-confounded-learner
- Duplicates: none. #4668 (closed) is the one-sided clip on the gains, a different mechanism; its fix introduced this fit. Class issue #4750 (open) does not hold this one.
- Seam rule: Yes for the regressor: 3 lines at main, the moments that take the noisy dT. The target z on the line above them carries the same error.

Attacks:

- does the stated mechanism predict the size: Yes: closed form 0.0062, 0.0389, 0.1555 and calm 0.6135 against measured 0.0081, 0.0436, 0.1649 and 0.6264.
- is 0.1 degC white noise realistic: It is the high end. 0.02 degC gives +0.8 %, 0.05 degC +4.4 % (calm +16 %), 0.1 degC correlated over 1 h +4.2 %, 0.1 degC quantisation +0.7 %. The headline is one noise level.
- does the integration filter the reading first: No: readings 21.0, 21.1, 20.9, 21.2 arrive unchanged in _current_state.room_temperature (harnesses/v_offset.py).
- does the error reach the plan, or do scale and gains cancel: Heat need at the mean dT is off by +0.2 % at 0.05 degC and +1.3 % at 0.1 degC, at 10 K more +1.5 % and +6.2 %. Once the gains sit on the clip (calm, 0.1 degC) +50 % and +54 %.
- was the replaced per-hour pair better: At 0.05 degC no: +4.4 % both in my cells. At 0.1 degC yes: +5.6 % against +16.5 %, calm +5.3 % against +62.6 %. A fix must not simply return to it.
- null control, no noise: 0.0000 in 10 of 10 seeds.
- leave-one-out: +0.1261 to +0.2081; without the most favourable (highest) seed +0.1601.
- the existing check covers it: No: tests/features_model.py:6270 adds the noise to the residual only and line 6272 passes the noise-free dT.

Corrections:

- The consequence is smaller than the +20 % scale error suggests until the gains reach the clip; the plan sees the net heat need.
- The bias grows as the inverse of the dT variance, so weather matters as much as the noise level.

Carry: #4750

## D2-s3-83: Learned charging offset survives a change of the supply or tank sensor it was measured with

Vote: **verify**, medium. A swap heals after at most 49 charging samples and costs about 7 % of hot-water COP meanwhile. Removing the supply sensor never heals (see corrections), which keeps this at medium although the trigger is rare.

- Metric: samples in the reloaded coordinator's _flow_bias that were taken on an entity no longer configured (charge_dhw, charge_space, bias_k), after 96 of each.
- Against the finder: Different metric: the finder counts charging samples until the offset is within 1 K. I measured that too: 49 at a full window, 6 to 49 by how full it was.
- Method: harnesses/v_offset.py: coordinator save, reload on another entity, published charging offset.
- My perturbation: --stamp (entity ids recorded and compared, in memory): foreign samples 288 to 0, recovery 28.4 to 5.0 samples
- Main: yes; fabric_learning.py and flow_lift.py are byte-identical to the baseline; run outputs main against baseline: cells identical, cellsv identical, vo identical, vos identical.
- Owner: `custom_components/heatpump_optimizer/flow_lift.py`; kind production; class: new, or the mechanism of R10-HOTFIX-LEARNER-INPUTS (#3022 voided the heat-loss learners on a sensor swap); bugclasses.json has no class for it.
- Duplicates: none. No issue or register entry found. #3022 is the same mechanism fixed for the two heat-loss learners only. docs/how-it-works.md:1206-1208 states the rule for those two.
- Seam rule: No: it covers the parts of flow_bias, not every persisted learner the property names.

Attacks:

- the number is the median window restated: Partly: old window n needs min(n, 48) + 1 new samples: 6, 13, 25, 49, 49 for 5, 12, 24, 48, 96. 49 is the ceiling, not a typical value for a young install.
- does the stale value reach pricing: Yes: charge_fields with the new configuration's priors publishes 14.0 K; hot-water COP -7.4 % for a sensor 6 K off.
- remove the sensor instead of changing it: Worse: the offset stays 14.0 K after 5000 charging cycles because no sample can arrive, where a fresh install without a probe prices 0.0. Hot-water COP -17.7 %.
- a replacement at the same spot makes the carry right: True, and a void then costs 5 samples at the prior (-2.6 % COP in my cell). The heat-loss learners already accept that trade.
- a workaround exists: The heat-loss reset does not touch flow_bias; the factory reset does, and it drops everything else too.
- null control, same entities: 0 foreign samples, offset kept, COP error 0.
- reachable in real Home Assistant: Yes: changing the entity reloads the entry, and the store is read back by the production loader. The store in both harnesses is an in-memory double; the payload and parser are production.

Corrections:

- Removing the supply sensor belongs in the finding: permanent, not 49 samples.
- The space offset and bias_k are kept in the same way; the finder measured the hot-water offset only.
- The seam rule is narrower than the property: it lists flow_bias and the heat-loss pair. Other persisted learners read from an entity (the finder's two leads: the hot-water profile and draw store, and the heat-loss scale after an outdoor-sensor change) are not on it. Leads, not measured by me.

Carry: dismissed: not carried by the verifier, the judge assigns its group

## Non-findings re-run

- sysid-bias: 0 over the bar of 35 admitted in 264 nights; worst admitted bias +6.63 %
- sysid-bias --no-gate: white 0.05 and quantised admit 8 + 14 = 22 over the bar (finder: 22)
- cross-covariate, quantised and drifting: joint +0.0189 to +0.0235 and +0.0099 to +0.0125
- booked-against-metered: not re-run in full: stopped at my 100 s limit; the last cell printed (valve_upper_direct_slab, floor) was OK

## Harnesses

`harnesses/v_gains.py` (81, 82) and `harnesses/v_offset.py` (83), each run from an export root; outputs in `runs/` (`base.*`, `main.*`; `v*` are mine: vg plain, vgl --legacy, vgc --clean-dt, vo plain, vos --stamp).
Numbers are counts and seeded ratios, thread_factor 1.0000 on every run. The duplicate search covered issues, the rounds 10 to 12 records and dev/programme by term; round-11 probe files were sampled, not all opened.
