# verify-D16-2: ten findings of D16-s2

Tree: the seat worktree at 9b111749. Finder harnesses: `v1_rerun.sh`; seam rules: `v3_seams.sh`; own harnesses: `v2_all.sh` (`world.py`, `v_01_04_74.py`, `v_02_72_73_76.py`, `v_71_75.py`).
All finder values, perturbations and null controls reproduced exactly.

Correction on my own instrument: a first pass aged the sensors on the host's clock, so the tank read as missing and the closed-run and cut-off arms measured nothing. Two positive controls that did not fire showed it. Every number below is from the full re-run on the frozen clock.

Same fault twice: D16-s2-02 and D16-s2-73 (raise arm); D16-s2-76's harm is theirs too.

| id | vote | severity | finder | own |
|---|---|---|---|---|
| D16-s2-01 | verify | medium | 365 of 1410 min; 0 with --fix; null 0 | 8.75 min mean delay, 15 of 36 cells late; 0 with the fix; null 0 |
| D16-s2-02 | verify | medium | 548 min; 94 with --fix; null 0 | 17.50 min mean (raise), 17.00 (away) at 30 min; 32.50 and 31.25 at 60; null 0 |
| D16-s2-03 | verify | low | 524 of 754 lost, 3 of 5 sites; 244 with --fix | 0 of 24 supply calls inside a pass |
| D16-s2-04 | verify | medium | 246 min; 0 with --fix; null 0 | 17.50 min mean at 30 min, 32.50 at 60 (worst 60); 0 with the fix; null 0 |
| D16-s2-71 | weaken | medium | 0.960 kW, 7 of 10 stalled; 0.164 perturbed; step 0.1 0.080 | +0.57 and +0.42 kW at step 1.0; 0.00 at step 0.1; +1.20 with the loop off |
| D16-s2-72 | weaken | medium | 5 of 5 cells on; either half of the fix alone 1; both 0; controls on in DHW as they should | switch on 30 of 30 min; house heated 29 to 30 of 30 on an indoor unit, 0 to 1 on a water unit; 0 with the fix |
| D16-s2-73 | weaken | medium | 66 (44 + 22); 0 perturbed | raise arm 17.50 min mean, worst 30; cut-off arm 0 refusals after 240 cuts in 944 cells |
| D16-s2-74 | weaken | low | exit +10.0 K, enter -10.0 K; 0.0 with the order swapped | 65 s worst, 54.7 s mean |
| D16-s2-75 | weaken | low | 0.8400 K, jump 1.0 K; 0.0 perturbed; available control 0.8400 K too | 0.34 K mean (worst 0.60) against 0.00; next hour +0.20 kWh, +0.25 with the fix |
| D16-s2-76 | weaken | low | 2 of 2 when called directly; 0 perturbed; available control 2 | 1 of 2 reachable; 12 false ledger rows in 12 cells; guard alone 17.00 -> 17.00 min |

## D16-s2-01: verify, medium

- Number: 8.75 min mean delay, 15 of 36 cells late; 0 with the fix; null 0 (finder's, re-run: 365 of 1410 min; 0 with --fix; null 0)
- Metric: Mean minutes from a step boundary that changes the duty until the frequency entity holds the map's answer for the new step's booked kW (6 duty pairs x 6 cycle phases, capped at 30).
- Method: finder harness and --fix re-run as the header says; own driver world.py + v_01_04_74.py
- Attacks: Perturbation: 365 -> 0 (finder), 8.75 -> 0.00 (own). Null: 0 on pairs that keep the duty (18 cells) and 0 in the finder's null. Leave-one-out 8.14. Late by over 5 min in 15 of 36 cells, worst 30 (the cap). Not all pairs: into a both step 0. Severity: after a heating step a hot-water step runs at the heating step's frequency until the next cycle; the next cycle stops it. Wrong speed, not a wrong circuit. thread_factor 1.000, load1 0.9-3.1 (counts on a frozen clock; load does not move them).
- Reach: yes, by the coordinator's own cycle and supply tick; needs freq_control_mode control (default observe), a frequency entity and a mode select. Reach: needs pump_duty_mode control (default off).
- Class: N-stale-step-actuation
- Seam rule enumerates: yes: the grep prints the cut (coordinator.py 3515, 3517) and every reader of _commanded_split

## D16-s2-02: verify, medium

- Number: 17.50 min mean (raise), 17.00 (away) at 30 min; 32.50 and 31.25 at 60; null 0 (finder's, re-run: 548 min; 94 with --fix; null 0)
- Metric: Mean minutes in which the reachable switch differs from the booked step after one lost boundary call, over every cycle phase in 5 min steps, real cycles running (30 min interval).
- Method: finder harness and --fix re-run as the header says; own driver world.py + v_02_72_73_76.py lost; cells.py --fault mqtt_raises with and without --owe-displace
- Attacks: Perturbation: 548 -> 94 (finder); own raise arm 17.50 -> 0.83. Away arm 17.00 -> 10.00: what is left is the 10 min minimum pause or run. At 60 min 32.50 (raise) and 31.25 (away). Null 0. Leave-one-out 16.36. Valve away 10.50. Displace: 90 min late over 10 states, no late line with --owe-displace. The claim's 13 to 15 min is one phase; over all phases the wait is uniform up to one interval (worst 30 and 60). Severity: the pump stays off in a heating step, or on in a dear idle step, for up to one interval per lost call; the next cycle stops it. Same fault as D16-s2-73 (raise arm) and the consequence behind D16-s2-76. thread_factor 1.000, load1 0.9-3.1 (counts on a frozen clock; load does not move them).
- Reach: yes: a cloud switch that times out or is away at a boundary. ha_contract.py holds no entry for async_call on an unavailable entity; the silent drop is modelled in both drivers. Reach: needs pump_duty_mode control (default off).
- Class: N-record-before-send
- Seam rule enumerates: yes: the enumerator prints all 10 write sites, which include the supply, valve, frequency and displace ones

## D16-s2-03: verify, low

- Number: 0 of 24 supply calls inside a pass (finder's, re-run: 524 of 754 lost, 3 of 5 sites; 244 with --fix)
- Metric: Supply-switch calls made by production in three driven plans, by whether pump_arbiter.apply was on the stack.
- Method: finder harness and --fix re-run as the header says; own driver world.py + v_01_04_74.py (depth counter around apply); product_reads.py operation run over the finder's ledger
- Attacks: Perturbation: 524 -> 244, as stated. Own count: 24 supply calls, 0 inside an apply pass, 24 outside. The read itself prints `outside every pass pump_arbiter.py:1899 206 (never witnessable: no plan)` while a plan is in force, and every _send_supply row of the finder's ledger reads `not run`. The fix leaves 244 calls (the cycle's own tail), so it is partial. No null control was given; own control is write_setpoint, which the read counts inside (187). Developer tool only, no household effect. thread_factor 1.000, load1 0.9-3.1 (counts on a frozen clock; load does not move them).
- Reach: not a Home Assistant path: an audit instrument, met by a developer on every D16 operation read
- Class: new; nearest N-silent-zero (an unexamined set reads as a clean zero)
- Seam rule enumerates: yes: the command prints each site whose calls fall outside every pass

## D16-s2-04: verify, medium

- Number: 17.50 min mean at 30 min, 32.50 at 60 (worst 60); 0 with the fix; null 0 (finder's, re-run: 246 min; 0 with --fix; null 0)
- Metric: Mean minutes from the start of a booked disinfection step until the configured disinfection switch reads on, over every cycle phase in 5 min steps (30 min interval), after a heating step.
- Method: finder harness and --fix re-run as the header says; own driver world.py + v_01_04_74.py, the cycle step booked through the plan's own dhw_reasons and production's cut
- Attacks: Perturbation: 246 -> 0 (finder), 17.50 -> 0.00 (own). Null, hot water before: 0 at both. At 60 min 32.50 mean, worst 60 of 60 booked minutes, so at one phase the whole booked hour passes with the switch off (the finder's worst was 43). Leave-one-out 203 (finder). Attack: the finder patched the action's dhw_reason by hand; mine came from the plan and agrees. Severity: the pump's own disinfection program starts late or not in the booked window; the arbiter's tank set-point still goes to the disinfection target, and the next cycle switches it on. thread_factor 1.000, load1 0.9-3.1 (counts on a frozen clock; load does not move them).
- Reach: yes; needs a disinfection switch with dhw_disinfection_mode control (default observe). Reach: needs pump_duty_mode control (default off).
- Class: N-stale-step-actuation
- Seam rule enumerates: yes: the grep prints the one stale guard (coordinator.py 2963) among 8 lines, the other 7 read cooling or labels

## D16-s2-71: weaken, medium

- Number: +0.57 and +0.42 kW at step 1.0; 0.00 at step 0.1; +1.20 with the loop off (finder's, re-run: 0.960 kW, 7 of 10 stalled; 0.164 perturbed; step 0.1 0.080)
- Metric: Mean |20 min mean draw - booked 2.0 kW| over hours 2 to 4 on a water loop that warms and cools, set-point entity step 1.0, five starting waters.
- Method: finder harness and --fix re-run as the header says; own driver world.py + v_71_75.py 71a to 71d: own plant, 2 hysteresis x 2 heat capacities, flow and return units
- Attacks: Finder's plant holds the water still for 30 min; mine lets it warm, and the excess stays: step 1.0 +0.57 kW (small loop) and +0.42 (large), step 0.5 +0.16 and +0.25, step 0.1 0.00. Perturbation lo=None: 0.960 -> 0.164 (finder), 0.57 -> 0.04 and 0.42 -> 0.09 to 0.15 (own). Leave-one-out 0.515. Why weaker than high: with the loop off the same pump draws +1.20 kW, so the stall keeps part of a gain and is no regression; the water settles 2 to 5 K high and the next solve sees the room. The stated fix is no free one: with a 0.5 K hysteresis at step 1.0 it caused 12 (flow) and 33 (return) compressor starts in five 4 h runs against 0. The plant is a model, so the kW are indicative. thread_factor 1.000, load1 0.9-3.1 (counts on a frozen clock; load does not move them).
- Reach: yes: the loop is on by default and a number entity with no step reads as 1.0. Needs a power meter and a water set-point. Reach: needs pump_duty_mode control (default off).
- Class: N-step-grid
- Seam rule enumerates: no: the detector prints seams_total=0 and marks write_setpoint `snapped`

## D16-s2-72: weaken, medium

- Number: switch on 30 of 30 min; house heated 29 to 30 of 30 on an indoor unit, 0 to 1 on a water unit; 0 with the fix (finder's, re-run: 5 of 5 cells on; either half of the fix alone 1; both 0; controls on in DHW as they should)
- Metric: Minutes of a 30 min hot-water step, tank above its start, in which the pump is on in Heating with an indoor set-point over the room (mean of two preceding steps, three cycle phases).
- Method: finder harness and --fix re-run as the header says; own driver world.py + v_02_72_73_76.py closed: two-step hot-water run, tank 47 and 45, three units, listener and ticks running
- Attacks: Confirmed wider than one call: the switch is on 30 of 30 min in all 6 unit x before cells; own fix 0. What it does depends on the unit. Indoor: the house is asked for heat 29 to 30 of 30 min (Heating, 21 over a room of 20) in a step booked for the tank alone. Flow and return: 1 min when entered from idle, 0 from heating, because the state listener lands the gate set-point; the finder's `Heating at 35.0 C` is the state before that pass, which its single _apply_action call never ran. There the cost is standby. Null: cold tank serves DHW, 0 house heat; idle plan 0 min on. No leave-one-out on a count of 5; all 5 hold. What stops it: the next re-solve, and a solver that seldom books a run the tank will not start. That is why medium. thread_factor 1.000, load1 0.9-3.1 (counts on a frozen clock; load does not move them).
- Reach: yes: needs a hot-water hysteresis and tank reading and a tank at or above its start when the step begins. Reach: needs pump_duty_mode control (default off).
- Class: P2
- Seam rule enumerates: no: 2 of the detector's lines name step_supply, cycle_supply, _effective or _supply_half

## D16-s2-73: weaken, medium

- Number: raise arm 17.50 min mean, worst 30; cut-off arm 0 refusals after 240 cuts in 944 cells (finder's, re-run: 66 (44 + 22); 0 perturbed)
- Metric: Mean minutes the switch differs from the booked step after one raised boundary call, real cycles running (30 min interval); and refusals by allow_on met on a supply tick after a real cut.
- Method: finder harness and --fix re-run as the header says; own driver world.py + v_02_72_73_76.py lost and cut0 to cut3
- Attacks: Arm one (44 ticks) is real and is D16-s2-02: 17.50 min mean, 0.83 with a retry. Its 44 is a harness length: no cycle is ever run from 10:15 to 10:59, where the 10:30 one would have written. Arm two (22 ticks) rests on a hand-set cut_at inside a step booked off. Production cuts only on a running space step and never inside 10 min of a cycle: over 944 plan-minute cells production's own room event made 240 cuts and allow_on refused 0 switch-ons. So 22 of the 66 need an unscheduled early refresh, and holding to the next cycle is the module's documented rule. Perturbation 66 -> 0. Null: no miss 0 min. Severity medium as -02: one interval at most. thread_factor 1.000, load1 0.9-3.1 (counts on a frozen clock; load does not move them).
- Reach: arm one yes; arm two not on scheduled cycles. Reach: needs pump_duty_mode control (default off).
- Class: N-record-before-send
- Seam rule enumerates: no: the detector prints one seam, async_publish_ecl110_command, and 0 in pump_arbiter

## D16-s2-74: weaken, low

- Number: 65 s worst, 54.7 s mean (finder's, re-run: exit +10.0 K, enter -10.0 K; 0.0 with the order swapped)
- Metric: Seconds after a step boundary in which the tank set-point entity is not the step's own target, worst over 4 orders and gaps of the two one-minute timers and 3 transitions.
- Method: finder harness and --fix re-run as the header says; own driver world.py + v_01_04_74.py stale
- Attacks: The 10 K is right and the order is real, but the finder gives no duration. Own: 35 to 65 s (mean 54.7) in all 12 cells, then the arbiter's next tick writes the right target. Perturbation: supply tick first, 10.0 -> 0.0 (finder); in my driver that order still waits for the arbiter's own tick (35 s). Single cells, so no aggregate to drop. Consequence: a tank target 10 K off for about one minute at each end of a cycle; no charge or cycle is lost by it. thread_factor 1.000, load1 0.9-3.1 (counts on a frozen clock; load does not move them).
- Reach: yes: both timers are armed in the first cycle. The stub's async_track_time_interval never fires, so the order is driven by hand in both harnesses. Reach: needs pump_duty_mode control (default off).
- Class: N-stale-step-actuation
- Seam rule enumerates: no: the detector's 25 seams hold 0 in pump_arbiter.py

## D16-s2-75: weaken, low

- Number: 0.34 K mean (worst 0.60) against 0.00; next hour +0.20 kWh, +0.25 with the fix (finder's, re-run: 0.8400 K, jump 1.0 K; 0.0 perturbed; available control 0.8400 K too)
- Metric: Mean |offset_k| in K at the end of a 15 min outage of the set-point entity, step 0.5, 2 plants x 4 start minutes; beside it the extra kWh of |draw - booked| in the next hour.
- Method: finder harness and --fix re-run as the header says; own driver world.py + v_71_75.py 75: own plant, entity holds its last value while away
- Attacks: The drift is real: 0.34 K mean, worst 0.60, against 0.00 without an outage; 0.03 with _note_sent skipped. At step 0.1 it is 0. But the finder's own control learns the same 0.8400 K with the entity available, because its pump never answers: that harness cannot tell the outage from a deaf pump. The consequence does not follow the perturbation: extra error in the next hour 0.20 kWh as is and 0.25 kWh with the fix (8 cells), so the kWh come from the outage and not from the offset. The offset is clamped to 1.5 K and the loop learns it back. The finder's +1.0 K jump is counted from a fixed 35.5 C. thread_factor 1.000, load1 0.9-3.1 (counts on a frozen clock; load does not move them).
- Reach: yes: needs the feedback loop (on by default), a power meter and a set-point entity that goes away. Reach: needs pump_duty_mode control (default off).
- Class: N-record-before-send
- Seam rule enumerates: no: the detector prints one seam, not _note_sent or _feedback_running

## D16-s2-76: weaken, low

- Number: 1 of 2 reachable; 12 false ledger rows in 12 cells; guard alone 17.00 -> 17.00 min (finder's, re-run: 2 of 2 when called directly; 0 perturbed; available control 2)
- Metric: Of the two named writers, how many production can bring to an unavailable entity; and the change in wrong minutes from the delivers_to guard alone.
- Method: finder harness and --fix re-run as the header says; own driver world.py + v_02_72_73_76.py lost (guard_only arm) and the return_heating check
- Attacks: write_mode has one production caller, supply_hold.return_heating, which first needs the live select to read a cooling mode: on an unavailable select it makes 0 calls (positive control, select reads Cool: 1). So 1 of 2 sites is reachable. switch_supply does send and books false ledger rows: 56 rows for 44 landed writes at 30 min, 92 for 68 at 60. The proposed guard alone removes the false rows (44 for 44) but not one wrong minute: 17.00 before and after, 31.25 before and after. The harm is the missing retry, D16-s2-02 and -73. Perturbation 2 -> 0. Left here: a wrong diagnostics row and a cleared log latch. thread_factor 1.000, load1 0.9-3.1 (counts on a frozen clock; load does not move them).
- Reach: switch_supply yes, write_mode no. Reach: needs pump_duty_mode control (default off).
- Class: N-record-before-send (the finder's P11 is about test doubles, which this is not)
- Seam rule enumerates: no: 0 of the detector's 24 seams name switch_supply or write_mode
