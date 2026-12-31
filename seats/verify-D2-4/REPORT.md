# verify-D2-4

Baseline 9b111749. My harnesses: `v_cop.py` (01), `v_tank.py` (02, 05, 75, 76, 78), `v_swap.py` (03, 74), `v_draw.py` (04, 79), `v_sysid.py` (71, 72), `v_apert.py` (73, 77); each header says how to run it, `run_all.sh` runs all. My runs: load1 0.69-1.84, thread_factor 1.00-1.08; no number is a timing. All 14 finder numbers reproduced and moved under their perturbation.

Pairs that are one fault: 03 and 74; 05 and the first half of 78.

## D2-s4-01: verify, severity high

- number: cop_scale 1.600 at gain 0.98 and 0.500 at gain 1.05, true 1.0
- metric: cop_scale after 21 days of 30 min cycles at a constant ask-to-meter gain, true scale 1.0, by the share lam of the scale the draw answers
- method: V1: finder's harness and its perturbation re-run as the header says; V2: v_cop.py, uniform asks, a draw that answers the scale by share lam, 12 arms through ThermalLearning._learn_cop.
- reproduced (V1): 23.26 (gain 0.98: 1.600); perturbed 0.00; heat-led null 1.00; thread_factor 1.057, load1 7.32
- independent (V2): 1.600 at gain 0.98, 0.500 at 1.05, on compressor-frequency control too (plan_writes_power True)
- attacks: Contention: seeded arithmetic, no timing. Null: gain 1.0 stays at 1.000; perturbation --gain1 gives 0.00. Leave-one-out: the finder's five gains run 4.46..23.26 with mean 11.67, and 8.78 without the largest. Partial answer: lam 0.5 gives 1.108 for a reading of 1.053 and lam 0.9 gives 1.059, so the error is about 1/lam times the reading's and only a draw close to purely power-led runs to the clamp; a heat-led set-point pump (lam 1) is right. Gain 0.99 passes 25% error after 15.4 days, 0.98 after 7.6. Zero-mean 5% meter noise alone walks lam 0 to 1.051 in 21 days. What the house does wrong: the plan takes 1.6 times (or half) the heat per kWh it gets, on every solve. How often: every such install with a residual gain of about 1% or more. What stops it: a heat meter, or a draw that answers the scale; ScaleProbe is not reached because the evidence reads follows. Narrowing for the judge: the population is frequency- or power-commanded pumps with a power meter and no heat meter; the effect on comfort and cost was not simulated, nor whether the house-loss learner offsets part of it.
- reachable (V3): yes: compressor-frequency control plus a power entity and no heat meter is a configurable install; the fold is ordinary coordinator code. The plant's response is modelled, not measured on a device.
- class: N-confounded-learner
- seam_rule enumerates: yes: lists both ask_evidence readers and the one cop_evidence fold

## D2-s4-02: verify, severity medium

- number: mean 4.47 times the true rate at a 0.5 C step (1.28..10.22); 6.45 at 1 C
- metric: learned / true standby rate over days 20-40 of a pure decay, and the extra tank loss booked, kWh/day for 300 L
- method: V1: finder's harness and its perturbation re-run as the header says; V2: v_tank.py, StandbyCooling.async_learn driven directly, rates 0.15 and 0.3, sensor rounding and truncating, 15/30/60 min; fold_buffer_cooling the same way.
- reproduced (V1): 3.36 at 0.5 C, 5.61 at 1 C; perturbed 0.98 and 0.74; thread_factor 1.061, load1 6.71
- independent (V2): 4.47 at 0.5 C, 6.45 at 1 C; buffer sibling up to 4.94
- attacks: Null: continuous reading 1.00 in every cell. Leave-one-out: 3.95 without the largest cell. Mechanism check: folding flat intervals as zero gives 0.98 in the finder's harness. Mean extra loss booked is 5.6 kWh/day at 0.5 C, up to 11.6. At a 0.1 C step the mean is 1.09, so only coarse probes suffer. The refusal above 3 C/h bounds the kept samples but does not remove the bias. Sibling: the buffer fold reads 4.94 and 2.49 at 30 and 60 min with a 0.5 C step, and 1.00 at 15 min, where every jump is over the bound. What the house does wrong: the plan books tank loss several times too high and, by the code (not measured), learned draws too low. How often: continuously, on any tank probe with a 0.5 or 1 C step. What stops it: nothing but the 3 C/h clamp.
- reachable (V3): yes: called every cycle on an isolated tank probe; default interval 30 min; probes with 0.5 or 1 C resolution are a sensor property, not a stub's
- class: new (nearest N-confounded-learner: the reading's step is absorbed into the rate)
- seam_rule enumerates: yes: it lists both folds (dhw_learning.py:375, fabric_learning.py:234) among constant lines

## D2-s4-03: verify, severity medium

- number: emitter scale kept on 4 of 4 swaps of a sensor it reads (indoor, outdoor, buffer, valve outlet), and on the thermal power meter
- metric: learned corrections still published after the real async_load with one sensor key re-pointed
- method: V1: finder's harness and its perturbation re-run as the header says; V2: v_swap.py, an emitter taught 1.503 on my own plant (true 1.5), payload reloaded through ThermalLearning.async_load.
- reproduced (V1): 2.042 kept; perturbed 1.0; honest probe 1.003; thread_factor 1.0, load1 7.06
- independent (V2): 1.503 kept on 4 of 4
- attacks: Same fault as D2-s4-74, which lists more keys. Null: unchanged config keeps all six learners. A swap to a probe that reads the same truth harms nothing; harm needs the old probe to have been wrong, which is a usual reason to swap. It heals partly: the finder's re-run gives 1.278 at 30 days, 1.158 at 60, 1.054 at 180 on the true probe, against a configured half-life of 365 days. The house, gains, COP and curve learners are voided on the same swap, so this is an omission and no rule. No comment in the table explains it. What the house does wrong: books emitter output about double after a repair, for weeks. How often: once per sensor swap. What stops it: new windows, slowly, or a learner reset.
- reachable (V3): yes: re-pointing a sensor in the options reloads the entry and runs async_load; the harness replaces only the store read
- class: P2
- seam_rule enumerates: partly: it lists the readers, and the readers must still be matched to the table by hand; it misses the thermal power, flow and wood readers

## D2-s4-04: verify, severity medium

- number: solve top 0.235 to 0.44 of the true top, in 20 of 20 seeds, for loads within 20% above the running level
- metric: solve_band().max_kw / true top after 12 ceiling-written experiment intervals held at the house's load, by level and spread, and the cold ceiling-written intervals until it is lifted
- method: V1: finder's harness and its perturbation re-run as the header says; V2: v_draw.py, load level 1.0-2.0 kW, spread 0-100%, 20 seeds, on draw_range.fold and solve_band.
- reproduced (V1): 0.239, 6 of 24 cells; perturbed 1.0; thread_factor 1.0, load1 7.06
- independent (V2): 0.235 at level 1.0 with 20% spread, 0.240 at level 1.2
- attacks: Wider than claimed: a RIGHT configured minimum (1.0) also narrows, to 0.235, once the load sits 0-20% over it, because the test stops at 1.15 times the floor. Not only a mis-set minimum. Narrower: a load spread of 100% leaves it narrowed in 4 to 7 of 20 seeds. Null: draws exactly at a right minimum narrow nothing; the finder's uncensored arm gives 1.0. What stops it: two ordinary ceiling-written intervals drawing over 1.15 times the median clear the store (lifted after 2 in every arm but level 2.0 with 100% spread, where at least one of 20 seeds did not lift in 200), else the 45 day lapse. ceiling_contradicted's docstring states this blind spot, so it is a known limit, which counts against the severity but does not remove the wrong top. How often: only after a user-armed experiment of 12 intervals in mild weather (up to 10 C). What the house does wrong: plans a 5 kW pump as 1.2 kW until cold clears it. Whether a plan so narrowed still writes the ceiling was not simulated.
- reachable (V3): yes, conditionally: flow-setpoint install with a power meter and the identification experiment armed by the user
- class: new (nearest N-confounded-learner: the load is learned as the pump's top)
- seam_rule enumerates: yes: the censoring test, the store's writer and all readers of the learned top

## D2-s4-05: refute, severity none

- number: 0 non-finite rates published through the store boundary, of 5 poisoned payloads
- metric: non-finite standby rate after store._sanitize, the scrub QuarantiningStore.async_load applies, then StandbyCooling.load
- method: V1: finder's harness and its perturbation re-run as the header says; V2: v_tank.py section 05: each payload loaded directly and through the production scrub; and hostile readings through async_learn.
- reproduced (V1): 1 of 28 checks (nan); perturbed 0; thread_factor 1.0, load1 7.13
- independent (V2): 0 of 5 through the scrub; nan on the direct call
- attacks: The finder calls StandbyCooling.load with a dict no store returns. In production the profile comes through QuarantiningStore.async_load, whose _scrubbed turns nan, 'nan', inf, 'inf' and 1e300 into None, and load then keeps the configured 0.3. So the claim's own path, a corrupt or hand-edited store, does not publish it. No organic writer: 0 of 4 hostile readings leave a non-finite rate. Direct call does give nan, so the missing guard is real and is defence in depth only. The scrub was called as a function here, on the code path read in store.py, and not through a disk file. Same fault as the first half of D2-s4-78.
- reachable (V3): no: the store boundary scrubs it before load
- class: P1
- seam_rule enumerates: yes: it lists the clips, though most of them are not store loads

## D2-s4-71: weaken, severity low

- number: error of the predicted holding electricity falls from -16.7% to -9.7% on adoption (COP told 20% high); -1.6% if adopted whole
- metric: ((UA*21-g)/model COP) / true holding electricity - 1 at 0 C, before and after the blended adoption, on a fit fed heat at a COP wrong by b
- method: V1: finder's harness and its perturbation re-run as the header says; V2: v_sysid.py, own series (4/8/12 intervals, UA 0.22), COP error 0.8 to 1.2 in 7 steps, identify_slab then adoption_decision.
- reproduced (V1): 17.21% admitted at weight 0.57; -17.20% at 0.40; perturbed 0.00; thread_factor 1.0, load1 7.69
- independent (V2): UA +16.9% admitted at weight 0.48; electricity error -16.7% before, -9.7% after
- attacks: Reproduced: the UA is about 17% wrong and admitted, and the field's comment names an unmeasured-COP axis the code lacks. But the harm runs the other way: the plan divides by the same wrong COP, so the biased UA cancels it and adoption lowers the electricity error in all six biased cells (+25.0 to +19.0%, +11.1 to +7.2%, -9.1 to -5.2%). A true UA with a wrong COP predicts worse. The remaining harm is a later COP correction that leaves the UA behind until the house learner moves. The fix as proposed would shut the feature: 1.96 times the 0.156 log shift of a 20% axis is 0.31, against the bar of 0.095, so no unmetered install could adopt. The finder's perturbation takes the error out of the input and not out of the code, so it shows sensitivity only. Null: b = 1 gives 0.000.
- reachable (V3): yes: an unmetered install that arms the experiment; the power fed is electricity times the modelled COP
- class: N-confounded-learner
- seam_rule enumerates: no: the seam_rule is the path of the finder's harness, which enumerates nothing

## D2-s4-72: refute, severity none

- number: median ratio 1.017 (0.942..1.025) without added noise and 0.995 (0.945..1.036) with 0.02 K, of 16 pairs
- metric: ua_noise_halfwidth of a whole identify_slab fit with one 0.01 K blip over the same fit without it, 0.1 C sensor
- method: V1: finder's harness and its perturbation re-run as the header says; V2: v_sysid.py, 8 seeds at 0 and 0.02 K noise, blip at a random reading.
- reproduced (V1): 0.0098; perturbed 0.2962; thread_factor 1.0, load1 7.69
- independent (V2): 1.017 and 0.995 (medians)
- attacks: The function-level collapse reproduces (0.0098) when _reading_noise_attenuation is handed an error vector smaller than the quantisation. In a fit it takes the larger of the residual variance and d^2/12, and the residual of a 0.1 C series already holds that quantisation, so the residual term decides and the blip moves nothing: about 0.031 log units either way. Admissions: 0 of 8 with and without in both noise groups, weight change 0.000 in all 16 pairs. The finder's own whole-fit arms agree: noise half-width 27.92% clean and 26.06% with the blip. Limit: none of my fits was admitted, so an admission flip was not available to observe; the half-width ratio is the evidence.
- reachable (V3): the function is reached on every slab fit, the claimed collapse is not
- class: new (nearest N-inverted-aggregate: a minimum used as the step)
- seam_rule enumerates: no: the seam_rule is the path of the finder's harness, which enumerates nothing

## D2-s4-73: weaken, severity low

- number: scale 0.550 at day 3, 0.805 at day 10, 0.932 at day 20 under -1.0 kW; 0.875, 0.945, 0.984 under -0.3 kW; true 1.0
- metric: solar_aperture scale by day, true aperture 1, constant surplus, daily bell sun, published scale fed back into the replay, against the same run with the means seeded on the first sample
- method: V1: finder's harness and its perturbation re-run as the header says; V2: v_apert.py, coordinator-built learner, five surpluses, seeded-means arm as the isolating control.
- reproduced (V1): -42.62% clean, -48.05% white; perturbed 0.00; thread_factor 1.0, load1 7.32
- independent (V2): -45.0% at day 3 under -1.0 kW, -12.5% under -0.3 kW
- attacks: Mechanism confirmed and isolated: seeding mx and my on the first sample gives 1.000 on every day at every surplus, and zero surplus gives 1.000. The error scales with the surplus: 4% at -0.1 kW, 12% at -0.3, 45% at -1.0. A 1 kW constant error is large for a house whose loss learner runs beside this one. It heals: within 7% at 20 days and 1% at 40, so it is a warm-up error and not a standing bias. The finder's perturbation raises the sample minimum, which delays the wrong step and leaves n120 at 0.784; it moves the headline number without touching the cause. What stops it: the learner is OFF by default (SOLAR_APERTURE_LEARNING_ENABLED False), and the fold's own feedback. What the house does wrong: under-books sun for the first two or three sunny weeks after opting in. With 0.02 K noise the two arms differ by about 0.13 at day 5 and 0.00 at day 40.
- reachable (V3): yes, but opt-in: default off, and it needs a solar radiation reading over 150 W/m2
- class: new (nearest N-confounded-learner; the cause is the zero start of the running means)
- seam_rule enumerates: no: the seam_rule is the path of the finder's harness, which enumerates nothing

## D2-s4-74: verify, severity medium

- number: 14 of 24 learner-by-sensor pairs keep the correction learned from the replaced sensor
- metric: pairs (learner, sensor key it reads) whose correction is still in force after the real async_load with that key re-pointed
- method: V1: finder's harness and its perturbation re-run as the header says; V2: v_swap.py, 12 keys, 6 learners, through ThermalLearning.async_load rather than without_swapped on a hand-made dict.
- reproduced (V1): swapped_count 0 for return, flow, power, thermal power and solar; perturbed 6; thread_factor 1.0, load1 7.32
- independent (V2): 14 of 24 pairs
- attacks: Holds the fault of D2-s4-03 and adds return, flow, power, thermal power and solar keys. Null: unchanged config keeps all six; the supply key voids all three of its own. Not all of the list weighs the same: cop_scale forgets half in 23 samples, so a swapped flow or power meter is corrected within a day or two of running; the emitter's half-life is 365 days, and that is what earns medium. accuracy, dhw_accuracy and comfort are weaker members: the first two score past predictions, and comfort learns from set-point overrides, so keeping them is defensible; I did not measure harm from them. The solar row matters only where that opt-in learner is on. The finder's evidence rests on a hand-made payload with some shapes the store does not write; mine used the learner's own payload. The pair list is my reading of what each learner reads.
- reachable (V3): yes: an options edit reloads the entry through async_load
- class: P2
- seam_rule enumerates: no: the seam_rule is the path of the finder's harness, which enumerates nothing

## D2-s4-75: weaken, severity low

- number: 8 of 224 usage observations lost in 56 days with 8 departures; the largest hourly profile change is 2.9% of the peak hour
- metric: deferred usage observations dropped at an away departure over all learned, and the profile difference against a run that replays them
- method: V1: finder's harness and its perturbation re-run as the header says; V2: v_tank.py section 75, eight weeks at 30 min with a weekly departure placed just after a morning charge, against a replaying variant.
- reproduced (V1): 0 replayed of 1 pending; perturbed 2; thread_factor 1.0, load1 7.32
- independent (V2): 8 of 224 (3.6%), profile change 2.9%
- attacks: The drop is real: advance empties pending and the occupied return leaves before the loop. It costs one observation per departure that falls in a settle window, and I placed every departure there, so 3.6% is close to a worst case. What the house does wrong: the learned morning hour ends up to 2.9% of the peak off. How often: only when an away period or an external-heat interval begins within the settle window after a charge. What stops it: every other day teaches the same hour. The released draw falls do go through _learn_released on the same path, so usage is the forgotten sibling. The finder's perturbation unfreezes the closing interval, an input change.
- reachable (V3): yes: a departure while a charge settles
- class: P2 (the held falls are released at that return, the deferred usage is not)
- seam_rule enumerates: no: the seam_rule is the path of the finder's harness, which enumerates nothing

## D2-s4-76: refute, severity none

- number: 0.0000 kWh difference over 8 placements of a real departure mark
- metric: kWh booked with since = the closing interval's start minus kWh booked with since = the held fall's own opening, with marks answered by production's drift.departed
- method: V1: finder's harness and its perturbation re-run as the header says; V2: v_tank.py section 76, one draw-then-charge episode, a departure mark placed in each interval in turn and none.
- reproduced (V1): 0.3367 kWh with the finder's predicate; perturbed 0.0; thread_factor 1.0, load1 7.32
- independent (V2): 0.0000 kWh; 0.6458 kWh on the back-dated control
- attacks: The finder's freeze is a predicate that reports frozen for an old since at closing time and was clear when the fall was held. Production cannot give that: the fall's own interval is asked first, with its own since (async_learn_dynamics, occupied), and a frozen interval is never held, because readable is false and step then holds nothing. A later mark is caught in its own interval, which releases the falls as cleared. since reaches only marks through drift.departed, and those are stamped as they happen. Control: a mark written 95 min late does open a gap of 0.6458 kWh, so the harness can see the fault when it exists. The argument passed is indeed the closing start, which is redundant and not harmful. Limit: one episode shape; I did not search for a writer that back-dates a mark beyond the code read.
- reachable (V3): no: needs a freeze that appears for a past interval after that interval was read clear
- class: P2 if it were reachable
- seam_rule enumerates: no: the seam_rule is the path of the finder's harness, which enumerates nothing

## D2-s4-77: refute, severity none

- number: the replay reads 3.0 kW, the power entity's figure, and not the commanded 2.0, on the estimate install as on the metered one
- metric: kW in the FabricInterval the house replay is given, by power source, against the basis name reported
- method: V1: finder's harness and its perturbation re-run as the header says; V2: v_apert.py section 77, ThermalLearning._space_interval with the sensor at 3.0 and the plan at 2.0.
- reproduced (V1): metered; perturbed commanded; emitter flag 1 to 0; thread_factor 1.0, load1 7.32
- independent (V2): 3.0 kW replayed on both
- attacks: The label reproduces: metered with source estimate. But the basis names what the replay reads, as the comment at HEAT_LOSS_BASES says: the commanded draw or the metered one. The replay reads the entity on both installs, so commanded, the finder's corrected value, would be the false name, and flipping it would void learned evidence for a change that did not happen. #4671's guard answers another question, whether a COP may be called measured, and it holds here (cop_estimated True). The emitter half: metered only admits an old record without pump_off_confirmed; I found no wrong figure from it and did not measure one. No consequence is stated in the finding. An estimate can be a poor draw reading; that would be a finding on the replay's input, with its own number.
- reachable (V3): the path is reached; the claimed misclassification is not one
- class: P2 as claimed; none as measured
- seam_rule enumerates: no: the seam_rule is the path of the finder's harness, which enumerates nothing

## D2-s4-78: weaken, severity none

- number: 0 non-finite values through the store boundary, of 8 poisoned comfort fields and 5 standby payloads
- metric: non-finite learned_weight, evidence or rate after store._sanitize and the loader
- method: V1: finder's harness and its perturbation re-run as the header says; V2: v_tank.py sections 05 and 78, a populated comfort record poisoned field by field, loaded directly and through the scrub.
- reproduced (V1): 3 violations; perturbed 0; thread_factor 1.0, load1 7.69
- independent (V2): 0 through the boundary; 3 of 8 comfort fields and the nan standby payloads on direct calls
- attacks: The missing guards are real: loaded directly, comfort's learned_weight nan and evidence nan and inf stay non-finite, and so does the standby rate. The finding says itself that the store guards the disk and calls this defence in depth; the number agrees. The snapshot path takes in-memory dicts unscrubbed, but a non-finite value must first be in memory, and hostile tank readings gave 0 of 4; I did not hunt for such a writer in comfort's update path. No household meets this, so it is hygiene and not a bug. The standby half is D2-s4-05.
- reachable (V3): not from disk; only from an in-memory snapshot already holding a non-finite value, for which no writer was found
- class: P1
- seam_rule enumerates: no: the seam_rule is the path of the finder's harness, which enumerates nothing

## D2-s4-79: verify, severity medium

- number: 297 to 308 run intervals blocked after the lift at a 50% share of floor asks, against 0 to 8 with the floor in force
- metric: run intervals after the learned floor lifts until ask_evidence reads follows, production vs _run_asked bounded by floor_in_force_kw, the floor lifted by production's own fold
- method: V1: finder's harness and its perturbation re-run as the header says; V2: v_draw.py section 79, true floor 1.6 against 0.8 configured, floor-ask shares 100/50/25/15%, 5 seeds each.
- reproduced (V1): blocked at 276 = 1, follows at 336; perturbed 0; thread_factor 1.0, load1 7.32
- independent (V2): 297-308 intervals at a 50% share; 400 and not released when asks stay under the floor
- attacks: Holds with the floor raised by draw_range.fold and not set by hand: 320 at 100% (48 with the fix, which is the sample minimum), 297-308 at 50%, 271-298 at 25%, 242-277 at 15% where it lifted at all (3 of 5 seeds). At 30 min that is about 6 days of running. Worse than claimed where the plan goes on asking under the floor (30% of asks): still blocked after 400 runs in 3 of 3 seeds, 0 to 12 with the fix; so the block can be standing, not only a slow turnover. Null: a right minimum lifts nothing. What the house does wrong: cop_scale is frozen at its last value, so an efficiency change goes unlearned; no wrong value is learned, which is why it is not higher. How often: installs whose configured minimum is well under the real one, with a power meter and no heat meter. What stops it: the 336-sample window, where the plan is clamped to the floor.
- reachable (V3): yes: a mis-set minimum on a heat-led pump; the pump's floor behaviour is modelled
- class: P2 (floor_in_force_kw at the siblings, config[0] here; N-staleness is about sensor age limits and does not fit)
- seam_rule enumerates: no: the seam_rule is the path of the finder's harness, which enumerates nothing
