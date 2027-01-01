# verify-D12-3

All runs on a 4-core cloud box, up to three at a time; thread_factor 1.00; counts, so load does not matter. Harness logs: `runs/`.
Run each harness from the tree with `PYTHONPATH=tests/hastub`. v01 and v02 borrow the finder's coordinator builder (`cycle_houses.build` / `solve`); plant, metric and fix arm are mine.

## D12-s3-01: verify, medium

- **value**: 2.0 of 4.0 kWh/day at 8 C, 3.0 of 4.0 at 18 C, 1.0 of 4.0 at -3 C booked as space in idle-plan intervals
- **metric_definition**: kWh of charge-only intervals published in space_energy_kwh while the plan split was (0,0), over one day's charge kWh, for a pump run by its own tank thermostat
- **method**: idle_charge.py plain, --perturb, --null; own v01_thermostat_tank.py (no scripted charge instants, 46/52 C thermostat and draws) at three outdoor temperatures, plus a fix arm confined to booked_dhw_share
- **attacks**: Scripted instants: the thermostat plant shows it too, in all three weathers. By design? tests/features.py pins that an idle plan is never an unplanned charge (design 3.2), a rule written for the learners; the booking reuses it, so a fix in unplanned_charge as the finder proposes breaks that check, while one in booked_dhw_share gives 0. Grid: every one of 5 cells is positive, 8.1 kWh without the best. Consequence: no control error and the total is right; the published hot-water and space energy and cost are wrong, most in mild weather and summer. A duty or mode entity stops it. The harness's separate `misbooked_other` (0 to 0.97 kWh/day, plan split mixed) is not moved by the perturbation and is not this finding. The learners' consequence was not measured.
- **reproduced**: 12.6 kWh over 5 days; perturbed 0.0; null 0.0; leave-one-out min 0.9 max 4.5, 8.1 without the best (exact match; load1 2.94)
- **independent_value**: 4 charges of 1 kWh/day each: -3 C 1.0, 8 C 2.0, 18 C 3.0 kWh in idle intervals (1.88 in all space bookings at -3 C); fix arm at 8 C 0.0
- **reachable**: yes: tank sensor and power meter are ordinary entities, no stub-only path; needs no mode or duty entity
- **class**: N-event-misattribution
- **seam_rule_enumerates**: yes: 23 lines, covering the predicate, its method and every booking caller

## D12-s3-02: verify, medium

- **value**: 1.80 x nameplate under both boosts; 8.0 kWh above the possible 10 in one default 2 h press
- **metric_definition**: kWh the published total gains over the boost's 2 h / (2 h x max electrical power), no power meter
- **method**: boost_unmetered.py plain and --perturb; own v02_boost_kwh.py over the whole default 2 h press, with a fix arm capping the booking instead of the overlay
- **attacks**: Grid: 1.800 in all 6 plants, so no cell drives it. 1.8 is the sum of overlay's own two constants (1.0 and 0.8), but it is read from the published totals through the hooked symbol and moves. Null: no boost 0.905, metered 1.000. Hot water alone, the commoner press, 1.575 over 2 h; space alone 1.130. What the house does wrong: no control error; the energy and cost totals keep about 6 to 8 kWh per press that no pump drew. A power meter stops it. Limited to presses on unmetered installs, where the total is an estimate anyway: the lower bound of medium.
- **reproduced**: 1.800 max and min over 6 cells; perturbed 1.000; null metered 1.000, no boost 1.000 (load1 3.74)
- **independent_value**: both 18.00 kWh, hot water 15.75, space 11.30, none 9.05, against a possible 10.00; capped arm 10.00 / 10.00 / 10.00 / 9.05
- **reachable**: yes: the power entity is optional and the boost switches and service are always offered with a tank
- **class**: none fits exactly; nearest P3 (a capacity limit applied inconsistently across siblings)
- **seam_rule_enumerates**: yes for the cause (overlay) and the booking; 6 and 4 lines

## D12-s3-71: weaken, low

- **value**: 1.80 kW of learned ceiling ignored (6.0 instead of 4.2) on an entry both options pages refuse to save
- **metric_definition**: kW between the solver ceiling with control stored but stood down and the same entry on observe; and the pages accepting the pair
- **method**: h71_on_off_freq_writes.py; own v71_freq.py through solve_band with 40 stored ceiling samples, and freq_control.mode_errors / modulation_errors in both save orders
- **attacks**: The fact holds: mode_in_force reads observe while probe_install still lists frequency. The 9 is 4 checks x 2 variants + 1 of one predicate, not nine faults. Reach: 0 of 3 saves accept the pair (freq_control_needs_modulating for on/off, for the legacy clamp, and in the other order), and nothing in the integration writes clamp_planned_levels, so only an entry stored before those refusals has it. What the house does wrong: it plans with the configured maximum and runs no flow sweep, as any house that has learned nothing; no wrong write, as the frequency entity is released. That is not `high`. Nobody is told why. The finder's own ceiling samples hold (time, kW) where the store is (kW, time), and are 6 where 12 are needed: its band check reads only the reason code.
- **reproduced**: 9 failing checks; perturbed 0; null 1 (exact; load1 4.09)
- **independent_value**: solver top 6.0 kW against 4.2, lost 1.80 kW, flow_setpoint_driven False against True, for on_off and for the legacy clamp; 0 of 3 page saves accept the pair
- **reachable**: only for an entry stored before the page refusals; not by today's setup or options pages
- **class**: P2
- **seam_rule_enumerates**: yes: 28 lines, covering both predicates and every reader of plan_writes_power; callers through flow_setpoint_driven need a second step

## D12-s3-72: weaken, low

- **value**: admitted 0.000 of spans at the default 30 min cadence with a prompt counter; 0.415 at a 5 min cadence with a 1 kWh counter and no tank sensor
- **metric_definition**: share of 400 simulated spans holding an unseen hot-water excursion that the house learner is given, with the mean error of their space kW
- **method**: h72_unseen_delayed_counter.py; own v72_counter_sim.py: random excursion instants and loads, counter step 0.1 / 1 kWh, lag 0 / 30 min, cadence 30 / 5 min, with and without the production tank-rise gate, and a fix arm
- **attacks**: The gate at the step is a real miss and the fix arm closes it at 5 min (0.415 to 0.000; error +0.27 kW). But the finder gives every gate True and a tank that never warms: with a tank sensor the production unplanned-charge gate already refuses the cycle, 0.000 at 5 min. At the default 30 min cadence a prompt counter always steps in the excursion's own cycle: 0.000. With a 30 min lag, 0.492 falls only to 0.468 by the proposed fix: nearly all of that is heat arriving after the span closed, another fault the fix does not touch. So: short interval, coarse or late counter, mode entity, and no tank sensor. What the house does wrong: one learner sample reads about 0.3 kW too much space heat.
- **reproduced**: admitted 1, space_kw 2.0, house calls 1; perturbed 0, blended_duty; null blended_duty (exact; load1 4.09)
- **independent_value**: 0.000 (30 min, no lag), 0.492 to fix 0.468 (30 min, 30 min lag), 0.415 to fix 0.000 (5 min, 1 kWh step), 0.777 to fix 0.000 (5 min, 1 kWh, lag), 0.000 in both 5 min rows with a tank sensor
- **reachable**: yes, but only with a cycle short against the counter's step or lag and no tank sensor
- **class**: N-confounded-learner
- **seam_rule_enumerates**: partly: 9 lines hold the fold and its reset; not the span boundary where late heat spills into the next span

## D12-s3-73: weaken, low

- **value**: 2 flows store the probes over a 'no'; the model then runs a wood tank only if the furnace was answered yes
- **metric_definition**: over the furnace x tank answers with both probes picked, whether derive stores the probes, stored_answers reads 'yes', and ThermalParameters runs the wood tank
- **method**: h73_quick_setup_wood_no.py; own v73_wood_no.py building the real thermal parameters with a manual throttling valve and two zones
- **attacks**: The inconsistency holds: a 'no' on a page that says it is the user's to give is stored as 'yes'. But in the finder's own case (furnace no) the model runs no wood tank, so nothing changes but the page reading back. With furnace yes, tank no and probes picked, wood_tank_configured is true: see independent_value for the layout. The input contradicts itself: the user picks a sensor of a tank and denies the tank, and a source comment says a picked probe is written on purpose. The setup page asks once; the options page does not. Going from a stored yes to no clears the probes (checked). Both flows were driven at derive / reanswer, not through a real flow manager.
- **reproduced**: leaks 2; perturbed 0; null 1 (exact; load1 4.00)
- **independent_value**: see runs/v73_wood_no.log: furnace=False tank=False probes=True: (probe stored, reads back, model wood tank, layout)=(True, True, False, 'single_tank_valve'); furnace=True tank=False probes=False: (probe stored, reads back, model wood tank, layout)=(False, None, False, 'single_tank_valve'); furnace=True tank=False probes=True: (probe stored, reads back, model wood tank, layout)=(True, True, True, 'two_tank_4way')
- **reachable**: yes, by contradictory answers; a changed plan also needs furnace yes, a throttling valve and two zones
- **class**: P2
- **seam_rule_enumerates**: yes: 33 lines in the two files; it does not reach thermal_model, which reads the probes

## D12-s3-74: verify, low

- **value**: learners freed 250 min early after a 2 h boost is pressed again, 715 min early after it is cancelled, once it has expired within the same cycle
- **metric_definition**: minutes between the end of the learners' freeze with and without a cycle (expire) between the expiry and the next press
- **method**: h74_boost_repress_after_expiry.py; own v74_boost_tail.py over boost lengths 15 min to 8 h, a second press and a cancel, 5 and 29 min after expiry
- **attacks**: Window: nothing expires a boost at its end; the next coordinator cycle does, up to 30 min later by default, and set_channel writes before any cycle, so a press in that gap hits it. Worse than claimed: a cancel in the gap drops the whole 12 h tail, in the same function and cured by the same call. The block branch errs the safe way, freezing longer by 7 to 243 min. What the house does wrong: learners may fold samples the tail exists to keep out; no comfort or write effect, and it needs a press in the gap. Low stands, at its upper end. Drift of a learned value was not measured.
- **reproduced**: lost_first_boost 1, space_boosted 0 s, block inflated 1800 s; perturbed 0 / 900 / 0; null 900 s (exact; load1 4.00)
- **independent_value**: -131 (15+15 min), -250 (120+120), -672 (120+15), -499 (480+120), cancel -85 (15) and -715 min (120); blocks +0 to +243
- **reachable**: yes: the switch and the service call set before any cycle expires the window
- **class**: P2 (expiry decided at two of the seams, missing at the third)
- **seam_rule_enumerates**: yes: 4 lines; extend is not listed but goes through set

## D12-s3-75: verify, low

- **value**: 4 wrong labels of 18 over three mixed devices; 0 wrong entities
- **metric_definition**: roles whose label names another tabled platform than the one owning the entity they resolved to, over each ordered pair of platforms with one signature group missing
- **method**: h75_mixed_platform_source.py; own v75_labels.py generating the mixed devices from the production tables
- **attacks**: The sensors chosen are right in every case: only the sentence naming the published definitions gains a platform. One direction only: a complete tuya_local with a broken tuya_heat_pump gives 0, as the later name wins. The function's docstring states this gap (#4381), so it is a known limit. Reach: one Home Assistant device holding entities of both integrations, which takes a shared connection or identifier; not shown to happen. The form is checked by the user before saving.
- **reproduced**: misattributed 2; perturbed 0; null tuya_heat_pump (exact; load1 4.00)
- **independent_value**: 2 of 8 in each of two tuya_heat_pump + tuya_local devices, 0 of 2 in the reverse; 0 roles resolved to the unmatched platform
- **reachable**: doubtful: needs one device shared by both integrations; the stub plays no part
- **class**: P2
- **seam_rule_enumerates**: yes: 2 lines, the two deciders

## D12-s3-76: verify, low

- **value**: 1 dead switch axis, CONF_PV_FORECAST_ENTITIES, of the 45 entity axes EntryConfig parses
- **metric_definition**: presence axes whose absent-to-present value from switch_of leaves every EntryConfig field unchanged although a list of it does not
- **method**: h76_product_reads_pv_list.py with its two probe paths corrected (f76_pathfixed.py); own v76_dead_switch.py over every presence axis
- **attacks**: As filed the harness does not reproduce: its evidence path does not exist, and where the file lies (s3-twin-more) it names s3-twin/ca_00.py, prints reached_only 0 and fails its null. With only those paths corrected it gives the claimed numbers and the null passes. No sibling: it is the one such axis; 21 further axes move no EntryConfig field either way and could not be judged here. An audit tool, never the house: coverage is under-reported, never over-reported. I count 238 pair cells holding the absent level, not 184; the finder's count basis is not stated.
- **reproduced**: as filed 0 and null 0 (missing file); paths corrected: reached-only 1, perturbed 0 with the level witnessed, null 1 (load1 1.00)
- **independent_value**: 1 dead axis, 44 that move, 21 not judged; 238 pair cells hold the level
- **reachable**: yes for the audit tool; no household path
- **class**: none fits exactly; nearest P1 (a malformed value crossing an input boundary)
- **seam_rule_enumerates**: yes: 4 lines; they also show no sibling axis, which v76 confirms
