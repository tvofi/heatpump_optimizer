The owner's ruling of 2026-12-02 (tvofi) reverts the 2026-11-04 rule. Firewood's cost is now subtracted from the saving: the planned saving subtracts the horizon's forecast wood heat, and the monthly saving subtracts each settled interval's detector wood heat. Both are priced at the configured firewood price per kWh of useful heat, labelled `estimated`, and that label replaces the old "firewood's cost is not counted" note.

This head builds the approved design (design/r11-owner-wood-cost-saving c7ec348cd43c; its review, design-verdict d066bf9f06, approves it) as one part. It takes the **third case of the design's section 7**, under the orchestrator's ruling of 2026-12-03T10:24Z: the per-source fuel interface is built now with wood as its first supplier, and R11-OUTSIDE-HYBRID-SOURCE part 4 plugs in later.

The interface has three faces:
- **Planned:** `optimizer._planned_fuel_sek` takes a `heat_kw` per supplier. It feeds `OptimizationResult`'s per-source fuel and is subtracted at both saving sites. It never enters the objective or `predicted_cost`.
- **Realised:** the pending snapshot carries `fuel` as `{source: [kW, cost]}` (`wood_fuel.wood_settlement`, one detector read). The ledger books it as `FUEL_LINE_PREFIX` lines and per-source `UNPRICED_META_SUFFIX` hours.
- **Refill:** wood declares no refill cap (design section 4).

This seat resumed the prior dispatch's step chain at afd3f4ff7e, fast-forward only, and added the commits after it:
- **Verdict note w9:** the price also requires the external-heat detector to be on. With the detector off, every interval books as unpriced and the row reads `not_counted`.
- **Months booked before the fuel line existed** (no `FUEL_BASIS_META`): on a wood house these state no saving, where they read `estimated` with no firewood charged at afd3f4ff7e.
- **Three old wood-calibration checks** in `tests/features.py` now carry a wood snapshot, at the frozen line count. One of them now expects the pre-line month to state no saving.
- **The surface seam** pins the w9 term with a coil house and adds the wood floor's M1 grid.
- **`class_excess_loc` re-recorded** 17086 -> 17092.

The brief's carries:
- **Carry 0** (r11-seam-solver-coopt, item 1dbaf4b7): a term added to the published objective outside `objective` would rank the descent arms on one value and publish another. Re-measured at the merge base 69c36b44489d:
  - `arm_through` and `_lowest_arm` are absent there (`grep -rn "arm_through\|_lowest_arm" custom_components/` prints nothing), because that group is unmerged.
  - The firewood fuel enters no objective at all. It is subtracted from `predicted_savings` after the solve.
  - features_plan's "a priced wood forecast lowers the planned saving by price x forecast wood kWh, and the plan, its cost and its objective are the unpriced plan's" shows the published objective equal, bit for bit, with and without a price.
- **Carry 1** (the approved design and the orchestrator's 2026-12-03T10:24Z ruling): built as one part, the third case of the design's section 7, as stated above.


## Head

`103751f5df5d7be88048944b9a315f230a5f1a67` merges the authored code head `b13c6c2b1d14df1d2ba4b4491f9c723f3fc854c3`.

b13c6c2b1d14df1d2ba4b4491f9c723f3fc854c3. Merge base 6c57eb2ee620 (origin/main), stamped 2026-12-04T03:40Z. The fixer's handoff was 2b2dad0cbdf69047ecf0f4892bcb8a740fc93073, measured against origin/main e648b60aaeb6 at 2026-12-04T02:56Z. Three commits on top of it, from the update seat:
- dd9816da70 merges the pull request's head 72fcdd6784 (mutation-autofix's `ci: pin killed mutants`). Seven pin records were added on both sides with different drivers (add/add); each keeps the handoff's record. Two autofix records are dropped, because their `old` text calls `_finite`, which this head deletes: `ledger.py/_finite.BOOLOP.dab48928` and `ledger.py/MonthlyLedger._book_fuel.GUARD_OFF.391611c2`.
- 6ed50415ca merges origin/main 6c57eb2ee620. Without the merge drivers, `ci_predict.py` printed `governance / wave-script AGREEMENT UNMERGED`.
- b13c6c2b1d re-records `class_excess_loc` 17091 -> 17090, because main's own change moved the row by -1. With that, `tests/structure.py` exits 0. `ci_predict.py --base origin/main` printed `no closures, fast, governance or instrument red predicted against 6c57eb2ee620`.

This repair pass adds four commits on top of 1770cd9de831:
- **The comment ratchet's long unit is split.** The wood floor's comment in `tests/features_surface.py` is now four sentences, each under 40 words.
- **Ledger coercion.** The ledger's grid fee and fuel-entry checks now read `const.finite_float`, the coercion `ledger.py` already imports. Its local copy `_finite` is deleted. `class_excess_loc` is re-recorded 17092 -> 17091.
- **Stale pin dropped.** The fee line's main-side BOOLOP pin (`observe_spot_and_settle_savings.BOOLOP.81ee8fec`) named a site the inventory no longer generates, so it is removed.
- **Mutation pins.** The diff's 21 mutation sites are pinned, with three new checks for the sites that survived.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd "bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py && PYTHONPATH=tests/hastub python3 tests/features_plan.py'"` runs the NULL mutant first; it printed `SURVIVED NULL`. Each spec mutant below replaces one production line or expression of the fix, and each was measured at 89ea39b7f1e0:
- `KILLED planned_product`: `_planned_fuel_sek`'s product becomes 0.0.
- `KILLED snapshot_wood_kw`: `wood_settlement` books 0.0 kW.
- `KILLED ledger_wood_booking`: `_book_fuel`'s `self.add` is removed.
- `KILLED saving_wood_cost_branch`: `saving_wood_cost` always returns `"estimated"`.
- `KILLED w9_detector_off_books_unpriced`: `if not heating and _detecting(config)` becomes `if not heating`.
- `KILLED pre_line_month_withheld`: the `wood_configured and FUEL_BASIS_META not in meta` clause is removed.
- `KILLED pre_line_basis_stamp`: the `FUEL_BASIS_META` stamp never fires.
- `KILLED floor_max` (cmd features_surface alone): `max(1.0, measured)` becomes `measured`.
- `KILLED w9_price_needs_detector` (cmd features_surface alone): `and _detecting(config)` is dropped from `wood_fuel_sek_per_kwh`.

At this head, `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 4 --scripts tests/features_surface.py,tests/features_plan.py,tests/guard_pins.py,tests/typing_ruler.py,tests/manual_plan.py,tests/plan_view.py,tests/wood_advisor.py` drove the 21 diff-added sites. Its null control `ledger.py:40 NULL_COMMENT` survived every driver in play. It printed `PIN KILLED: 18 pinned, 3 left unpinned`, and each pin is a `tests/mutation_ledger/killed_by/` record in this diff.

Three sites survived, and each now has a killing check in `tests/features_surface.py`:
- `ledger.py:221 CMP_BOUND`: "savings_pct omits the figure at a baseline of exactly 0.01 SEK and states it just above".
- `ledger.py:452 BOOLOP`: "a fuel entry with only one of kW and price finite books no fuel line, only unpriced hours". Under `or`, the entry `[2.0, None]` reaches `kw_th * dt * cost` and raises.
- `wood_fuel.py:661 GUARD_OFF`: "a house without wood publishes no firewood price key, and a wood house publishes it". The check asserts its precondition, `not wood_furnace_on({})`.

The same command, re-run with `--scripts tests/features_surface.py,tests/typing_ruler.py,tests/guard_pins.py`, printed `PIN KILLED: 3 pinned, 0 left unpinned`, each `killed by tests/features_surface.py`.

The driver set is narrowed because the default set did not finish here. It ran 2 h, the background cap, and was stopped with no verdict, because its baselines alone took `tests/features.py` 1033 s and `tests/entities.py` 918 s on this 4-core host. A kill by any recorded driver is a valid pin. No survivor is left to the slower drivers.

## Unpinned sites

none: the pin run above printed `0 left unpinned` against the ratchet base 180261f94a32, at `1053 unpinned site(s) of 8760 candidate sites, 1050 at the ratchet base` before its last drive. The 1050 base sites are not this diff's.

## Null control

- **A house without wood keeps today's saving bit for bit.** features_surface's no-wood month (`wood_heated` None) gains no fuel line, no fuel meta and no `saving_wood_cost`/`fuel_sek` key. Its saving equals the unchanged arithmetic.
- **The no-wood `coord_*` goldens are byte-identical**; `tests/env_drift.py --all 69c36b44489d` printed only the claimed `coord_all_features` move.
- **The unpriced or unforeseen plan:** features_plan's no-forecast and all-zero-forecast solves at a price have empty fuel and a saving equal to the unpriced solve's. The priced solve's schedules, `predicted_cost` and objective equal the unpriced one's.
- **The detector-on null of w9:** the same house detecting, with no fire, states its saving as `estimated`.
- **The pre-line null:** the same month on a house without wood keeps its saving and gains no wood key.


## Figures

- **Scoped gate:** `python3 tests/closure.py select --diff 180261f94a3212996580a1c5b39755ccaf406769 --workdir <dir>` printed `MODE: SCOPED -- 33 script(s) run, 5 scoped out`.
  - Every `scope.run` script ran at this head with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift GOLDEN_REF=180261f94a32`, four in parallel, and 32 exited 0.
  - `tests/stress.py` exited 1 in that parallel run, with two CPU-ratio checks: "its report costs less than one reference solve" (76.2 ms vs 34.1 ms) and the sweep's 53.79x against its 52.44x budget.
  - Re-run alone on the idle host, it printed `ALL 122 STRESS CHECKS PASSED`, exit 0. The parallel run's three neighbours shared the four cores that `stress.py` uses as its own ruler.
- **Comment ratchet:** `python3 tests/doc_claims.py` printed `ALL 449 checks PASSED`. At 1770cd9de831 it printed `1 of 449 checks FAILED` (`REFUSE tests/features_surface.py: long units 0 -> 1`), its null control.
- **Seam script:** `PYTHONPATH=tests/hastub python3 tests/features_surface.py` printed `ALL 520 FEATURE CHECKS (surface) PASSED`. That is 517 plus the three survivor checks.
- **Harness:** `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_wood_cost_saving.py` (sha1 2a1df62eb512daddf6b4aba13c55955228c9b642) exited 0 at this head. Its RESULT lines are unchanged from 89ea39b7f1e0:
  - `plan space.drop: ok drop 3.552632 price*kWh 3.552632 (kWh 9.000, price 0.394737)` and `space.doubled: ok drop x2 7.105263 vs 2x 7.105263`.
  - `space.plan_unmoved: ok objective 15.756973297359364 vs 15.756973297359364`, and the same four on the DHW path.
  - `ledger wood_line: ok line {'kwh': 18.75, 'sek': 7.401315789473684}`.
  - `design_condition_counterexample b=0.8 u=0.2 o=0.2: floor 24.00 uncal 24.00 raw 0.00`.
  - At the merge base the harness exits 1 (`AttributeError: ... 'wood_fuel_sek_per_kwh'`), because the base has no fuel path.
- **Structure:** `python3 tests/structure.py` at this head printed `class_excess_loc=17091`, `max_class_loc=7631` and `module_excess_loc=21836`.
- **Architecture score:** `python3 tools/audit/archscore/score.py --diff 180261f94a3212996580a1c5b39755ccaf406769` printed `Architecture score: dS +0.0000 NULL`. `score.py --diff 1770cd9de831f8ee5cf8cacbeca54eff604fb184 HEAD` (this pass alone) printed `dS +0.0000 NULL`.
- **Replay:** `tests/replay.py --fixture <tree>/tests/replay/synthetic-dhw-only.json` ran on one host, alternating base, head, base, head, with nothing else running. Base is `git archive 180261f94a32`, head this tree.

  | run | ruler | cpu_ratio | budget |
  |---|---|---|---|
  | base 1 | ref28 | 2.518 | 2.022 |
  | head 1 | ref31 | 2.687 | 2.084 |
  | base 2 | ref31 | 2.256 | 2.084 |
  | head 2 | ref28 | 2.396 | 2.022 |

  All four runs print `FAIL synthetic-dhw-only.json: cycle_cost`, and each also has `loop_cpu_ratio` over 0.1527.
- `python3 tools/audit/seat/merge_train.py owed-reds` printed the owed set used under `## Red checks`.

## Red checks

- `tests / fast (3.14, 2/4)`: `tests/doc_claims.py`'s comment ratchet refused one long unit in `tests/features_surface.py`. Fixed in this pass: the comment is split, and the script prints `ALL 449 checks PASSED`. The cheaper detector already exists and costs 40 s locally: `tests/doc_claims.py` is in this diff's `scope.run`. Process state (b): the comment landed in efe88ff059, after the last scoped gate run that included `doc_claims.py`, and no later run re-executed it. No new countermeasure: the fixer contract already requires the scoped gate on the handoff head.
- `tests / mutation`: CI refused 22 diff-added unpinned sites (`MUTATION TABLE REFUSED -- 1072 unpinned site(s) against 1050`). Fixed in this pass: 21 sites remain after the fee line's change, and all 21 are pinned (`## Mutation proof`). The cheaper detector already exists: `mutation_table.py --pin-killed`, which `fixer.md` step 2 owes before the handoff. Its seam-driver run cost 15 min on this host. Process state (b): the prior pass left the sites to the CI lane. No new countermeasure: the contract already names this step.
- `budget-raise-gate / budget-raise-gate`: red by design until a decisive review at the head. The approval is the check, so no cheaper detector exists. The remaining raises and every payment tried are under `## Raise justification`. The `max_class_loc` raise has no payment that improves the architecture, which is recorded there too.
- `tests / replay`: this diff does not cause it. The merge base fails the same fixture on the same host (cpu_ratio 2.518 and 2.256 against their budgets; `## Figures`), so the regression is on main and is R11-HOTFIX-SOLVE-COST's to fix. The head read 6.7% and 6.2% above the adjacent base run in both pairs. That is inside the base's own run-to-run spread of 11.6% (2.518 vs 2.256), so two pairs do not separate the diff from noise. `tests / replay` is not in the owed set `merge_train.py owed-reds` prints.

## Raise justification

The budgets at this head, against the merge base's `tests/structure_budgets.json` (origin/main 6c57eb2ee620), are:
- `class_excess_loc` 17045 -> 17090.
- `max_class_loc` 7630 -> 7631.
- `module_excess_loc` 21797 -> 21835.

They are raised under mandate 6893738184 (tvofi, scope all, from 2026-11-15T11:38Z until 2026-12-15T12:00Z). Each class's and module's excess was measured by its span past `GOD_CLASS_LOC_LIMIT` 300 and `MODULE_LOC_LIMIT` 2000, at the base and at this head.

Payments tried: five in all, two taken, each listed under the raise it addresses with its measured outcome.

- **`class_excess_loc` +45**, made of MonthlyLedger +37, HeatPumpOptimizer +7 and the coordinator class +1. MonthlyLedger holds the fuel booking (`_book_fuel`), the row's fuel columns (`_fuel_columns`) and the pre-line basis stamp. HeatPumpOptimizer holds one fuel line at each of its two saving sites and the `fuel_cost` field it passes to `_build_result`. Payments tried:
  - Taken in this pass: the fee line and `_book_fuel`'s check now read `const.finite_float`, and `_finite`'s copy of it is deleted. That moved 17092 -> 17091. `score.py --diff HEAD~1 HEAD` on that commit printed `Architecture score: dS +0.0000 NULL`.
  - Taken in the prior pass: the four functions that crossed complexity 15 were brought back under it, and the redundant guard in the defrost-flag listener was dropped.
  - Not taken: moving `_fuel_columns` or `_book_fuel` to module level. That is code moved to a path this row does not measure, which `fixer.md` step 17 refuses.
  - Not taken: folding the basis stamp into `REFERENCE_BASIS`. A bump withholds every house's months, the no-wood null included.
  - Not taken: inferring the basis from a fuel line's presence. A priced month with no fire books no line, and would read `not_counted`.
- **`max_class_loc` +1**: the coordinator class gains two lines and loses one. It gains `fuel_sek_per_kwh` on the solve's `ForecastSeries` and the payload's price merge `data.update(wood_fuel_price(...))`. It loses one line of the defrost-flag listener. The payment tried:
  - At faa1de042661, the saving's price moved into the `wood_fuel` view that `wood_fuel_from_parts` builds. That deleted `wood_fuel_price` and the coordinator's merge line.
  - It measured `max_class_loc` 7630 (the raise gone), `class_excess_loc` 17091 and `module_excess_loc` 21834. `score.py --diff 180261f94a32` printed `Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2475 -> 2474`).
  - Not taken: `tests/golden.py` printed `STALE coord_all_features` with `sensors.space_heating_plan.extra_state_attributes.wood_fuel.saving_sek_per_kwh` and the same path under `dhw_heating_plan`. The two planning sensors publish that view whole, so the move would add a second firewood price beside `sek_per_kwh` on two entities. The design does not include that user-facing attribute, and the move's code gain is one line. The commit was reverted before the handoff.
- **`module_excess_loc` +38**, made of optimizer.py +30, coordinator.py +5 and sensor.py +3.
  - optimizer.py holds `_planned_fuel_sek`, the `fuel_cost` and `fuel_sek_per_kwh` fields with their comments, and the two saving sites. coordinator.py holds four imported names and the class's +1. sensor.py holds the `saving_wood_cost` attribute.
  - The payment tried is the one above, at faa1de042661: it read 21834, not taken for the same reason.
  - Not taken: computing the planned fuel inside `_build_result`. The saving is logged before the builder runs, so each solve would compute the fuel twice.

Architecture score: dS +0.0000 NULL (`score.py --diff 6c57eb2ee620db3000a8732ba3af5a8645a89745` at b13c6c2b1d; the fixer's run at 2b2dad0cbd against 180261f94a32 printed the same, before this pass's payments and after them).

## Forward-carry

- R11-OUTSIDE-HYBRID-SOURCE part 4 plugs into this interface:
  - Its planned heat enters `_planned_fuel_sek`'s `heat_kw` dictionary.
  - Its settled heat and cost enter the snapshot's `fuel` as `{source: [kW, cost]}`.
  - Its unpriced hours book as `<source>_unpriced_hours`.
  - Its refill cap is the refill face's first supplier, since wood declares none.

  `FUEL_BASIS_META` is stamped only for a wood house's snapshot, so a hybrid month that predates the hybrid line needs its own basis. Hybrid D7's refusal of the hybrid mode together with the wood furnace group (design note w6a) cannot be pinned here: the hybrid mode does not exist at 69c36b44489d. Part 4 pins it in `tests/config_flow_steps.py` when it lands the mode. Carry: R11-OUTSIDE-HYBRID-SOURCE
- Design M2 is not executed: its trigger is the median wood-interval ratio against the wood-free ratio on the owner's own ledger. That read needs the owner's store, which no cloud seat holds. The floor is kept on the design's argument, and arm floor measures it on the synthetic grid in the tree. Carry: dismissed: M2 reads only the owner's local store, and the design routes its trigger to the designer, not to a fixer
- The design's M1 condition "floor <= raw wherever u >= |b - 1|" is false at b=0.8, u=0.2, o=0.2 (floor error 24.00 against raw 0.00, harness line `design_condition_counterexample`). The condition that holds is u - o >= |b - 1|. The harness and the features_surface check assert that condition, so no later stage reads the wrong one. Carry: dismissed: corrected in the tree where it is measured; the design is closed

## Friction

- dispatch-resume: stale: this seat's PROMPT.md (82d4aadcf476) named head 69c36b44489d and no step ref. Its `handoff-wip/r11-owner-wood-cost-saving` already held the prior dispatch's chain at afd3f4ff7e, which merges that same head. The seat built the group a second time before its fast-forward push refused, and then resumed the chain. Carry: dismissed: recorded for the orchestrator's round-end friction count; the step ref is the resume point the brief already names
- handoff-wip-stale: stale: `handoff-wip/r11-owner-wood-cost-saving` still held the prior pass's resolved BLOCKED commit f9f2043d9492, which is not an ancestor of the pull request's head. Deleting the ref was refused. Each step was therefore pushed as a two-parent wrapper commit, its tree the step's and its parents the previous tip and the step, so every push fast-forwards. Carry: dismissed: recorded for the orchestrator's round-end friction count; the code head is the plain chain on `handoff/r11-owner-wood-cost-saving`

