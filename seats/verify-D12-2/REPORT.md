# verify-D12-2

Each harness names its run command in its header; logs are in `runs/`.

## D12-s2-01: weaken, medium

- **value**: published -43.86 to -14.65 % where the true saving is 0.00 %
- **metric_definition**: published savings_percentage against the cost of the production thermostat loop started from the same measured state as the plan, where both buy the same schedule
- **method**: saturated.py re-run; own v01_saving.py (8 losses, 2 climates, first-cycle and warmed state) and v01b_dhw.py; load1 and thread_factor are in the run logs, and the number is deterministic, no timing
- **reproduced**: mean -27.91, min -43.86, max -14.65, leave-one-out -24.72; measured start 0.00 to 1.52; flat-price control -70.54 to -10.82; 14 kW at least 5.31; over-pump 7.41 kWh
- **independent_value**: true 0.00 % in all four saturated cells at losses 0.30 to 0.50; warmed state -15.09 to -17.50 %; over-pump kWh 7.41 (loss 0.35), 7.41 (0.26), 1.54 (0.10)
- **attacks**: What the house does wrong: nothing, the pump runs flat out either way; the published figure is false. Lowered from high because only a figure is wrong, and the space seam needs a pump that cannot hold the house. Attack 1, first-cycle artefact: partly upheld. After six repeated days the false loss at losses 0.35 to 0.50 is -16.06 to -17.50 %, not -22.92 to -43.86 %; at 0.30 it stays -15.09 % (true +0.68). Attack 2, the mechanism as worded: fails. The reference does not start with more heat than the pump could store, it starts far COLDER: room 9.6, 6.0, 3.3 and -0.4 C at losses 0.30 to 0.50 while the measured house is at 21, so the plan is debited the start gap. The fix must address that direction. Attack 3, the metric: equal kWh alone also selects honest shifting cells (51.30 % published, 51.77 % true at loss 0.20, winter_mild), so equal schedules is the right condition; the finder's own cells satisfy it. Attack 4, second seam: confirmed and wider than claimed, the hot-water reference exceeds a 5 kW pump by 1.54 kWh a day even at loss 0.10, a house the pump holds.
- **reachable**: yes: the 5 kW used is the integration's default maximum power; needs a house loss of about 0.26 kW/K or more in deep cold, default loss is 0.15. Pure solver path, no stub involved
- **class**: N-unmetered-reference
- **seam_rule_enumerates**: partly: it lists its own one-zone grid and the hot-water excess; two-zone and valve houses are not in it

## D12-s2-02: verify, medium

- **value**: 0 disclosures with the slot empty, 1 with the sensor dead
- **metric_definition**: entity states, attributes, repair issues and log rows that name the live-fee slot and differ from the same house with the fee off, after three refreshes
- **method**: fee_entity.py re-run; own v02_fee.py (none, empty, dead, mapped); load1 and thread_factor are in the run logs, and the number is deterministic, no timing
- **reproduced**: entity_empty_told 0, entity_dead_told 2, booked 0.00 for 2.8 kWh against 4.62 with the fee off
- **independent_value**: empty 0, dead 1, mapped 0; sensors lost 1
- **attacks**: What the house does wrong: it plans without the fee and books the heat at 0.00. Current price goes 2.35 to unknown, total cost 4.75 to 0.0. The form's label calls the sensor optional, so the setup is easy to reach. The finder counts 2 for a dead sensor and I count 1 by another definition; both are 0 for the empty slot. The plan itself is unchanged by a flat missing fee, which is why this is not higher.
- **reachable**: yes: form_errors=0, ordinary options path
- **class**: N-swallowed-failure
- **seam_rule_enumerates**: yes: switches.py re-run gives grid_fee_entity, valve_smart_write and mold_guard, 3 silent switches

## D12-s2-03: verify, medium

- **value**: 0 (no plan) with the subscribed home second, 1 with it first
- **metric_definition**: orderings of one to three homes with at least one live subscription that parse to no price row
- **method**: sources.py re-run; own v03_tibber.py over all 11 orderings and a full setup; load1 and thread_factor are in the run logs, and the number is deterministic, no timing
- **reproduced**: homes_subscribed_second_planned 0, homes_subscribed_first_planned 1, single 1
- **independent_value**: 4 of 11 orderings give no row; full setup 0 against 1
- **attacks**: Same fault as D12-s2-74 (multi-home half). All 4 failing orderings have a dead first home and no other ordering fails, so the order alone decides. Setup ends in ConfigEntryNotReady with no issue and no warning row. Nothing stops it, but it needs an account whose first listed home has lapsed, hence medium.
- **reachable**: yes: the JSON shape is an ordinary account answer; how often the lapsed home is listed first is not measured
- **class**: N-partial-payload-parse
- **seam_rule_enumerates**: yes for the sources: one reader, homes[0], price_model.py:860

## D12-s2-04: verify, high

- **value**: 20 of 20 behind a valve without a plan, 0 of 31 in the controls
- **metric_definition**: installs with a plan after three refreshes, emitter lists passed through the form's own answered_emitters
- **method**: emitters_multi.py re-run; own v04_emitters.py, one fresh process per arm; load1 and thread_factor are in the run logs, and the number is deterministic, no timing
- **reproduced**: two_kinds 20 of 30 unplanned (valve 20 of 20, none 0 of 10), one_kind 0 of 18, control 0 of 3, form errors 0
- **independent_value**: two kinds behind a valve 0, merged 1, no valve 1, one kind 1
- **attacks**: What the house does wrong: it never gets a plan, on every refresh, with 0 pump writes (the one-kind control makes 2); the general solve_failures notice appears but names no cause, and only removing an emitter or the valve ends it. Own arms, planned: valve read 0, valve write 0, manual 0, circuits merged to one per zone in memory 1, no valve 1, one kind behind the valve 1. High is earned by total and permanent loss of function, though only for this layout. A first version of this harness reused worker processes and leaked the merge patch into another arm; those numbers are discarded.
- **reachable**: yes: the form accepts the lists with 0 errors and the fault is numpy broadcasting inside the solve, no stub involved
- **class**: new (per-circuit and per-zone arrays combined without the circuit-to-zone map)
- **seam_rule_enumerates**: yes for modes and layouts; it finds failing installs, not other call sites

## D12-s2-05: verify, low

- **value**: 41 of 240 levels
- **metric_definition**: levels of axes for which observables() returns a reason instead of a switch
- **method**: ledger_reach.py re-run; own v05_universe.py; load1 and thread_factor are in the run logs, and the number is deterministic, no timing
- **reproduced**: unobservable 41, with a mode key 36, inert_list_levels 1, written as a list 0
- **independent_value**: 41 levels over 10 axes; 36 with one key added
- **attacks**: An instrument fault, no household effect. 22 of the 41 levels are unit axes and 19 are others, so it is not one odd axis. Adding one key moves 41 to 36. Related to D12-s2-76 (the same universe, other levels), not the same fault.
- **reachable**: not applicable: audit tool, reached by every D12 ledger run
- **class**: new (nearest I2)
- **seam_rule_enumerates**: yes: it prints every axis without a switch

## D12-s2-71: weaken, low

- **value**: 3 issues with an unreadable unit, 0 with a readable one
- **metric_definition**: price_unit issues raised by a whole install for leftover slots of switched-off features
- **method**: h71 re-run; own v71_slots.py, full setup and solve; load1 and thread_factor are in the run logs, and the number is deterministic, no timing
- **reproduced**: inactive_issues 3, gated 0, active control 3, pv_export_when_off 9.9 to 0.1
- **independent_value**: 3 and 0; plan change 0.0000 kW
- **attacks**: What the house does wrong: nothing. The false notice needs a leftover slot AND a unit the reader cannot parse; with SEK/kWh there are 0. The export half has no effect: a leftover export price of 9.9 against 0.01 with PV off changes the plan by 0.0000 kW and no payload key.
- **reachable**: yes, but narrow: a kept slot with an unparsable unit
- **class**: P2
- **seam_rule_enumerates**: yes: coordinator.py:2063-2065 are the faulty reads; the scenario_offer.py lines are further reads to check

## D12-s2-72: weaken, low

- **value**: 7 recorded while the feature is off; 3 of the 8 I tried serve nothing
- **metric_definition**: slots of switched-off features recorded as missing, and of those the ones whose live value moves neither plan nor payload
- **method**: h72 re-run; own v71_slots.py, each slot missing, low and high; load1 and thread_factor are in the run logs, and the number is deterministic, no timing
- **reproduced**: disabled_slot_problems 7, omitted 0, silent controls 4
- **independent_value**: 8 of 8 told, 5 used, 3 told and unused
- **attacks**: What the house does wrong: nothing, no plan moves for any slot. The Input Problem sensor shows a false problem for a sensor that is mapped and gone. Five of eight slots still feed a shown value when live, so checking them is defensible; buffer room, wood top and wood bottom move nothing. Lowered because it is a diagnostic only and needs a mapped entity that no longer exists.
- **reachable**: yes: an entity deleted after the feature was switched off
- **class**: P2
- **seam_rule_enumerates**: too wide: 25 lines, most of them imports; the reads are among them

## D12-s2-73: verify, medium

- **value**: 1 missing writable entity hidden
- **metric_definition**: whether input_problems names the writable frequency entity when it is missing, with and without a healthy sensor, and every other surface with control on
- **method**: h73 re-run; own v71_slots.py and v73b_control.py; load1 and thread_factor are in the run logs, and the number is deterministic, no timing
- **reproduced**: missed 1, perturbed 1, mislabelled 1
- **independent_value**: told behind a sensor 0, told alone 1; issues or log rows with control on 0
- **attacks**: What the house does wrong: with frequency control ON and the writable entity gone it reports nothing: 0 input problems, 0 issues, 0 log rows, while the advisor quietly shows no reading and range 0 to 0 although the sensor reads 45 Hz. A missing sensor is blamed on the writable slot's key, though the entry does carry the sensor's own entity id, which softens that half. The finder gave no null control; mine: no sensor and the same missing entity is told.
- **reachable**: yes: the options text recommends mapping both
- **class**: P2
- **seam_rule_enumerates**: yes: inputs.py:1557 is the one line

## D12-s2-74: verify, medium

- **value**: 0 rows with the subscribed home second, 192 when reordered
- **metric_definition**: orderings with a live home that parse to no row, and null containers that raise
- **method**: h74 re-run; own v03_tibber.py; load1 and thread_factor are in the run logs, and the number is deterministic, no timing
- **reproduced**: 0, reordered 192, single home 192, AttributeErrors 3
- **independent_value**: 4 of 11 orderings; 3 of 5 null shapes raise
- **attacks**: The multi-home half is D12-s2-03 and holds: 4 of 11 orderings. The null half is weaker: 3 of 5 null shapes raise AttributeError, but null data accompanied by an errors entry is answered properly, and the coordinator catches the rest. No evidence that Tibber sends nulls without errors. Medium rests on the multi-home half alone.
- **reachable**: multi-home half yes; null half not shown
- **class**: N-partial-payload-parse
- **seam_rule_enumerates**: yes: one reader

## D12-s2-75: refute, low

- **value**: 0 of 5 bad coordinates get past real Home Assistant
- **metric_definition**: bad coordinates accepted by cv.latitude, the check Home Assistant 2026.12.4 puts on LocationSelector data and on its own home coordinate
- **method**: h75 re-run; own v75_coords.py with the real validator library; load1 and thread_factor are in the run logs, and the number is deterministic, no timing
- **reproduced**: nan 6 gets, valid 2, sent 999.00, ValueError 1
- **independent_value**: 0 of 5 accepted; gets nan 6, out of range 2, valid 2
- **attacks**: The finder's numbers repeat, but only by writing the value straight into the entry. Real Home Assistant refuses nan, 'nan', 999.0, 'not-a-number' and None, both on the option field and in its core settings. Even past that, 999.0 makes 2 requests, the same as a valid place, and the nan house still plans. What is left is missing defence in depth. I read the selector from the released 2026.12.4 wheel; older releases were not checked.
- **reachable**: no: only through a hand-edited store or the test stub
- **class**: P1
- **seam_rule_enumerates**: yes: three lines, the one reader and its two users

## D12-s2-76: verify, low

- **value**: 3 optional entity fields missing from the axes
- **metric_definition**: entity-selector fields in config_flow.py, by an own syntax-tree walk, that are no population axis
- **method**: h76 re-run; own v05_universe.py; load1 and thread_factor are in the run logs, and the number is deterministic, no timing
- **reproduced**: missing 3, levels 240 to 246
- **independent_value**: 4 of 67, 3 of them optional
- **attacks**: An instrument fault, no household effect. My walk finds 4 missing of 67, and the fourth is the required weather entity, so 3 stands. The finder gave no null control; mine: the other 63 fields are all axes. Related to D12-s2-05.
- **reachable**: not applicable: audit tool
- **class**: I2
- **seam_rule_enumerates**: yes: the three rows at config_flow.py:1692, 1718, 1732

## D12-s2-77: verify, low

- **value**: 13 of 20 currencies
- **metric_definition**: currencies in which the selector maximum of 10 is worth less than a given SEK/kWh price
- **method**: h77 re-run; own v75_coords.py at 0.4, 1, 2 and 4 SEK; load1 and thread_factor are in the run logs, and the number is deterministic, no timing
- **reproduced**: blocked 13, perturbed 0, SEK and EUR control 0
- **independent_value**: 10, 13, 16, 20 at 0.4, 1, 2, 4 SEK
- **attacks**: What the house does wrong: nothing; the user of such a currency cannot enter a fitting threshold in the form. The count depends on the price chosen: 10 at 0.4 SEK, 13 at 1, 16 at 2, 20 at 4, so the finder's figure is moderate. Home Assistant checks blueprint inputs only for presence, so the same value typed in YAML works, which keeps this low.
- **reachable**: yes in the blueprint form; not when edited as YAML
- **class**: N-table-value
- **seam_rule_enumerates**: yes: lines 39 and 50, both selectors

## D12-s2-78: verify, medium

- **value**: 1 notice with hot water off
- **metric_definition**: whether the notice stands with hot water off, and the write its Fix sends
- **method**: h78 re-run; own v71_slots.py, full setup, then the real repair flow; load1 and thread_factor are in the run logs, and the number is deterministic, no timing
- **reproduced**: off 1, gated 0, siblings off 0, on 1, siblings on 2
- **independent_value**: off 1, on 1; write sent: 60
- **attacks**: What the house does wrong: with hot water switched off it shows a standing notice, and pressing Fix really sends number.set_value 60 to the pump's hot-water set point. The user has to press it, which keeps it from high. Two sibling checks in the same module are gated on dhw_enabled.
- **reachable**: yes: switch hot water off and keep the set-point entity
- **class**: P2
- **seam_rule_enumerates**: yes: the three functions, _dhw the only one ungated
