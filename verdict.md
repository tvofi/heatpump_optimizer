Fix review: merge 103751f5df5d7be88048944b9a315f230a5f1a67

bus-nonce: 85b3984ddf4bdb0a7c326ceda34b03dd
pending-ci: gate

Round 1 of this seat (first fix-review verdict on #4067; the 1770cd9de8 payload was refused by its packet and never reviewed). Full scope, from a detached worktree at 103751f5df.

## Notes

- Note: figure-stale: `## Figures`' Structure line says `tests/structure.py` "at this head" printed `class_excess_loc=17091` and `module_excess_loc=21836`; at 103751f5df it prints `class_excess_loc=17090`, `max_class_loc=7631`, `module_excess_loc=21835` (ev/structure.txt), which `## Raise justification` and the budget file state correctly. Carry: dismissed: paperwork on this PR's body; the budget file and the raise section carry the right figures

## Evidence

- Mergeability: `git merge-tree --write-tree origin/main 103751f5df` exits 0, tree ee16afa5c6 (ev/merge_tree.txt). Merge base 6c57eb2ee620.
- Contract currency: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` empty.
- VERSION, manifest version and RELEASE_NOTES.md: untouched (`git diff --stat` over them is empty).
- Repair item 1, comment ratchet: `python3 tests/doc_claims.py` prints `ALL 449 checks PASSED`, rc 0 (ev/doc_claims.txt).
- Repair item 2, mutation: every diff-added inventory site on ledger.py, wood_fuel.py, notifier.py, sensor.py and optimizer.py `_planned_fuel_sek` reads `pinned` in `mutation_table.py --list BOOLOP|GUARD_OFF|CMP_BOUND|RETURN_DEL` at the head (ev/inventory.txt). The three `UNPINNED` sites in those files (ledger.py:638, wood_fuel.py:93, wood_fuel.py:653) blame to commits on main (a2afe933403, a19ba032349, c2e92006d3e): not this diff's. Six pins are killed only by `tests/typing_ruler.py` (five RETURN_DEL, one BOOLOP); the behaviour they guard is also driven by my mutants below.
- Dropped pins: no inventory line at the head contains `_finite` (count 0 in each operator list), and ledger.py has no BOOLOP site on the fee line (now `finite_float(pending.get("grid_fee"), 0.0)`), so `_finite.BOOLOP.dab48928`, `_book_fuel.GUARD_OFF.391611c2` and `observe_spot_and_settle_savings.BOOLOP.81ee8fec` name no site the inventory generates. The savings_pct 80f46dd8 pair was re-keyed to c0466cd3 for the changed line, both present.
- Reviewer mutants (ev/mutants.py, ev/mutants.txt), each one production edit, restored after, tree clean after the run:
  - KILLED saved_no_fuel (ledger saving drops `- fuel_sek`), features_surface rc 1.
  - KILLED stated_ignores_unpriced (`or unpriced` dropped from the stated saving), features_surface rc 1, three checks.
  - KILLED settlement_returns_false (`add_savings_settlement` returns False, so no fuel booking), features_surface rc 1.
  - KILLED plan_space_no_fuel and plan_dhw_no_fuel (either saving site drops the fuel sum), features_plan rc 1 each, on its own path's check.
  - KILLED price_ignores_detector (`and _detecting(config)` dropped from `wood_fuel_sek_per_kwh`), features_surface rc 1.
  - KILLED fuel_scaled_by_nothing (`_fuel_columns` scales the fuel by 0.0), features_surface rc 1.
  - KILLED coord_no_price (the coordinator hands the solve `{wood: None}`), features_surface rc 1.
- Seam scripts at the head: features_surface `ALL 520 FEATURE CHECKS (surface) PASSED`, features_plan `ALL 103 FEATURE CHECKS (PLAN SEAM) PASSED`, both rc 0.
- Harness, both ends (the group's own, `dev/audit/harnesses/r11_owner_wood_cost_saving.py`; no separate finder's harness exists for an owner-ruling group): head rc 0, `RESULT summary: 0 failed []`, its plan/ledger/floor RESULT lines equal the body's (ev/harness_head.txt). The same file run on the merge-base tree exits 1, `AttributeError: ... 'wood_fuel_sek_per_kwh'` (ev/harness_base.txt), as the body states.
- Null controls: the no-wood month, the no-forecast/all-zero-forecast plan and the detector-on no-fire month are features_surface/features_plan checks that pass at the head; my price_ignores_detector and stated_ignores_unpriced mutants turn the detector-on/off and pre-line checks red, so they discriminate.
- Claims: `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all 6c57eb2ee620` prints `CLAIMED coord_all_features: 2 leaves moved` and `NO UNCLAIMED DRIFT: 56 scenario(s) checked`, rc 0 (ev/env_drift.txt). The one claim moved; nothing unclaimed moved.
- Structure: `python3 tests/structure.py` rc 0, `ok class_excess_loc 17090 <= 17090`, `ok max_class_loc 7631 <= 7631`, `ok module_excess_loc 21835 <= 21835` (ev/structure.txt). Raises against the base budget file: 17045 -> 17090, 7630 -> 7631, 21797 -> 21835, matching `## Raise justification`.
- Architecture score: `python3 tools/audit/archscore/score.py --diff 6c57eb2ee620db3000a8732ba3af5a8645a89745` at the head prints `Architecture score: dS +0.0000 NULL` (ev/archscore_clean.txt), equal to the body's line.
- Raise justification: five payments listed, two taken, each with a measured outcome; the faa1de042661 move is refused on a measured user-facing golden change (a second firewood price attribute on two entities). I found no further payment that improves the code: `_fuel_columns`/`_book_fuel` are MonthlyLedger state readers, and moving them out only relocates lines. The defrost-listener line merge is an equivalent rewrite (`getattr(None, "state", None)` is None), small, and not the raise's substance.
- Replay `cycle_cost`: the body's four alternating runs on one host show base and head both over budget (base 2.518/2.256, head 2.687/2.396); the head-over-adjacent-base gaps (6.7%, 6.2%) sit inside the base's own 11.6% spread. I did not re-run replay (CI's heavy run is cited, not repeated). `tests / replay` is not in the owed set.
- Owed reds: `merge_train.py owed-reds` prints `tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`, `tests / typing`, `validate / validate-hacs` (ev/owed_reds.txt). The body's `## Red checks` names each earlier red by full check name (`tests / fast (3.14, 2/4)`, `tests / mutation`, `budget-raise-gate / budget-raise-gate`, `tests / replay`) with a process state and a cheaper-detector answer.
- Production read: the fuel never enters the objective or `predicted_cost` (`_planned_fuel_sek` is subtracted after the solve at both sites); `wood_settlement` reads one detector state for `wood_heated` and `fuel`; `FUEL_BASIS_META` is stamped on the month's first successful booking only. No actuator write path is touched (step 16 not engaged).
- CI: `merge_train.py classify 103751f5df --pr 4067` printed `WAIT 103751f5df5d7be88048944b9a315f230a5f1a67 pending: gate red: none` from 03:32 to 04:01 UTC (rc 3 throughout); the relay posts this verdict only once CI is green at this head.
- Head: the body's `## Head` names 103751f5df5d7be88048944b9a315f230a5f1a67, the head measured here.
