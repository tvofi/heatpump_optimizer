R12-SEAM-money-settlement, stacked on 740a5e5f (the trial stack handoff-wip/r12-stack-next: main b3809bfe, #4908 at da253ec1, actuation-step at 7174152c, #4909 at ab8f1d38). It was built on b7892658 (#4809's handoff), and merged that stack once. ADR-R12-006: the ledger books a settled interval; the coordinator hands it over.

Closes #4664
Closes #4662
Closes #4707
Closes #4709
Closes #4571
Closes #4721
Closes #4552
Closes #4559

- **#4662**: the pending snapshot carries a price row per quarter (spot, fee, scenario price, surplus). `ledger.interval_parts` cuts the interval at those rows and at the local month start, and each part books in its own month before `_roll_month` freezes it. Tomorrow's prices that arrive during the interval fill rows that had none.
- **#4664, D6-s4-01/pv-surplus-cost**: a kWh under PV surplus costs the export compensation, in the settlement, the savings lines, the scenario lines and its backfill, the plan cost and the narrative. `pv.paid_price` owns the rule. The bill lines still sum to the total cost; the grid fee books bought kWh only. The memo line `surplus_covered` is not billed, and the contract comparison settles bought kWh.
- **#4707**: `plan_slots.spend` prices the plan once, from unrounded power and price.
- **#4709**: `ledger.savings_pct` is the only percentage. It is unknown for a thermostat cost at or below 0.01, and is not clipped.
- **#4571**: a savings row's meter floor reads the row's own lines.
- **#4721**: checks pin the frozen receipt's billed lines and the 24-month retention.
- **#4552**: the COP repair scales by `coverage_factor`. Until the month holds a day of settled hours it states no cost (`cop_degradation_no_cost`, six languages), and the notice keeps that text until the watch clears and trips again.
- **#4559**: every `figure_currency` call passes the adopted code. Two dispositions remain, coordinator construction and the first config flow, where nothing is adopted yet.
- **D6-s4-01/fuel-added-midmonth**: a month's first booking stamps that fuel is accounted from there on, so a source added later keeps the month's saving. A month an earlier release booked is still withheld.
- **D6-s6-05**: a step is solar when the surplus covers at least half its draw, and only the covered kWh are told as solar. A step is weather pre-heat when colder or windier weather follows within 12 h, the room stores heat and the price is not already the reason.
- **Statistics units (carry of #4842)**: the recorder is asked for °C, kWh and kW, and rows are read in the unit asked for.
- **Carry of #4835, one-zone valved**: the buffer gap is priced at the COP midway between its two ends, not at the 70 °C cap.
- **Carry of #4835, two-zone unvalved**: the likely cause in the carry is refuted. Holding the reference at its own equilibrium reads further from zero (see Figures). The cause is that the start debited the plan's extra heat uncapped while the end credited what was still held at its caps. The start now debits only the excess the plan gave up.
- **Carry of #4835, xfails**: both strict xfails are bounded assertions, and each of the three settlement mutants fails one.

Design choices, and why the alternatives lost:
- The parts use the hours-weighted mean price. The draw inside one interval is one meter reading, so energy times that mean is the piecewise sum. Settling at every price boundary would need a meter reading there.
- `REFERENCE_BASIS` is not bumped. A bump withholds the open month's saving on every install, and only installs with PV changed basis.
- The unlisted alternative for #4664, pricing covered kWh in the contract comparison too, lost because they cost the same under every contract.

Text: `docs/dashboard-card.md`, `docs/how-it-works.md`, `README.md` and the card's `receipt.covers` (six languages) state the new behaviour, for D6-s4-01 and D6-s6-05. The other findings of the text rule describe nothing this diff changes.

The responsive-draw mean of #4662 rises, see Figures: the total over a price-responsive day is no closer than before; the interval, its month and its fee are now right.

#4700 stays open: the unpinned sites of its three modules get killing checks or triage rows here, and `mutation-autofix` records the pins.

Merge of 740a5e5f, conflict by conflict:
- `coordinator.py` `_accumulate_energy`: both sides changed the hot-water share. The per-part booking stays, and the share takes the stack's tank capacity argument.
- `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`: each side appended sections at the end. Both are kept, this branch's first.
- `tests/golden/card_claimed_drift.txt`: the stack's stamp emptied the stylesheet claims, so they stay deleted. This branch's `savings_page` line stays.

Combination matrix (D12): `tests/features_*.py`, check `matrix: ... keep kWh, cost, bill, reason, month-share and savings laws`. Pairwise cells over price source, grid fee, PV surplus, house, hot water, second source, meter, scenario savings and baseline, each settled through `_record_accuracy`. Its null control books a flat, unshaded, one-month cell bit for bit as a one-row pending, and its planted fault breaks the bill law.

## Head

e64103d88f29936b6a38277cd098c95ca15f44a7, base 740a5e5f5e578543ec35194c3b8c7b0c1f1e7742. The code was measured at e5dce2d8e930b208ef1a1276caf1ed0764f78d0d; the commit after it only records closures. origin/main at 5d92b1e54c87464e1f6ac99a71db15af14b6568a, 2026-12-24 11:17Z.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 740a5e5f5e...HEAD --mutant ... --cmd 'python3 tests/features_surface.py'`:

PROOF custom_components/heatpump_optimizer/ledger.py:960 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/ledger.py:692 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit

## Null control

- Installs without PV and with one price: the matrix null control, bit for bit. The `coord_*` golden fixtures are identical to the base.
- Harness null arms are in Figures beside each reading.

## Figures

Finders' harnesses, run from the finders' refs (r12pre/find/D2-k3, D7-k3, D14-k1, D14-k2; handoff/audit-r12-find-d6-s6; handoff/audit-r12-judge-d5d6-late-b), not in this tree; base 740a5e5f -> head. "port" marks a copy driven through `_record_accuracy`, because the original hands the settlement a hand-made pending and so reads flat at both ends.

- #4664 pv_settle.py --surplus 3 (port): booked over planned cost [-0.30, 4.50], 8 of 8 cells off -> [1.0000, 1.0000], 0 of 8. Null --surplus 0: 1.0000 at both.
- #4662 price_settle.py (port), constant draw: 8 of 16 cells off, worst -2.488 % -> 0 of 16. Responsive draw: 15 of 16 cells off at both ends, and the mean moves from +0.633 % to +1.710 %, range [-1.121 %, +3.122 %] to [0, +4.325 %]. The rest is draw that varies inside the interval, which one meter reading cannot show; the base's errors partly cancelled it. Against the exact cost of the interval's average draw the same cells read 15 of 16 -> 0 of 16. Null --interval 15 --phase 0: 0 at both.
- #4662 dst_days.py: kWh in the wrong month 0.7333 -> 0.0000; `total_not_once` 0 at both.
- #4707, #4709 M8-C_physics_money_agreement.py --repo . (port: `_savings_percentage` is gone): `plan_cost_disagreements` 8 -> 0, `savings_pct_disagreements` 22 -> 0. Null `plan_cost_disagreements_null` 0 at both. Its `heat_power` row reads 12 at both; the harness omits the `house` argument production passes.
- #4571 scenario_meter_floor.py: misjudged 2 -> 0. Nulls `both_ok` 1 and `both_low` 0 at both.
- #4552 N-partial-window-extrapolation/detect.py --repo .: instances 1 -> 0. probe.py (port): cost on the 1st at 00:15, 12:00 and 23:45 is 1, 36, 71 -> none; on the 15th 67 -> 74, against 74.4 for March's 744 h.
- #4559 P8/detect.py --repo .: instances 14 -> 2. probe.py (port): diverging surfaces 4 -> 0; null --feed-up 0 at both.
- D6-s4-01/pv-surplus-cost pv_plan_cost.py: tile 50.00 -> 5.00 against a planned 5.00; part cover 39.85 -> 18.25 against 18.26. Null, no surplus: 33.74 at both.
- D6-s6-05 narrative_claims.py: solar overstated 17.10 -> 0.00 kWh, weather told falsely 6.00 -> 0.00 kWh.
- Carry, one-zone valved, `cop_flow_carnot=True` (`tests/physics_metamorphic.py` `_flat_solve`): saving +1.6533 -> -0.2640. Null, `cop_flow_carnot=False`: +0.0064 at both.
- Carry, two-zone unvalved: -2.3952 -> -0.1035. With the held state put at the reference's own equilibrium instead, -2.8903. Null, one-zone unvalved: 0.0000 at both.
- The three settlement mutants, `python3 tests/physics_metamorphic.py`: sign flipped, 2 checks fail; start gap dropped, 1; tank COP correction removed, 1. At the base all three pass it.
- `python3 tests/env_drift.py --all <ref>` with `GOLDEN_MODE=drift`: no unclaimed drift over 57 scenarios against 740a5e5f; 3 solver claims and 1 card claim added.
- `python3 tests/structure.py`: `class_excess_loc`, `max_class_loc`, `module_excess_loc` and `functions_cc_over_15` recorded lower, none raised.
- `python3 tests/features_surface.py`, the matrix: 16 pairwise cells of a full product of 5184 (`generality_matrix.generate_covering_array`).
- P2 facts registered in `tests/entities.py`: `savings_percentage`, `pv_covered_price`, `plan_spend`, `adopted_currency_passed`, `meter_floor_rows`.
- Mutation sites (`mutation_table.unpinned_sites` over `inventory()`): unpinned 549 at the base, 649 here; 118 new, each killed. For #4700 the drive over the three modules killed 56 of the 73 sites, 10 are triaged equivalent and two went with a redundant guard; the five named in the roster have their own checks.
- `tests/features.py`, `tests/entities.py` and every other script the scoped gate names for this diff exit 0 (`tests/closure.py select --diff b7892658`), `tests/stress.py` left to CI.

## Architecture score

`python3 tools/audit/archscore/score.py --diff 740a5e5f5e`: dS +1.9918 IMPROVES.

## Unpinned sites

Every site below is killed by a check in this diff's suites (`tests/features_surface.py`, `features_plan.py`, `features_model.py`, `features_cycle.py`, `features_inputs.py`, `guard_pins.py`), driven one mutant at a time on a copy. Disposition of each: pinned by `mutation-autofix`. The sites the drive proved equivalent are triaged under `tests/mutation_ledger/survivor_triage/` and are not listed.

- custom_components/heatpump_optimizer/config_flow.py:3370 BOOLOP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3883 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:2965 BOOLOP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:2965 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:2968 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9185 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9199 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9733 BOOLOP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9971 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9971 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:10003 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/currency.py:95 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/grid_fee.py:414 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:230 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:232 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:234 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:236 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:271 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:301 BOOLOP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:301 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:303 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:309 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:311 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:319 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:324 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:351 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:357 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:359 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:368 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:371 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:644 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:691 CLAMP_DROP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:698 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:783 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:783 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:785 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:870 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:905 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:905 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:907 BOOLOP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:909 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:911 BOOLOP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:911 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:913 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:1047 BOOLOP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:1047 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:1049 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:1049 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:1052 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/ledger.py:1052 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/narrative.py:232 BOOLOP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/narrative.py:232 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/narrative.py:233 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/narrative.py:235 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/narrative.py:235 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:2462 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:2469 BOOLOP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:2469 CMP_BOUND*2: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:2469 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:6517 CLAMP_DROP*2: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:6518 CLAMP_DROP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:6519 CLAMP_DROP*3: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:6520 CLAMP_DROP*2: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:6520 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/plan_slots.py:33 CLAMP_DROP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/plan_slots.py:34 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/plan_slots.py:36 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/plan_slots.py:43 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/plan_slots.py:49 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/plan_slots.py:63 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/plan_slots.py:68 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/plan_slots.py:77 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/plan_slots.py:79 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:126 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND*2: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:130 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:153 CLAMP_DROP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:156 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:175 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:179 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:180 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:494 BOOLOP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:496 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:823 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_savings.py:598 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_savings.py:599 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_savings.py:619 BOOLOP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_savings.py:619 CMP_BOUND*2: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_savings.py:619 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_savings.py:620 CLAMP_DROP*2: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_savings.py:621 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_savings.py:621 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_savings.py:631 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_savings.py:632 CLAMP_DROP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_savings.py:634 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/slot_drivers.py:45 CONST: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/slot_drivers.py:47 CONST: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/slot_drivers.py:54 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/slot_drivers.py:55 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/slot_drivers.py:61 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/slot_drivers.py:63 CMP_BOUND*2: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/slot_drivers.py:64 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/slot_drivers.py:88 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/slot_drivers.py:91 CLAMP_DROP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/slot_drivers.py:95 CLAMP_DROP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/slot_drivers.py:99 CLAMP_DROP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/slot_drivers.py:100 CLAMP_DROP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/slot_drivers.py:100 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/slot_drivers.py:101 RETURN_DEL: killed, pinned by `mutation-autofix`

## Red checks

- `tests / mutation`: the unpinned sites above. `mutation-autofix` records the pins; `ci_predict.py --only mutation` is the cheaper detector.

Red in the history of the stacked base only, at commits of the stacked pull requests, not of this branch's own. Their cause and detector are answered in those pull requests; this diff adds none of them:
- `arch-score / arch-score` at 1a9285d3
- `gate` at 03d67b19, 097cb2df, 0b5224e6
- `governance / instrument-self-tests` at b779d7ff
- `governance / wave-script` at c70ca3d1, ffe2a716
- `pr-contract / pr-contract` at 03d67b19, e3bcf5b8, ffe2a716
- `tests / closures` at 03d67b19, e3bcf5b8
- `tests / fast (3.14, 1/4)` at 24dbb3de, 5d68aa9b, 8b2ac212
- `tests / fast (3.14, 2/4)` at 0b5224e6, 24dbb3de, 5d68aa9b
- `tests / fast (3.14, 3/4)` at 211b9612, 24dbb3de, 5d68aa9b
- `tests / fast (3.14, 4/4)` at 24dbb3de, ab8f1d38
- `tests / mutation` at 03d67b19, 097cb2df, 0b5224e6
- `tests / mutation-autofix` at 097cb2df, 8b2ac212
- `tests / nightly-status` at 1a9285d3, 24dbb3de, 5d68aa9b
- `tests / replay` at 8b2ac212, a12036a4
- `tests / typing` at 24dbb3de

For `arch-score / arch-score`, `score.py --diff` reads IMPROVES at this head against 740a5e5f (dS +1.9918).

## Approval

No approval is recorded here. This branch changes no policy file; `dev/governance/dimensions/D15.md` differs from main only through the stacked #4909, and tvofi's review of that pull request is where it is approved.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
