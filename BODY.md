R12-SEAM-money-settlement, stacked on 4623d0ed (handoff/r12-batch-b, with main 4230235a). ADR-R12-006: the ledger books a settled interval; the coordinator hands it over.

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
- **#4552**: batch-b fixed the same missing coverage floor (D14-s3-11). Its code and texts are taken whole and this branch's copy is gone, so this diff holds no line of it.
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

The review's two points at e64103d8, both built, failing check first:
- The operation score took solar cover on the paid side only, so a solar house that shifts nothing scored full marks. The day book grades timing at the spot price again, on both sides. A flat buyer with the same cover would need each interval's surplus kept until the day closes; the grade is about when the pump ran, so that lost.
- The card's plan editor prices a step's total draw as the plan does: up to the surplus at the solve's export price, the rest at the import price. The space plan publishes `pv_export_price` where it has a surplus, and `SlotModel.price` is the card's one pricing function. A check reads the plan's own totals back from it on a solar day.

Merges, conflict by conflict. 740a5e5f first, then handoff/r12-batch-b at f452357c, then its tip 4623d0ed, which conflicts nowhere. The batch was named at f563ce82; that commit is over five of its own structure rows, which f452357c repairs, and the tip's scope relief is what keeps D5's seat s4 under its cap here.
- `coordinator.py` `_accumulate_energy`: the per-part booking stays, and the hot-water share takes the stack's tank capacity argument.
- `coordinator.py` `_raise_cop_issue`, the capacity envelope, `strings.json`, the six translations, `README.md` and `docs/how-it-works.md`: batch-b's side whole.
- `config_flow.py`: the adopted currency stays, on batch-b's form of the grid-fee step.
- `tests/features_cycle.py`, `features_model.py`, `features_plan.py`, `features_surface.py`: both sides' sections, this branch's first.
- `tests/features.py`: batch-b's half-month helper. Two lines of this branch fold, so the file stays under its freeze.
- `tests/golden/card_claimed_drift.txt`: this branch's `savings_page` line stays.

Combination matrix (D12): `tests/features_*.py`, check `matrix: ... keep kWh, cost, bill, reason, month-share and savings laws`. Pairwise cells over price source, grid fee, PV surplus, house, hot water, second source, meter, scenario savings and baseline, each settled through `_record_accuracy`. Its null control books a flat, unshaded, one-month cell bit for bit as a one-row pending, and its planted fault breaks the bill law.

## Head

4a90d7e9fd14d4eb89a0a6e89a530f5cc5f7d44d, base 4623d0edbe. The production code is that of 1032bc2b, where the harnesses, drift, card and long suites were run; `tests/entities.py` ran at this head. origin/main at 4230235afbe0edc4e69dd97d00a50e8d09b10683, 2026-12-24 12:57Z.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 4623d0ed...HEAD --mutant ... --cmd 'python3 tests/features_surface.py'`:

PROOF custom_components/heatpump_optimizer/ledger.py:960 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/ledger.py:692 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit

## Null control

- Installs without PV and with one price: the matrix null control, bit for bit. The `coord_*` golden fixtures are identical to the base.
- Harness null arms are in Figures beside each reading.

## Figures

Finders' harnesses, run from the finders' refs (r12pre/find/D2-k3, D7-k3, D14-k1, D14-k2; handoff/audit-r12-find-d6-s6; handoff/audit-r12-judge-d5d6-late-b), not in this tree; base f452357c -> head. "port" marks a copy driven through `_record_accuracy`, because the original hands the settlement a hand-made pending and so reads flat at both ends.

- #4664 pv_settle.py --surplus 3 (port): booked over planned cost [-0.30, 4.50], 8 of 8 cells off -> [1.0000, 1.0000], 0 of 8. Null --surplus 0: 1.0000 at both.
- #4662 price_settle.py (port), constant draw: 8 of 16 cells off, worst -2.488 % -> 0 of 16. Responsive draw: 15 of 16 cells off at both ends, and the mean moves from +0.633 % to +1.710 %, range [-1.121 %, +3.122 %] to [0, +4.325 %]. The rest is draw that varies inside the interval, which one meter reading cannot show; the base's errors partly cancelled it. Against the exact cost of the interval's average draw the same cells read 15 of 16 -> 0 of 16. Null --interval 15 --phase 0: 0 at both.
- #4662 dst_days.py: kWh in the wrong month 0.7333 -> 0.0000; `total_not_once` 0 at both.
- #4707, #4709 M8-C_physics_money_agreement.py --repo . (port: `_savings_percentage` is gone): `plan_cost_disagreements` 8 -> 0, `savings_pct_disagreements` 22 -> 0. Null `plan_cost_disagreements_null` 0 at both. Its `heat_power` row reads 12 at both; the harness omits the `house` argument production passes.
- #4571 scenario_meter_floor.py: misjudged 2 -> 0. Nulls `both_ok` 1 and `both_low` 0 at both.
- #4552 N-partial-window-extrapolation/detect.py --repo .: instances 0 at both ends, the fix being the base's. Against 740a5e5f, which has it not, 1 -> 0.
- Operation score, `python3 tests/features_cycle.py`, one day at 1 kW, spot 0.5 by night and 1.5 by day, a 3 kW surplus over 10-16 at export 0.3: 100 at e64103d8 -> 0 here. Null, no surplus: 0 at both. A draw moved to the cheap half scores the same with and without the surplus.
- Card editor, `node tests/card.mjs`: the plan's own runs price to the published totals within 0.02 + 0.006 per kWh, the rounding of the rows; the raw import price misses by more than three times that. Null, no solar: the pinned 31.97 is unchanged.
- #4559 P8/detect.py --repo .: instances 15 -> 2. probe.py (port): diverging surfaces 4 -> 0; null --feed-up 0 at both.
- D6-s4-01/pv-surplus-cost pv_plan_cost.py: tile 50.00 -> 5.00 against a planned 5.00; part cover 39.85 -> 18.25 against 18.26. Null, no surplus: 33.74 at both.
- D6-s6-05 narrative_claims.py: solar overstated 17.10 -> 0.00 kWh, weather told falsely 6.00 -> 0.00 kWh.
- Carry, one-zone valved, `cop_flow_carnot=True` (`tests/physics_metamorphic.py` `_flat_solve`): saving +1.6533 -> -0.2640. Null, `cop_flow_carnot=False`: +0.0064 at both.
- Carry, two-zone unvalved: -2.3952 -> -0.1035. With the held state put at the reference's own equilibrium instead, -2.8903. Null, one-zone unvalved: 0.0000 at both.
- The three settlement mutants, `python3 tests/physics_metamorphic.py`: sign flipped, 2 checks fail; start gap dropped, 1; tank COP correction removed, 1. At the base all three pass it.
- `python3 tests/env_drift.py --all <ref>` with `GOLDEN_MODE=drift`: no unclaimed drift over 57 scenarios against f452357c; 3 solver claims and 1 card claim added.
- `python3 tests/structure.py`: `class_excess_loc`, `max_class_loc`, `module_excess_loc` and `functions_cc_over_15` recorded lower, none raised.
- `python3 tests/features_surface.py`, the matrix: 16 pairwise cells of a full product of 5184 (`generality_matrix.generate_covering_array`).
- P2 facts registered in `tests/entities.py`: `savings_percentage`, `pv_covered_price`, `plan_spend`, `adopted_currency_passed`, `meter_floor_rows`.
- Mutation sites (`mutation_table.unpinned_sites` over `inventory()`): 880 unpinned here and 780 at f452357c, against a cap of 779. 118 are this branch's, each killed. For #4700 the drive over the three modules killed 56 of the 73 sites, 10 are triaged equivalent and two went with a redundant guard; the five named in the roster have their own checks.
- `tests/features.py`, `tests/entities.py` and the touched scripts exit 0 at this head but for the one red named below; `tests/stress.py` is left to CI.

## Architecture score

`python3 tools/audit/archscore/score.py --diff f452357c`: dS +0.0040 IMPROVES.

## Unpinned sites

Added by this branch. Each is killed by a check in this diff's suites, driven one mutant at a time on a copy; the sites the drive proved equivalent are triaged under `tests/mutation_ledger/survivor_triage/` and are not listed.

- custom_components/heatpump_optimizer/config_flow.py:3397 BOOLOP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3885 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:2937 BOOLOP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:2937 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:2940 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9669 BOOLOP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9905 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9905 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9936 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/currency.py:95 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/grid_fee.py:424 RETURN_DEL: killed, pinned by `mutation-autofix`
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
- custom_components/heatpump_optimizer/plan_slots.py:54 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/plan_slots.py:56 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/plan_slots.py:70 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/plan_slots.py:75 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/plan_slots.py:84 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/plan_slots.py:86 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:126 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND*2: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:130 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:153 CLAMP_DROP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:156 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:175 GUARD_OFF: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:179 CMP_BOUND: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pv.py:180 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:506 BOOLOP: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:508 RETURN_DEL: killed, pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:801 RETURN_DEL: killed, pinned by `mutation-autofix`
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

Added by the stack below this branch, not driven here; its own pull requests answer them.

- custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/assistant.py:472 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/assistant.py:472 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/assistant.py:472 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/assistant.py:474 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/assistant.py:597 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/assistant.py:641 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/assistant_flow.py:232 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:446 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:451 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:454 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:459 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:470 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:906 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:906 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:908 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:2306 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:2312 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:2442 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:2778 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:2783 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3360 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3640 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3658 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3661 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3690 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3697 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3912 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3912 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3914 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3967 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:538 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:996 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:996 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:1001 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:1243 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:1649 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:1655 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:2932 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:5085 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:5085 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:5100 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:5100 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:5100 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:5103 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:6679 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:8885 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:8891 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:8891 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:8989 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9119 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9232 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9234 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9401 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:10292 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:10351 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:90 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:91 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:94 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:95 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:95 CMP_BOUND*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:96 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:98 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:103 CMP_BOUND*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:103 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:211 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_learning.py:388 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_learning.py:390 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_learning.py:502 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_learning.py:523 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_learning.py:546 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_learning.py:585 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_switch.py:669 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_switch.py:685 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:424 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:433 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:433 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:438 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:453 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:455 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:455 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:460 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/flow_lift.py:154 CMP_BOUND*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:82 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:82 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:95 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:95 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:100 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:109 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:111 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:113 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:115 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:123 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:123 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:125 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/grid_fee.py:110 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/inputs.py:944 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/inputs.py:960 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/inputs.py:961 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/inputs.py:964 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/issues.py:48 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/issues.py:102 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/issues.py:107 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/issues.py:108 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/issues.py:141 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/number_restore.py:76 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/number_restore.py:76 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/price_model.py:1000 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pump_arbiter.py:374 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pump_arbiter.py:1892 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pump_signals.py:214 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pump_signals.py:216 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pump_signals.py:216 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pump_signals.py:218 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pump_signals.py:219 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quick_setup.py:188 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quick_setup.py:192 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quick_setup.py:194 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quick_setup.py:197 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quiet_windows.py:761 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quiet_windows.py:761 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quiet_windows.py:776 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quiet_windows.py:784 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/room_record.py:67 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/room_record.py:139 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/room_record.py:139 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/room_record.py:146 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/room_source.py:718 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:174 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:205 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:276 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:277 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:378 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:666 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:666 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:485 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:501 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:983 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:984 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:1046 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:1060 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:1069 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:1399 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:1485 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/setpoint_check.py:229 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:154 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:156 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:160 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:174 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:181 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:206 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:208 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:210 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/solve_gate.py:122 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/solve_gate.py:242 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/solve_gate.py:248 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/solve_gate.py:251 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:217 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:223 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:232 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:974 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:976 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:979 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:982 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:1254 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:1326 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:1329 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:1380 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/thermal_model.py:646 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/topology.py:905 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:30 CONST: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:44 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:44 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:89 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:91 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:95 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:97 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:101 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:103 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:107 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:109 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:113 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:120 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:122 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:124 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:128 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:132 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:135 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:143 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:143 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:146 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:146 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:146 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:148 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:153 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:155 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:158 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:160 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:162 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:163 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:166 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:168 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:170 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:172 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:181 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:185 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:191 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:193 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:195 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:200 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:208 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:208 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:210 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:212 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:227 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:230 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:232 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:234 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:234 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:241 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:249 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:251 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:251 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:275 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:287 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:300 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:302 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:304 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:306 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:336 RETURN_DEL: pinned by `mutation-autofix`

## Red checks

- `tests / mutation` and the check `the unpinned total may only fall` in `tests/entities.py`: 880 unpinned sites against the cap of 779, 780 of them at f452357c before this branch.
- `tests / fast`, the check `R12 N-log-flood barrier owners` in `tests/entities.py`: `price_model.series_error` calls `prices_from_entity_state` with no owner. Inherited from handoff/r12-batch-b; this diff changes no line of `price_model.py`. `mutation-autofix` records the pins; `ci_predict.py --only mutation` is the cheaper detector.

Red in the history of the stacked base only, at commits of the stacked pull requests, not of this branch's own. Their cause and detector are answered in those pull requests; this diff adds none of them:
- `arch-score / arch-score` at dba91e16, e8f3eaaa
- `gate` at 03d67b19, 097cb2df, 0b5224e6
- `governance / instrument-self-tests` at 30cde02f, b779d7ff
- `governance / policy-docs` at 84c8c3bf, 8dfa1a74, f69199b5
- `governance / wave-script` at 30cde02f, c70ca3d1, ffe2a716
- `pr-contract / pr-contract` at 03d67b19, e3bcf5b8, ffe2a716
- `tests / closures` at 03d67b19, 3fc2b8a5, e3bcf5b8
- `tests / fast (3.14, 1/4)` at 24dbb3de, 5d68aa9b, 8b2ac212
- `tests / fast (3.14, 2/4)` at 0b5224e6, 24dbb3de, 5d68aa9b
- `tests / fast (3.14, 3/4)` at 211b9612, 24dbb3de, 5d68aa9b
- `tests / fast (3.14, 4/4)` at 24dbb3de, ab8f1d38
- `tests / mutation` at 03d67b19, 097cb2df, 0b5224e6
- `tests / mutation-autofix` at 097cb2df, 8b2ac212
- `tests / nightly-status` at 24dbb3de, 30cde02f, 3e7dd8f4
- `tests / replay` at 8b2ac212
- `tests / typing` at 24dbb3de

For `arch-score / arch-score`, `score.py --diff` reads IMPROVES at this head against f452357c (dS +0.0040).

## Approval

No approval is recorded here. This branch changes no policy file; `dev/governance/dimensions/D15.md` differs from main only through the stack (#4909), and tvofi's review of that pull request is where it is approved.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
