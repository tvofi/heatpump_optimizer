Design review: revise 4bfadb30cd1ef69c2548352ded8a5bf5406ae7ba class-open

Reviewed from a detached worktree at 4bfadb30cd1ef69c2548352ded8a5bf5406ae7ba; code read at base 884ac91c80b41cb9b7d40d73830bf97e43f94684. Every anchor cited in the note resolves at the base (ledger.py:417/516/559/763, coordinator.py:7881/9852/9240, config_flow.py:1580/2723, price_model.py:832/849, currency.py:49, payload.py:283, sensor.py:526, card Legend :11871, tests/features.py:22300, docs/dashboard-card.md:677). Sibling designs in flight (step 5): of the 101 `design/*` refs, the ones naming the savings accounting are R11-SEAM-money (#3726), r11-d12-wood-plant (#4147) and r11-owner-wood-cost-saving (#4067), and all three have merged; none is open on this seam. vacuous_probe.py was not run, because there is no code at this head.

## Revise points

1. design.md:121-136 (§5 matrix): `blocked 4bfadb30cd class-open: axis d12 unenumerated`. The scenario row reprices lines whose kWh depend on four reachable axes that have no row:
   - **buffer tank present/absent.** `stored_kw_th` comes from the buffer/slab state (optimizer.py:1019), and §3:73 prices stored heat at the scenario actual's mean price.
   - **power sensor absent.** `_accumulate_energy` uses `actual = planned_total` (coordinator.py:10041-10043), so calibration reads 1.0 and the scenario prices the plan's kWh.
   - **cooling mode / season.** It is not stated whether the primary books in cooling; the scenario must follow it.
   - **immersion/resistive heater present.** These lines are inside `actual_kwh` (ledger.py:435) and are now repriced at the scenario price.

   Fix: add one matrix row per axis, give each a behaviour ("follows the primary" where it does) and a test row in §6. Dismiss mixing valve, emitter and control surface explicitly as no-pricing-input (the note dismisses only layout, emitter and era at :138).
2. design.md:34 vs :39 and :47 (`architecture-unsound`, brief conflict). The note says no key uses a "what-if" name, but the value of scenario-source is nuclear-whatif. The brief requires names, keys and strings that cannot be confused with the existing what-if feature (const.py, coordinator.py, R11-D4-WHATIF-REFUSED-TEXT). Fix: name the source value by what it is (for example, external scenario integration). The integration's domain then appears only as the selector's domain filter and in the label that describes what it provides.
3. design.md:19 and :163 (`architecture-unsound`, step 1 one owner per concern). The note moves the body of the primary `savings_months` row out of `MonthlyLedger` into the scenario module "where both rows share it". The tab's own savings definition would then be owned by an optional feature's module, and the primary path would import it with the option off. Fix: move the shared row body into a module-level function owned by the savings accounting (in ledger.py beside `savings_months`, or a neutrally named savings-row leaf). The scenario module calls that function and does not own it. The class_excess_loc payment still holds.

## Decisions routed (not revise points)

- decision: owner. The owner asked for hypothetical savings "for each month". The tree keeps monthly aggregates only (ledger.py:417; note §1), so the design shows the column only from the moment the option is enabled. Months before that stay empty, even where ha-nuclear-whatif publishes a 60-day backfill. Alternative 1 (§4), a per-interval store, would reach back further and was rejected on D9 cost. The owner rules on which one, before a fixer is dispatched.
- decision: owner. §3:78 extrapolates a **closed** month booked at partial coverage (≥0.5) to the full month, flagged scenario-estimated. The primary extrapolates only the open month (`coverage_factor`, ledger.py:186). Accepting estimated closed-month values is a product choice.

## Notes for the fixer

- §3:78: state how scenario-coverage composes with the open month's `coverage_factor` (divide by coverage to settled hours, then the same ×factor as the primary), and test the open-month case separately from the closed-month case. Carry: R11-OWNER-SCENARIO-SAVINGS (item N1)
- §3:84 and :91: the new card key show-scenario-savings must not render in the card editor or any card page while rows carry no scenario keys, or the "every rendered card page" null control moves. card.mjs should assert it. Carry: R11-OWNER-SCENARIO-SAVINGS (item N2)
- §3:80: justify the sensor attribute as the card's carrier of label and status, since the owner did not ask for a sensor surface, or carry the label and status on the rows instead. Carry: R11-OWNER-SCENARIO-SAVINGS (item N3)
- §3:89: `freeze_month_report` publishes every non-reason line as `billed` (ledger.py:791), so the prefix skip is load-bearing for the receipt null control. Pin it with a test that fails when the skip is removed. It is already a listed mutation target. Carry: R11-OWNER-SCENARIO-SAVINGS (item N4)

Step 6 (cost): about 12 hot files plus 6 translations. The roster entry has no group size to compare against, so cost was not judged against one.

Token count: reported on refs/heads/tokens/design-reviewer-r11-owner-scenario-savings.
