Fix review: blocked 24f868b24820a04685caf64474847012704322b1 mutation-vacuous: scenario_savings.py:665 _month_coverage BOOLOP and->or, scenario_savings.py:669 _month_coverage BOOLOP or->and, scenario_offer.py:258 async_maybe_offer_external_integration GUARD_OFF, scenario_savings.py:196 _resolve_entity_price GUARD_OFF (looks equivalent)

bus-nonce: 0705be6a38af62a54412de0c62c30614

First review round at this head as far as the PR shows (no earlier verdict in its comments).

## Block

1. **mutation-vacuous (#4700).** The PR closes #4700, which names four surviving targeted mutants. Three now die. The fourth, "the `_month_coverage` bool-op (L657)", still survives at this head.
   - `custom_components/heatpump_optimizer/scenario_savings.py:665`, `eligible_h > 0 and key == open_m` to `or`: green under `features_surface.py`, `config_flow_steps.py` and `finite_boundary.py`, the drivers #4700 names. It is L657 at the finding's baseline 20d2f3a9.
   - It is not equivalent. A closed month with 10 settled, 5 eligible and 5 scenario hours has coverage 0.5 at the head and 1.0 under the mutant (`ev/coverage_probe.txt`), and that figure scales the published monthly scenario amounts.
   - Cause: the new check `R12-SCEN-PIN-2` drives settled 10, eligible 5, scenario 20, where `min(1.0, ...)` clamps both denominators to 1.0. Scenario hours below the eligible hours (for example 5) separate the arms.
   - `custom_components/heatpump_optimizer/scenario_savings.py:669`, `other_basis or denom <= 0` to `and`: also green under the same three drivers. Under the mutant a month with zero settled hours divides by zero.
   - The finder's own `M5_pin.py --arm unpinned --k 5` sample leaves 2 of 15 alive at the head, both at sites #4700 names:
     - `custom_components/heatpump_optimizer/scenario_offer.py:258`, the `_external_installed` guard. Without it the repair notice offering `nuclear_whatif` is raised on an install that does not have it. It survives `config_flow_steps.py`, `features_surface.py` and `entities.py`. The new check pins `_external_installed` itself, not this caller.
     - `custom_components/heatpump_optimizer/scenario_savings.py:196`, `if entity_state is None`. By reading, this is equivalent: a None state has no attributes and reaches the same return at L201. It is owed a triage row, not a test.
2. **class-open (#4708): wood_fuel.py:_scan_wood_night, dhw_planner.py:_plan_dhw_min_cost, optimizer.py:row_cost.** The issue's own rule, `M8-C --list` for `seams_heat_price`, returns 4 sites at the head. One is the owner, `heat_price.raw_heat_prices`. The other three are neither in the diff nor dispositioned in the body, which quotes only the count.
   - `wood_fuel.py:288` is a live divergence, not only a listing. It computes `finite_float(prices[i], 0.0) / cop` and compares it with the wood price. A missing or NaN price becomes free pump heat, so `_scan_wood_night` returns `expensive_next=True`, the same answer as for a known cheap pump, where the owner returns `None` (`ev/wood_night_probe.txt`). The PR moved `cheaper_steps`, in the same file, off exactly this pattern.
   - Route it through `heat_price.raw_heat_prices`, skipping `None`. The other two look like objective terms of a solve and may only need a stated disposition.
3. **class-open (#4700): the ledger rule.** `M5_pin.py --list-unpinned` over the issue's four modules reads 141 sites at the merge base and 135 at the head (scenario_savings 78 to 76, scenario_offer 32 to 28, room_source 31 to 31, process_plant 0). #4700 asks for each to reach a pin or a triage verdict. The body gives only the "before patch" reading, and its "none left" is about sites the diff adds. Many of these now die in the new checks, so `mutation_table.py --pin-killed` should record most of them; the rest need a pin, a triage or a stated residue. Otherwise the PR should not close #4700.

## Findings

- `scenario_offer._extract_series` scales recorder rows by the metadata unit, but Home Assistant's `statistics_during_period` with no requested units returns them in the live state's unit. After a unit change on the source entity the two differ: 0 °C stored under a °C statistic whose entity now shows °F comes back as 32.0 and is read as 32 °C; 1500 Wh shown in kWh comes back as 1.5 and is read as 0.0015 kWh. Same at the base and the head, so this PR did not introduce it (`ev/ha_display_unit_probe.txt`, run on the installed Home Assistant converter; `ev/extract_probe.txt`). I read the caller's `state_unit` code but did not drive a full recorder. Carry: #4732

## Evidence

- Finder's harnesses (`refs/heads/r12pre/find/D7-k3` 1d6300f8, sha1s as the body quotes), merge base 7aaeca63 to head:
  - RESULT M5_currency_owners: inline_copies 3 to 0, shared_helper_callers 0 to 3, disagreements 0 to 0.
  - RESULT M8-C: seams_heat_price 6 to 4, source_label_disagreements 3 to 0, null 0 to 0.
  - RESULT M8-B: disagreements_unit 12 and disagreements_hybrid_cost 2 at the base. Unmodified, it stops at the head on the deleted `hybrid_source._finite`, as the body says. With that one name aliased to `finite_float` (my edit, not the finder's file) it reads 0 and 0.
  - RESULT M5_pin --arm unpinned: unpinned_survivors=2 of 15 driven at the head (`ev/M5_pin_arm_head.txt`). The issue's baseline reading is 11 of 16; I did not re-run that arm at the merge base. `entities.py` was already red in the harness's copy, which the harness reports and allows for.
- My mutants (own driver, exact-text swaps in private copies, null control green): all 12 on #4701, #4702, #4705, #4708 were killed; on #4700, 6 of 8 were killed and the 2 in the first line survived (`ev/m1.log`, `ev/m2.log`, `ev/m3.log`). `book-gate-off` died by a crash rather than a named check; its two single-condition variants died in `R12-SCEN-PIN-1`.
- Kernels: `features_model.py` and `wood_advisor.py` are green on SkylakeX, Haswell, Sandybridge and Nehalem (`ev/kernels.txt`).
- Claims: no golden or claim file is in the diff. `env_drift.py --all` against the merge base: `NO UNCLAIMED DRIFT: 57 scenario(s)`, `NO STALE FIXTURE: 57` (`ev/env_drift.txt`).
- `VERSION`, the manifest, `RELEASE_NOTES.md`, every `*_budgets.json` and `tests/closures.json` are untouched. `structure.py` passes.
- Architecture score: `dS +0.0000 NULL` against the merge base, and for the head merged into origin/main a1e68564. `--diff origin/main` from the bare head now prints `dS -1.3570 WORSENS`; that is main's newer commits, not this PR.
- The `scenario_savings.py:145` equivalence triage holds: near 1.0 the subtraction is exact and 1e-12 is not a multiple of 2**-53.
- Merge: `git merge-tree --write-tree origin/main` is clean at a1e68564 and at 352b31b6, the tip when this was written.
- CI: `classify` last printed `WAIT ... pending: gate red: none`. The block does not depend on it.
- Not re-derived: the body's 38-script scoped gate, the typing figures, the repository-wide 648 and 654 unpinned counts, and its `mutant_run.py` PROOF lines (my own mutants cover the same lines).
- `review_packet.py render` refused `head-ready` because its classify needs GraphQL, which this seat lacks; the packet was still written.
