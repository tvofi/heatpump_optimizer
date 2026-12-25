Part 3 of R12-CLASS-CLOSE-PRODUCT: the carries that need neither `coordinator.py` nor a file batch D2 changes. It is **stacked** on batch D1 at `32ae616ba0b6417f140332b352d3b14cf1afbd12`; this part's own change is the diff against that commit. It was built on D1's earlier tip `2a8916addd914e0c37f925dba6213fc30d3e0ad0`, and D1's one commit since, the merge of v11.1.1, is merged in. It closes no issue.

What was wrong, and is now right:

- **A clock set back taught a wrong heat output** (`heat_energy.py`). The open meter span kept its energy and lost an hour of its length: 8.0 kWh over 1.0 h on a 4 kW pump, and the cycle booked -1.5 kWh. The span is now refused and the next one opens on the new clock.
- **A disinfection stamped ahead of the clock held off the next one** (`legionella.py`). A completion stamped 400 days ahead read "0 hours ago" every day until the clock caught up. The stamp is now brought back to now, once, as the store's load already does, so the cycle falls due one interval later.
- **A pump mode read ahead of the clock was trusted past its limit** (`pump_signals.py`). A negative age is unknowable and now counts as expired.
- **D15-F4** (`store.py`): the stored duty ledger declares the `idle` step it writes.
- **A learner replay broken by Home Assistant's stop logged a warning** (`log_latch.py`). It is no fault, by the mark the solve already reads.
- **The what-if preview took any wood price** (`services.py`, `currency.py`): infinity, not-a-number and negatives are refused.
- **The learned internal gains climbed to their ceiling** (`fabric_learning.py`). The hours the learner never samples in the dark followed the mean of the unclipped fits, while the sampled hours hold clipped ones. The gap was added again at every step. The mean is now taken of what the hours hold.
- Two test pins, no code: the away return is read on the home's clock, and the two non-finite guards of D3-s1-01.

**Plan deviation.** The roster starts this group after every group in its `after` list. This part starts before them, by the orchestrator's decision.

A set-back shorter than one cycle leaves the instants in order and cannot be seen from them; it is not repaired. The refused span reuses the reason `span_too_long`, because a new one needs card strings in files batch D2 holds; the text fits loosely.

Alternatives and why each lost:

- Span: clamping its length to the cadence would still mix two clocks and book a guess. A function beside the meter that resets it from outside read -4.01 on the architecture score; each object now drops its own state.
- Disinfection: keeping a pending attempt's distance to the completion before it would be a second rule. Both stamps become now, exactly as a restart's load bounds them.
- Disinfection: answering "unknown" makes the planner read "never due", which is worse than today.
- Stop: silencing the two replays where they are called needs `coordinator.py`. `async_call_held` has no other caller.

Rules and constants added, each with its reason and what happens without it:

- A read before the last one ends what was measured across it (`CounterDelta`, `ModeDwell`, `HeatEnergyMeter`): two clocks give no length. Without it a wrong heat output is taught.
- A disinfection stamp is never ahead of now (`LegionellaGuard.async_observe`): the rule of the store's load, applied while running. Without it no cycle falls due until the clock passes the stamp.
- A mode age below zero is not an age (`pump_signals.read`). Without it an old mode acts for longer than its limit.
- `MAX_MONEY_SCALE`, the largest currency scale: the schema has no home to ask, and the options page allows 10000 times the home's own scale. Without it the bound would refuse prices that page accepts.
- The gains' level is the mean of the held, clipped values (`fold_joint_heat_loss_and_gains`). It replaces a clip and adds no rule.
- No other threshold, limit or constant is added.

## Head

`1e6d9668313d879fd46db3d9a060b4330e5cf520`, measured 2026-12-25. It is `00860f72ce2766211946d958702801c39c95c04e` plus one commit that adds three checks to `tests/features_model.py` and changes no other file, so no production code moved. At this head `tests/features_model.py` and `tests/entities.py` exit 0; `tests/structure.py` and `tests/class_ratchet.py` passed on the same tree before the commit. The measurements below this paragraph that name `00860f72ce` or earlier were taken there.

`00860f72ce` holds the code of v11.1.1 (`95d258172f`) and merges cleanly with main `381da76e7e`, which adds the release stamp alone.

The scope is `python3 tests/closure.py select --diff 2a8916addd914e0c37f925dba6213fc30d3e0ad0`: `MODE: SCOPED`, 38 scripts. After the merge, at `7dc7e96e73`, these ran again and exit 0: `tests/structure.py`, `tests/features_plan.py`, `tests/class_ratchet.py`, `tests/features_model.py`, `tests/features.py`, `tests/features_inputs.py`, `tests/features_surface.py`, `tests/features_dhw.py`, `tests/features_cycle.py`, `tests/typing_ruler.py`, `tests/features_actuation.py`, `tests/guard_pins.py`, `tests/finite_boundary.py`, `tests/harness_headers.py`, `tests/manual_plan.py`, `tests/entities.py`, `tests/cycle_lane.py`, `tests/config_flow_steps.py`, `tests/doc_claims.py` and the mutation table. The head adds the recorded closures to it and no other file. The rest of the scope ran before the merge, at `018ea1ac1c`, and exits 0 but for `tests/stress.py`, answered below. "The base" in the measurements is D1's earlier tip, except where the merge is named.

## Mutation proof

Failing test first, on the unfixed tree:

```
span closed on two clocks           (1.0 h, 8.0 kWh) on a 4 kW pump; cycle -1.5 kWh; heat step (2.0, -0.5)
completion stamped 400 days ahead   hours_since 0.0 .. 0.0 over 8 days, due in 168.0
mode age -1 min                     last_good
closed row planned idle             ('idle', ['log/0/planned'])
replay under the stop's mark        House learning simulation failed: process worker exited rc=None: write to closed file
unsampled hours of the gains        0.9 kW where the fold solved 0.4476
wood price                          accepted ['inf', '-inf', 'nan', -0.01, 50000001, 1000000000000.0]
```

The fix's own revert, each run on its own section, the tool's lines cut after the verdict:

```
PROOF custom_components/heatpump_optimizer/store.py:784 LINE_REVERT: killed
PROOF custom_components/heatpump_optimizer/pump_signals.py:569 LINE_REVERT: killed
PROOF log_latch-fix-reverted: killed
PROOF services-fix-reverted: killed
PROOF heat_energy-meter-setback-reverted: killed
PROOF heat_energy-counter-setback-reverted: killed
PROOF legionella-fix-reverted: killed
```

The last five draw no usable `LINE_REVERT`, so the fix was reverted by a mutant spec. The sections have since moved to the seam files the freeze names; the kills were taken again there. In `fabric_learning.py` 5 of 5 hand mutants are killed: the unclipped mean, the raw level, the unweighted level, the raw target, and unsampled hours held still.

One mutant survives as equivalent: `heat_energy.py:744 LINE_REVERT` zeroes fields that the next line but one zeroes again.

**One older check changes its scenario, not its bound.** #4668 holds the learned gains within 0.08 kW of 0.30 under reading noise. Its clock never sampled hour 0, and the defect held that hour at 0.0004, which pulled the mean under the bound: 0.3658 before this change, 0.3816 after, with the sampled hours at 0.3817 both times. It now samples every hour and keeps the 0.08, and passes with and without this change. A second check asks that a never-sampled hour sits within 0.01 kW of the sampled hours' mean; it is red on the base.

## Null control

- No set-back, and the autumn clock change in Stockholm: the meter's rows are identical before and after.
- A disinfection stamped in the past: the same hours, and no extra save. With both stamps ahead, the countdown restarts once and the cycle is due one interval later.
- Mode ages 0 and the limit still use the last good mode; the limit plus one minute is expired, as before.
- Duties `dhw`, `space`, `both` and none were inside the declaration and are; an undeclared duty stays outside.
- Without the stop's mark the same failure warns once over two replays.
- With gains learning off, scale and profile are bit-identical at one and two zones. Where no hour is clipped, a noise-free run is bit-identical too.
- Wood prices 0, 900, 10000 and the options page's largest in any currency are still taken.

## Figures

- Plans: `tests/generality_matrix.py` at both ends, each result of `HeatPumpOptimizer.optimize` hashed over its 45 plain fields without the timings: 73 of 73 solves bit-identical, before the merge and again on it against D1's new tip. A changed solver would differ in the hash.
- Matrix coverage: `PYTHONPATH=tests/hastub python3 tests/generality_matrix.py` reads rows=73 passed=73, levels=236/236, pairs=27477/27477 at both ends.
- Goldens: `python3 tests/env_drift.py 2a8916addd914e0c37f925dba6213fc30d3e0ad0` prints `NO UNCLAIMED DRIFT: 5 scenario(s) checked`. No claim file is touched.
- Gains, day 60, one-day room error, the audit's own harness: evening shape 0.187 to 0.042 K, 18 of 18 cells better; constant gains 0.014 to 0.010 K on average, with 3 of 36 cells worse, the worst by 0.012 K, inside the null's 0.009 to 0.012.

Gains in a plant of my own that shares no code with the learner: hourly, 3 seeds, room error in K one day ahead at day 60, before and after. s and w are a summer and a winter start.

| row | one zone | seed spread | two zones | seed spread |
|---|---|---|---|---|
| flat 0.2 kW, s | .029 > .029 | .024 | .017 > .017 | .019 |
| flat 0.2 kW, w | .018 > .018 | .016 | .027 > .027 | .011 |
| daily shape, s | .169 > .134 | .054 | .164 > .164 | .040 |
| daily shape, w | .173 > .086 | .052 | .096 > .096 | .009 |
| none, s | .036 > .038 | .054 | .021 > .021 | .014 |
| none, w | .035 > .038 | .005 | .073 > .073 | .011 |
| at the ceiling, s | .024 > .024 | .028 | .033 > .033 | .043 |
| at the ceiling, w | .016 > .010 | .006 | .135 > .135 | .011 |
| mass 0.7, s | .051 > .036 | .033 | .121 > .119 | .030 |
| mass 0.7, w | .139 > .035 | .006 | .090 > .078 | .007 |
| mass 1.4, s | .225 > .223 | .048 | .190 > .190 | .041 |
| mass 1.4, w | .174 > .155 | .038 | .099 > .099 | .009 |
| loss 0.8, s | .159 > .124 | .054 | .164 > .164 | .041 |
| loss 0.8, w | .173 > .082 | .054 | .096 > .096 | .009 |
| loss 1.25, s | .179 > .142 | .054 | .163 > .163 | .039 |
| loss 1.25, w | .173 > .091 | .050 | .095 > .095 | .008 |

No row is worse beyond the seed spread. Read with care: a house with no gains at all reads 0.002 to 0.003 K worse at one zone, inside the spread, and the learned loss of the one-zone rows with a daily shape is up to 0.006 further off, relative, in the same direction in most of them.

**Zone groups.** A plant of its own (not the script behind the table above): three groups, unequal masses 5/3/2 kWh/K, losses, heat and gains by area, chain adjacency, 5-minute steps, hourly readings with 0.02 K noise, a thermostat driving the pump. The product's fold and learned-model replay are driven as the coordinator drives them. `s` is a mild season (mean outdoor 8 degC), `w` a cold one (-2 degC). Room error in K one day ahead at day 60, 3 seeds, base `32ae616ba0` to head; the spread is the seed range at base/head.

| true house | s | spread | w | spread |
|---|---|---|---|---|
| flat 0.2 kW | .010 > .010 | .013/.013 | .008 > .008 | .009/.009 |
| daily shape | .199 > .064 | .049/.022 | .226 > .062 | .025/.018 |
| no gains | .012 > .012 | .018/.022 | .008 > .008 | .012/.015 |
| at the ceiling | .008 > .007 | .018/.017 | .010 > .010 | .017/.019 |
| mass 0.7 | .208 > .046 | .041/.019 | .214 > .045 | .022/.007 |
| mass 1.4 | .105 > .082 | .017/.024 | .093 > .078 | .021/.022 |
| loss 0.8 | .198 > .060 | .043/.027 | .225 > .060 | .025/.019 |
| loss 1.25 | .200 > .066 | .048/.021 | .225 > .065 | .024/.017 |

No sub-case is worse.

The owner's one number on the same house: bill plus comfort (comfort weighted as the reviewer's bill script in the round-1 verdict weighs it), end heat priced at the mean price over COP, the product's solver replanning every 3 h over two cold days, base and head learned scale and gains; lower is better. The null is the base profile moved by 0.001 kW.

- 16 sub-cases, 3 seeds each, plus 9 more seeds for mass 0.7 and loss 1.25 in both seasons (84 runs): head minus base +1.8 (standard error 1.8); null minus base -2.0 (standard error 2.0).
- Those four with 12 seeds, head minus base against null minus base: mass 0.7 s +12.7 (sd 18.2) against +4.8 (sd 23.6); mass 0.7 w +4.2 (sd 12.9) against -5.5 (sd 19.3); loss 1.25 s +0.3 (sd 22.1) against -4.8 (sd 23.5); loss 1.25 w +5.0 (sd 19.1) against +1.4 (sd 12.4).
- Read: the score is noisy (a 0.001 kW change moves one run by tens), and no sub-case leaves the null's spread. The largest mean rise, mass 0.7 s, is 2.4 of its own standard errors above zero and below the null's sd; this score does not settle it, while room error there falls from 0.23 to 0.05 K.

### Combination matrix

None of these changes edits the solver, a set-point or a write rule. The learned gains reach the plan as the model's input on installs with gains learning on; the others act only after a set-back, at a stop, or on a refused input. The rows below are the axes each change reaches.

| change | installs it reaches | behaviour on them | elsewhere |
|---|---|---|---|
| meter span | a heat counter, with or without an electric counter, with or without a mode entity | refused after a set-back | no counter: no span, unchanged |
| disinfection stamp | hot-water tank or combi store with the cycle on, with or without a tank probe, attempt pending or not | due one interval after the set-back | cycle off: `due_in_hours` answers nothing, unchanged |
| pump mode age | a mode entity that went unreadable | full capability after a set-back, as after the limit | no mode entity: unchanged |
| learned gains, one zone | internal-gains learning on | the rows under Figures | learning off: bit-identical |
| learned gains, two zones | internal-gains learning on | the rows under Figures | learning off: bit-identical |
| learned gains, zone groups | internal-gains learning on | the zone-group table under Figures | learning off: bit-identical (the changed fold is not called) |
| idle step | the pump arbiter in any mode | one debug line less per load | no arbiter record: unchanged |
| replay at the stop | every install that learns | one warning less at a stop | unchanged |
| wood price | a preview that sends the field | refused outside the page's range | unchanged |

Every row has its check in the sections this change adds. For the three gains rows they are three checks in `tests/features_model.py`, one per layout (one zone, two zones, three zone groups): a never-sampled hour of the gains sits within 0.01 kW of the sampled hours' mean. All three fail with the fold at `32ae616ba0` (gaps -0.38, -0.03 and -0.38 kW) and pass at the head.

## Architecture score

`python3 tools/audit/archscore/score.py --diff 32ae616ba0b6417f140332b352d3b14cf1afbd12 HEAD` prints `Architecture score: dS -0.0006 WORSENS (inadmissible: coord_footprint 2482->2483)`. The one is the `if not worker_stopping(...)` in `log_latch.async_call_held`, counted because its owner argument is the coordinator. Payments considered:

- Passing the condition to `log_held` in place of the branch: it would clear the latch, so a failed replay would read as recovered.
- Dropping the explicit `return None` beside it: moves the number and improves nothing.
- The check in the two callers: `coordinator.py`, twice.

The reviewer judges whether one statement is owed here; without it the rest reads `NULL`.

No budget is raised. `class_excess_loc` falls from 15597 to 15594 and is recorded.

## Unpinned sites

This change's own sites are pinned to the script that kills them, and three survivor rows are retired. `python3 tests/mutation_table.py --scripts ""` passes: 468 unpinned sites against main's 474. The two D3-s1-01 guards are pinned through the tool's own pin path with the site named by hand, since their lines are not in this diff.

## Red checks

- `tests/stress.py`: one check, a scenario over its own recorded cost, on this box alone. The stack base fails the same three scenarios here: winter/tariff+cycle at a median 250.8x its reference against this head's 264.2x, budget 207.3x; winter/tariff+pv+cycle 264.1x against 267.3x, budget 212.0x; and light_new/winter at 59.4x, budget 55.0x. No solver file is changed, the solves are bit-identical, and the check that compares CPU with a baseline beside it reads 0.955x here. The head's run was taken before the gains repair. The slow solves are part 2 of this group.

The packet check advises, and does not refuse, that seven class counts in `dev/audit/config/class_ratchet.json` now read below their record (N-order-coupling, N-record-before-send, N-restore-race, N-silent-zero, N-solve-recompute, N-swallowed-failure, P1). They are not re-recorded here: I have not split them between batch D1 and this part.

The red history between main and this head was not read here: in this box the body lint prints `skip red-history ... UNCHECKED`.

## Carries closed without a change

Each was measured or read at the stack base.

- Sensor-gap advisor, mean peak against reading peak: both series are single readings here; the averaged draw is an unmerged handoff. The row is priced only without a house meter, and then the house series is empty: 0.0 in all three driven cases.
- D12-s3-03: 0 of 8 steps capped under the pump's minimum. D1-s2-75: a failed save is tried again 15 minutes later. D1-s3-09: nan, infinities and 10^400 are all refused. D1-s3-80: 0 notices left open after a failed delete. D16-s1-03: 0 of 5 writes outside the range. D16-s1-04: 0 unsent values noted. D14-s3-04: factor 1.0 where 4.0 was claimed, with the finder's harness adapted. All but the last were driven by scripts of mine, not the finders'.
- Power sweep skipping levels at 60 and 120 minutes: all 5 levels are commanded in order at 15, 30, 60 and 120.
- Ceiling probe past its night window: the 04:00 to 06:00 case does not occur. A smaller overrun does, at most 29 minutes. The repair I built also shortened or removed probes that end in time today, so its null control failed and it is not in this change.
- Read as already repaired, not driven: D14-s2-07, D14-s3-93, the shared-sensor refusal of `assign_entity`, the unit scaling in `scenario_offer.py`, the coordinators held by the supply wiring, and the cheap-hours split by the day's mean.

## Carries left out

- Needs `coordinator.py`: the disinfection retry in a cold spell, the plan's pause start, D15-F2, `_plan_age_minutes`, the sign-in failure told as a solve failure, the serial fuse and tile solves, the heat-loss scale after a new outdoor sensor, and the pump-mode stamp that is trusted again once the clock passes it.
- Needs a D2 file: the combi store's heating set-point and its hot-water walk, the capacity-tariff work, the second descent of a cap round, the wood-tank answer on the options page, `solve_time_ms`, the log lines' float precision, the settlement's cap on a two-floor house, D7-s1-07, the zone re-anchor with a zero loss, the disinfection that must report a miss, D9-s1-01, D9-s1-02, D12-s3-04, D2-s2-05 and D6-s6-05, and the carries of the five earlier groups in `optimizer.py`, `ledger.py`, `narrative.py`, `manual_plan.py` and `away.py`.
- `set_thermal_parameters`: `buffer_cooling_rate` 0.01, 25 and 50 are accepted and the model uses 0.079, 3.167 and 3.167. It reproduces; the clamp sits in `coordinator.py` and `thermal_model.py`, and a refusal needs a new translated message.
- No finding text on origin: D1-s3-08, D1-s3-74, D1-s3-77, D1-s3-83, D12-s2-02, D17-s3-04, D8-s1-04, and D14-s1-03 of round 12.
- Not built, for size: the blind spots of the class-ratchet enumerators, the combi rows of `tests/generality_matrix.py`, the stored heat in the stress check, and the open windows of the clock set-back beyond the three here. `hold_last` and `boost_started` in `legionella.py` are two of those.
- #3768, #3789, #3790, D1-s3-05, D1-s3-06, D10-s1-02, D10-s1-03 and #4760 were not driven.
- Class roll-ups close at the group's last part, not here.

## Found here, for this group's roster row

The carry check reads the round 11 roster, which does not hold this group, so these stand here and in the seat's result.

- `custom_components/heatpump_optimizer/coordinator.py`: the pump-mode stamp ahead of the clock is trusted again once the clock passes it.
- `custom_components/heatpump_optimizer/services.py`: `buffer_cooling_rate` is accepted and clamped without a message.
- `custom_components/heatpump_optimizer/sysid.py`: a probe can outlast its night window by up to 29 minutes; the obvious repair costs probes that end in time.
- `custom_components/heatpump_optimizer/sensor.py`: the advisor's house-meter row reads 0 on every install without that meter, because its house series is empty there.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
