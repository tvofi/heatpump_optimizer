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

89ea39b7f1e01c9aac71ef16a4b06352e9dc9cb2, measured on origin/main 69c36b44489d (the merge base), stamped 2026-12-03T18:09Z.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd "bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py && PYTHONPATH=tests/hastub python3 tests/features_plan.py'"` runs the NULL mutant first; it printed `SURVIVED NULL`. Each spec mutant replaces one production line or expression of the fix:
- `KILLED planned_product`: `_planned_fuel_sek`'s product becomes 0.0. Fails features_plan's planned-fuel checks.
- `KILLED snapshot_wood_kw`: `wood_settlement` books 0.0 kW. Fails features_surface's priced-month checks.
- `KILLED ledger_wood_booking`: `_book_fuel`'s `self.add` is removed.
- `KILLED saving_wood_cost_branch`: `saving_wood_cost` always returns `"estimated"`.
- `KILLED w9_detector_off_books_unpriced`: `if not heating and _detecting(config)` becomes `if not heating`.
- `KILLED pre_line_month_withheld`: the `wood_configured and FUEL_BASIS_META not in meta` clause is removed.
- `KILLED pre_line_basis_stamp`: the `FUEL_BASIS_META` stamp never fires.
- `KILLED floor_max` (cmd features_surface alone): `max(1.0, measured)` becomes `measured`. Fails "the wood floor is never further from b than the uncalibrated 1.0 where o <= u, nor than the raw meter where u - o >= |b - 1|".
- `KILLED w9_price_needs_detector` (cmd features_surface alone): `and _detecting(config)` is dropped from `wood_fuel_sek_per_kwh`. Fails "wood with a price, a coil and the detector off is never estimated…".

`floor_max` and `w9_price_needs_detector` first SURVIVED the two-script command. The w9 check's house had no coil, so `wood_fuel_ready` already refused and the mutant was equivalent there. The floor's grid was not in a seam script. Both kills were taken after the checks named above landed.

`python3 tools/audit/seat/mutant_run.py --diff 69c36b44489d7f647ab64725fc361f0b33a6f4a2...HEAD --max-mutants 40 --report-only` ran with the same two-script command. Its survivors were then run against the full suites, `--in-place` and `--timeout 1500`, each after `SURVIVED NULL`:
- `KILLED notifier_event_optional_revert` (`notifier.py:321` LINE_REVERT, the fired data back to every declared key): fails `tests/features.py`'s "UX-4 each event carries exactly the data keys the module declares for it…".
- `KILLED savings_pct_cmp` (`ledger.py:221` CMP_BOUND): fails `tests/features.py`.
- `KILLED defrost_flag_init` (`coordinator.py:8495` STMT_DEL): fails `tests/features.py`.
- `KILLED sensor_wood_cost_import` (`sensor.py:59` LINE_REVERT): fails `tests/entities.py`.
- `KILLED coordinator_price_merge` (`coordinator.py:8045` CALL_DEL): fails `tests/entities.py`.
- `KILLED basis_stamp_const` (`ledger.py:400` CONST_SWAP): fails features_surface's "the fuel basis is one fold on the month's first booking, as the reference basis is", added for it.

## Unpinned sites

- `custom_components/heatpump_optimizer/ledger.py:372 LINE_REVERT`: equivalent. The parameter annotation reverts to `dict[str, float | None]`, and under `from __future__ import annotations` no runtime reads it.
- `custom_components/heatpump_optimizer/ledger.py:415 LINE_REVERT`: equivalent. The return annotation `-> bool` reverts to `-> None`, an annotation only.
- `custom_components/heatpump_optimizer/ledger.py:430 LINE_REVERT`: equivalent. `return False` reverts to a bare `return`, and the one caller tests the result for truth, which `None` fails as `False` does.
- `custom_components/heatpump_optimizer/notifier.py:30 LINE_REVERT`: equivalent. The import loses `Mapping`, which only annotations name.
- `custom_components/heatpump_optimizer/wood_fuel.py:27 LINE_REVERT`: equivalent. The import loses `Payload`, which only annotations name.
- `custom_components/heatpump_optimizer/ledger.py:221 CONST_SWAP`: `savings_pct`'s near-zero bound 0.01 -> 0.02. This diff keeps the constant and only adds the `savings_sek is None` arm before it. The base had no killing pin for this mutant either: the two `savings_pct` pins this branch drops were CMP_BOUND and GUARD_OFF. It is left to mutation-autofix's lane, which mutates `custom_components/`.
- `custom_components/heatpump_optimizer/ledger.py:221 CMP_BOUND`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/ledger.py:221 GUARD_OFF`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/ledger.py:252 BOOLOP`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/ledger.py:399 BOOLOP`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/ledger.py:399 GUARD_OFF`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/ledger.py:451 RETURN_DEL`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/ledger.py:457 BOOLOP`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/ledger.py:457 GUARD_OFF`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/ledger.py:626 BOOLOP`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/ledger.py:628 GUARD_OFF`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/ledger.py:630 RETURN_DEL`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/notifier.py:78 RETURN_DEL`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/optimizer.py:3164 BOOLOP`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/sensor.py:572 GUARD_OFF`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/wood_fuel.py:120 GUARD_OFF`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/wood_fuel.py:122 RETURN_DEL`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/wood_fuel.py:149 GUARD_OFF`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/wood_fuel.py:151 BOOLOP`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/wood_fuel.py:151 GUARD_OFF`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/wood_fuel.py:160 RETURN_DEL`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/wood_fuel.py:661 GUARD_OFF`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.
- `custom_components/heatpump_optimizer/wood_fuel.py:663 RETURN_DEL`: mutation-autofix's lane. Its operators (BOOLOP, GUARD_OFF, RETURN_DEL, CMP_BOUND) are the CI lane's, which `mutant_run.py --diff` does not draw. The lane mutates `custom_components/` and pins each mutant it kills; a survivor there owes a `survivor_triage` record from that lane's run.

## Null control

- **A house without wood keeps today's saving bit for bit.** features_surface's no-wood month (`wood_heated` None) gains no fuel line, no fuel meta and no `saving_wood_cost`/`fuel_sek` key. Its saving equals the unchanged arithmetic.
- **The no-wood `coord_*` goldens are byte-identical**; `tests/env_drift.py --all 69c36b44489d` printed only the claimed `coord_all_features` move.
- **The unpriced or unforeseen plan:** features_plan's no-forecast and all-zero-forecast solves at a price have empty fuel and a saving equal to the unpriced solve's. The priced solve's schedules, `predicted_cost` and objective equal the unpriced one's.
- **The detector-on null of w9:** the same house detecting, with no fire, states its saving as `estimated`.
- **The pre-line null:** the same month on a house without wood keeps its saving and gains no wood key.

## Figures

- MODE: SCOPED -- 33 script(s) run, 5 scoped out: `python3 tests/closure.py select --diff 69c36b44489d7f647ab64725fc361f0b33a6f4a2 --workdir <dir>` at the head; every `scope.run` script ran, each with `PYTHONPATH=tests/hastub`. All exited 0 except three: `tests/structure.py` (the breach the re-record answers), `tests/doc_claims.py` (one 41-word sentence, split in the next commit) and `tests/features.py` (three old wood checks, fixed in the next commit). `tests/features.py` re-ran at the fix commit: `ALL 6461 FEATURE CHECKS PASSED`, exit 0. `tests/doc_claims.py` printed `ALL 449 checks PASSED`, and `tests/features_surface.py` at the head `ALL 517 FEATURE CHECKS (surface) PASSED`.
- Harness, re-executed at the head: `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_wood_cost_saving.py` (sha1 2a1df62eb512daddf6b4aba13c55955228c9b642) exited 0. It printed:
  - `plan space.drop: ok drop 3.552632 price*kWh 3.552632 (kWh 9.000, price 0.394737)` and `space.doubled: ok drop x2 7.105263 vs 2x 7.105263`.
  - `space.no_fire` unchanged, and `plan_unmoved: ok objective 15.756973297359364 vs 15.756973297359364`.
  - The same four on the DHW path.
  - `whatif_slots: ok planned 39.00000000000001 wood_sek 39.0`.
  - `ledger wood_line: ok line {'kwh': 18.75, 'sek': 7.401315789473684} trace kWh 18.750000 sek 7.401316`.
  - `plan_vs_ledger: first-step plan kWh 18.750, ledger kWh 18.750, gap 0.000; one horizon at the burn's start 6.750, gap -12.000`.
  - The floor arm's grid, ties printed, with `design_condition_counterexample b=0.8 u=0.2 o=0.2: floor 24.00 uncal 24.00 raw 0.00`.
- Harness at the merge base, run against `git archive 69c36b44489d`: exited 1 with `AttributeError: module 'heatpump_optimizer.wood_fuel' has no attribute 'wood_fuel_sek_per_kwh'`. The base has no fuel path to drive, which is the defect: no surface subtracts firewood. The floor arm measures code this head keeps unchanged (`applied_calibration`'s `max(1.0, measured)`), so it reads the same rows at both ends.
- `python3 tests/structure.py` at the head: `class_excess_loc=17092`, `max_class_loc=7631`, `module_excess_loc=21836`, against the budgets re-recorded in this branch.
- `python3 tools/audit/archscore/score.py --diff 69c36b44489d7f647ab64725fc361f0b33a6f4a2`: `Architecture score: dS +0.0000 NULL`.
- `python3 -I dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`. `tests/features.py` has 106609 lines, the manifest's count.
- `node tests/card_drift.mjs`: exit 0 in the gate run above.
- `python3 tools/audit/seat/merge_train.py owed-reds` printed the owed set; this branch has no pull request yet, so no red exists to answer.

## Red checks

- `budget-raise-gate`: `prepr.sh` predicts it red until a raise approval at this head (`tests/structure_budgets.json`: `class_excess_loc` 17046 -> 17092, `max_class_loc` 7630 -> 7631, `module_excess_loc` 21798 -> 21836). That red is the gate working as designed, with no defect behind it: the raise is approved at the head under mandate 6893738184 (scope all, until 2026-12-15T12:00Z), and `## Raise justification` carries the payments and the score line. No cheaper detector exists, because the approval is the check.
- `mutation`: `prepr.sh` predicts it red on the 22 diff-added sites that `## Unpinned sites` names. They stay red until mutation-autofix's lane pins the mutants it kills (`ci-autofix.md`: wait for that bot commit, never duplicate it). This red is a measurement pending in its lane, not a defect. Running those operators locally would mean running the lane itself, about one CI mutation run per push, so no cheaper detector exists.

## Raise justification

The re-recorded budgets in this branch are `class_excess_loc` 17046 -> 17092, `max_class_loc` 7630 -> 7631 and `module_excess_loc` 21798 -> 21836, against the merge base's `tests/structure_budgets.json`. They were raised under mandate 6893738184 (tvofi, scope all, from 2026-11-15T11:38Z until 2026-12-15T12:00Z). The lines are the owner-ordered fuel interface:
- MonthlyLedger: the fuel booking (`_book_fuel`), the row's fuel columns (`_fuel_columns`) and the pre-line basis (`FUEL_BASIS_META`).
- HeatPumpOptimizer: one fuel line at each saving site.
- optimizer.py: `_planned_fuel_sek` and the result and horizon fields.
- The coordinator class: +1, the payload's price merge.

Payments tried: six, three taken and three not, each below with its reason.
- Taken:
  - The four functions that crossed complexity 15 were extracted or simplified back under it.
  - A redundant guard was dropped from the defrost-flag listener.
  - `add_savings_settlement` stays at ten parameters: its caller books the fuel once it returns True.
- Not taken:
  - Folding the basis stamp into `REFERENCE_BASIS`: a bump withholds every house's months, the no-wood null included.
  - Inferring the basis from a fuel line's presence: a priced month with no fire books no line and would read not counted.
  - Moving `_fuel_columns` or `_book_fuel` to module level: code moved to an unmeasured path, which `fixer.md` step 17 refuses.

Architecture score: dS +0.0000 NULL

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
