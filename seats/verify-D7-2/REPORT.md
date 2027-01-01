# verify-D7-2: ten findings of D7-s2

All numbers are counts, ratios or temperatures; thread_factor 1.000-1.106, load1 1.7-5.8 (4 vCPU, shared).
D7-s2-01 and D7-s2-71 are one fault.
Harnesses: v_sysid_wind.py, v_upper_slab.py, v_learners.py, v_window_defrost.py; each header says how to run it.

## D7-s2-01: weaken, low

- Metric: Presets whose admitted fit has |UA_fit/UA_true-1| > 10 % on one simulated 5 m/s night; mine adds weight*(scale-1), the error really written into the heat-loss scale.
- Reproduced: 104 over 10 % of 114 admitted of 360 (calm 0 of 155)
- My number: 51 of 51 admitted over 10 % (bias 14.95-15.20 %, 120 single-zone presets, constant 5 m/s); calm 0 of 46; gusty 5 m/s, eight traces: 19-55 admitted, all over 10 %, written error at most 10.55 %
- Method: Finder's harness re-run in full (720 nights, wind5 and calm) plus --told-wind (360). Own: v_sysid_wind.py, a two-node ODE house integrated by me (no production ThermalModel) driving SystemIdentification on the 120 single-zone presets, and a seeded coordinator beside an unseeded twin for the recovery.
- Attacks: Perturbation told-wind: over 10 % falls from 104 to 0 (114 still admitted, bias -5.72 to 0.00 %). Null calm: 155 admitted, 0 over 10 %, max bias 0.00 %. Leave-one-out: max stays 15.00 %. Gust attack (the finder's wind is perfectly constant): the attack fails: with a gusty wind of mean 5 m/s (sd 0.25-1.44 m/s, four strengths x two seeds) 19 to 55 of 120 single-zone presets are admitted and every one is over 10 % (13.0-18.2 %); two other traces admitted only 1 (mean 5) and 2 (mean 3, bias 6.1 %), so the trace decides how many pass, not how biased they are. Consequence: the gate blends, so the written error is median 4.83 %, max 9.55 %; on the coordinator half of it is gone in 15.5-17.5 h and it is under 1 % in 30-76 h, because the passive learner is unbiased in wind (0.9989/0.9994/0.9997). What the house does wrong: plans on a heat loss up to a tenth too high for one to three days. How often: only after the owner enables the feature (default off) and presses the button, at most once per 30 days, never once the learner has 200 samples. What stops it: the passive learner. That earns low. Same fault as D7-s2-71.
- Reachable: Yes, conditionally: button press with the option enabled, in a steady wind. step() and the coordinator pass no wind, and conditions_met and hold_reason do not refuse one.
- Class: P5 (N-confounded-learner is the near miss)
- seam_rule: No: run, it lists six lines of sysid.py only; the other writers of house_heat_loss_scale (thermal_learning.py:464, 830, 994, 1615) are outside it.

## D7-s2-02: verify, medium

- Metric: Learned heat-loss scale after an 8 h opening minus before; mine expresses the opening as V m3/h of outdoor air (0.335e-3*V kW/K) on my own ODE house.
- Reproduced: +0.1704 at x1.75, +0.1707 at x2.2, 0 of 8 detected, back within 0.03 after 46.1 h and 44.6 h
- My number: +0.0639 / +0.1239 / +0.1707 at 100 / 200 / 350 m3/h over 8 h, 0 of 6 detected; +0.1422 at 600 m3/h although detected; back in 23-46 h
- Method: Finder's harness: responds, responds --drift 0.0, and the fixed arm. Own: v_window_defrost.py window and window0, seven openings x two seeds.
- Attacks: Perturbation drift 0: x1.75 falls to +0.0479 and 4 of 4 trip, as stated. Null closed: +0.0028 (mine +0.0037). Leave-one-out mean dropping the largest +0.1078. Thermostat artefact: with fixed heat x1.75 still moves +0.1706. Wind stand-in: my air-exchange house gives the same size, so it is no artefact of using wind. Duration: a 1 h opening moves only +0.0199, so the harm needs a long opening. Detected openings also leave a residue (+0.14 at 600 m3/h). Lowering the drift alone is not a fix: recovery then takes longer (55 h). Consequence: one night with a window ajar leaves plans buying heat for a house 6-17 % leakier for about two days; no option has to be enabled, and the detector meant to stop it does not fire.
- Reachable: Yes: the house learner and detector run each cycle on the indoor and outdoor sensors; driven through the real coordinator cycle.
- Class: N-confounded-learner
- seam_rule: Partly: run, it finds the detector and the house scale's writers, not the other folds of the same residual (_fold_aperture, _fold_gains, _async_learn_splits, _async_learn_emitters).

## D7-s2-03: verify, low

- Metric: Learner groups that fold a defrost ended before the cycle but refuse one standing at it; mine: share of defrost start minutes whose interval the house learner folds though DefrostWindow recorded the defrost.
- Reproduced: 14 of 16 (defrost), 1 folded even at the instant; cooling and external heat 16 of 16
- My number: 11 of 15 start minutes folded, all 15 recorded by DefrostWindow
- Method: Finder's matrix, matrix --interval-defrost and loop. Own: v_window_defrost.py defrost, an 8-minute defrost at 15 start minutes across the half hour.
- Attacks: Perturbation --interval-defrost: down as stated (finder's 2; log s_matp). Loop re-run: mid 0.8978, at instant 0.9397, any phase 0.8971, none 0.9989. Attack on the harm: refusing every defrost interval does not centre the scale (finder's own 0.8851), so the inconsistency is real but curing it by refusal buys nothing; the 10 % low scale in frost weather has another cause. One grouping attack: 14 of 16 counts state groups, many fed by the same house gate, so it is not 14 independent faults. Low is right.
- Reachable: Yes: any pump that exposes a defrost entity; the listener path was used.
- Class: P2 (one fact, two predicates: the COP and emitter folds ask the window, the others do not); N-duplicated-rule needs agreeing copies
- seam_rule: Yes for the asks: run, 24 ask sites with their kinds; 23 refuse a standing defrost.

## D7-s2-71: weaken, low

- Metric: Percent bias of the fitted UA in a constant 5 m/s wind or 2 mm/h rain, and whether adoption_decision admits it; mine as under D7-s2-01.
- Reproduced: +15.0000 % and admitted in 4 of 4 cells, wind and rain alike; calm 0.0000 %
- My number: 14.95-15.20 % on 51 admitted presets; written into the scale: median 3.97 %, max 9.32 %; gusty 5 m/s, eight traces: 19-55 admitted, all over 10 %, written error at most 10.55 %
- Method: Finder's harness re-run. Own: v_sysid_wind.py as under D7-s2-01.
- Attacks: Perturbation wind 0: 0.0000 %. Null 0.0000 % in all six cells. Reach: the single-zone typical slab cell is run at -10 C, below the experiment's own band (min_outdoor_temp -5), so the harness bypasses conditions_met and that cell cannot happen; 3 of 4 cells stand. Gust attack: the attack fails: with a gusty wind of mean 5 m/s (sd 0.25-1.44 m/s, four strengths x two seeds) 19 to 55 of 120 single-zone presets are admitted and every one is over 10 % (13.0-18.2 %); two other traces admitted only 1 (mean 5) and 2 (mean 3, bias 6.1 %), so the trace decides how many pass, not how biased they are. Severity: high asks for a household harm; the written error is weight*15 %, here 3.3-10.4 %, half gone within 17.5 h and under 1 % within 76 h, after an opt-in button press allowed once per 30 days. Low. Same fault as D7-s2-01.
- Reachable: Yes for three cells; the -10 C cell is refused by conditions_met.
- Class: P5
- seam_rule: No: run, the pattern matches mostly the word 'window' and 'constraint'; only sysid.py:767 is a seam, and the coordinator's call, where the weather is known, is outside it.

## D7-s2-72: weaken, medium

- Metric: objective(p) minus objective_batch(p) on one schedule; mine: regret, the true (batch) objective of the shipped plan over that of the plan solved with the missing track supplied, minus 1.
- Reproduced: 26.275325 in both floor-upper topologies, 0 in the other five
- My number: 6 of 24 hot-water cells change plan, regret max 2.33 %, median 0 %; 0 of 18 without hot water; 0 of 3 null cells
- Method: Finder's harness re-run. Own: v_upper_slab.py runs optimize() as shipped and with only the sixth argument supplied, at the production default (24 h, 15 min) and at 30 min, with and without hot water.
- Attacks: Perturbation: 0.000000. Null: upper radiators, gap 0 and identical plans in every cell. The gap is a constant (coef*cap) less the real deficit, and L-BFGS takes value and gradient from the batch, so most plans do not move: 0 of 18 without hot water at 15 min; at 30 min 4 of 18 with regret at most 0.0009 %. Hot water on is where it bites, since candidate plans are compared by the scalar: 6 of 24 cells ship another plan, all with a worse true objective, 4 of them by 0.1 % or more (2.33, 1.84, 0.35, 0.19 %); dropping the largest leaves 1.84 %. Those plans end the day with an emptier upper slab (horizon bill 7.94 against 18.46 at -10 C). What the house does wrong: on some cold, spiky days it lets the upper slab run down and pays later. What stops it: the next re-plan and the batch gradient. 26.28 itself is no money anyone pays. Medium, not high.
- Reachable: Yes: two-zone house without zone groups whose upper floor heating is answered 'floor' (default radiators); hot water is the usual configuration.
- Class: P2
- seam_rule: Yes for the scalar: run, one call (5259) and one unpack (5239). It does not match terminal_cost_batch.

## D7-s2-73: refute, low

- Metric: Freeze conditions under which the published valve shift differs from the shift of the same cycle without the condition; the finder counts calls instead.
- Reproduced: 9, perturbed 0 (each shift 14.36 K)
- My number: 0 of 5 flags change the sample; flow error 0.000 K ungated, -11.363 K gated
- Method: Finder's harness re-run. Own: v_learners.py valve, whole input cycles of the coordinator with outlet 40 C, tank 50 C, room 20 C.
- Attacks: The finder's 9 is a count of calls with identical inputs: each gives the same 14.36 K a clean cycle gives, so no contamination was shown. valve_curve_shift_k is no slow learner: it is outlet minus curve, replaced by each regulating sample, kept in memory and zeroed after 1 h without one. External heat, defrost, offline, away and boost moved it by 0.000 K, and curve + shift equals the measured outlet to 0.000 K. Stale outdoor: the state falls back to the forecast, and the shift then absorbs the forecast error (0.948 K for 3 K), so the assumed flow is still the measured one. Applying the proposed gate would leave the planned flow 11.363 K from the measured outlet. Ordering: the function reads its sensors through reader, not through _input_health, so running earlier loses nothing. Not run one by one: ventilation, hybrid_source, room_source_releasing; observe_valve_shift reads none of them. The outlet of an idle loop is already held out by loop_ready.
- Reachable: The path is reachable (mixing valve mode manual or smart_read, default none); the harm is not.
- Class: N-confounded-learner claimed; not met
- seam_rule: Yes for this one call site (run: definition, wrapper, one call); not for 'every learner'.

## D7-s2-74: weaken, low

- Metric: Defrost settlement paths that fold with a stale outdoor sensor; mine: difference between the bucket temperature used and the true air.
- Reproduced: 2, perturbed 0
- My number: 6 folds while stale; bucket error 0.00 K / 1.50 K with a forecast 0 / 1.5 K off, 8.00 K without one
- Method: Finder's harness re-run. Own: v_learners.py defrost, real cycles in which the sensor freezes at 2 C while the air goes to -6 C.
- Attacks: Perturbation: 0. The finder passes outdoor_temp=2.0 by hand; in a live cycle a sensor past 180 min is replaced by the forecast, so the stale value is not what indexes the bucket: error 0.00 K with a right forecast, 1.50 K with one 1.5 K off. Only with no forecast row is the last value kept (8.00 K here), and the house then has little to plan on. During the first 180 min the value is not yet stale to any learner. Low: a slightly wrong bucket of a slow average.
- Reachable: Yes, but the claimed stale reading is reached only without a forecast.
- Class: N-confounded-learner
- seam_rule: Partly: run, it lists the coordinator's asks, not the thermal_learning.py ones the property speaks of.

## D7-s2-75: weaken, low

- Metric: CurveLearner.observe calls with a stale lower probe; mine: the curve bias after 15 days in which the lower floor sits under its comfort floor, probe live against stale.
- Reproduced: 1, perturbed 0
- My number: -0.80 K after 15 days with the probe stale, 0.00 K with it live
- Method: Finder's harness re-run. Own: v_learners.py lower, 360 hourly cycles, upper 22.5 C, lower truly 17.5 C.
- Attacks: Perturbation: 0. Null, the live probe: bias stays 0.00 K. Stale: the curve is lowered by 0.80 K in 15 days and the comfort miss is never seen; the step is 0.2 K per 3 good days and the cap -4 K, so it is slow and bounded. What the house does wrong: a slightly lower flow while one floor is already cold. How often: two zones, a lower probe dead for days, curve learning enabled (default off) and a commanded curve. What stops it: the first reading after the probe returns resets the bias to 0. A house that never had a lower probe lives with the same blindness by design. In my run heat_curve.commanded was forced true in place of a configured displace output. Low.
- Reachable: Yes, behind an option that is off by default.
- Class: N-confounded-learner (close to P2)
- seam_rule: No: run, it prints one function; the learners of other zone keys are not enumerated.

## D7-s2-76: weaken, low

- Metric: Scorings of hot-water lead promises while away; mine: the share of settled promises that were filed before leaving.
- Reproduced: 1, perturbed 0
- My number: 44 of 2897 settled while away were filed at home (1.52 %)
- Method: Finder's harness re-run. Own: v_learners.py dhw, 14 days away, promises filed each half hour at the five lead buckets.
- Attacks: Perturbation: 0. Claim narrowed: an away solve plans no draws, so promises filed while away are right to be scored; only those filed before leaving are wrong, 44 of 2897 (1.52 %), all in the first 24 h. The proposed Sample.TANK_DRAW gate would discard the other 2853 valid ones too; voiding the pending promises on leaving is the narrower cure. Consequence: a confidence band in the published plan is a little wide for a while; no plan reads it. Lowest rung.
- Reachable: Yes: away mode with a tank probe.
- Class: P2
- seam_rule: No: run, it prints the one function, not the other scorers.

## D7-s2-77: weaken, low

- Metric: Flag: a context saved by the harness and published later restores the old parameters; mine: publishes in live cycles whose receiver is not the current context.
- Reproduced: 1, perturbed 0 (shared mutable 2, old model sees new parameters 1)
- My number: 0 of 199 live publishes through a superseded context; 0 of 6 writes lost
- Method: Finder's harness re-run. Own: v_learners.py ctx, 60 cycles with six parameter writes interleaved with a running cycle.
- Attacks: Perturbation: 0. The saved holder exists only in the harness: in production every publish takes _ctx_of(self) in the same synchronous stretch, 0 of 199 publishes went through a superseded context and 0 of 6 interleaved writes were lost; my detector's positive control reads 1. The model seeing new parameters is how _publish_params is meant to work, and tanks and defrost_derate are collaborators, not views. What remains is a method that would be unsafe if a caller held a context across an await, and a docstring wider than the truth: hygiene, no effect in a house.
- Reachable: No: latent only, no production caller holds a context and publishes through it.
- Class: N-order-coupling (closest; no live instance)
- seam_rule: Partly: run, it gives the two rebinding methods and two callers, not the _ctx_of(self).publish calls.
