Fix review: merge f90a357d0a3e7ceaa58a3866de2cfa685956d454

Round 2, the difference only. F1 of round 1 is repaired, the production change is the one round 1 read, and the merge of main dropped nothing. One required-suite job on GitHub, `tests / replay`, is red at this head. It is main's own level and not this branch's (point 3), but it must be settled before the merge button.

## Points

1. **F1 is closed.** `tests/guard_pins.py` holds "the setting and the source are those of the step it names". At the head: all 1213 checks pass. With `k` replaced by `0` in `slot_drivers._missed_floor`: 1 of 1213 fails, and it is that check.
2. **Production is unchanged since round 1.** The changed lines under `custom_components/` against the merge base 6a1af216 are the same 245, in the same order, as in 2c64fe34..b524c0a3. The merge commit's tree equals git's own automatic merge with the repository's drivers, so nothing was resolved by hand. In 12 of the 13 files both sides touched, each side's lines are all there; the 13th is `tests/structure_budgets.json`, where the driver added both deltas (`module_excess_loc` 16666, and the tree measures 16666). The 83 files only main touched are identical to main. Main's added lines since 2c64fe34 name none of the changed functions or fields. The head also merges with today's main (3fc28298) without a conflict.
   Since round 1 the branch itself added the 18 pins and the 6 lines of round 1's patch. VERSION, manifest version, release notes, goldens and claim files are untouched.
3. **Checks.** L = run here at this head, G = GitHub's run 53095667637 at this head.
   - Green: guard_pins (L, G), structure (L, G), `mutation_table.py --scope changed --max 0` (L: 0 unpinned, so an empty pool; G: passed, partial, 1 mutant evaluated), features (L), features_plan (L), features_surface (L, G), features_inputs (L), features_dhw (L), features_model, features_actuation, features_cycle (G), card and card_drift (L, G), env_drift `--all` and `--claims-only` (L), validate (L), boost_drift_replay (L), edge, backtest, optimality, plan_view, manual_plan, config_flow_steps, class_ratchet (L, G), setup_check, debug_collect, arch_score_head (L), doc_claims, assistant, block_duty, boost_duration, cycle_lane, deployment_shape, finite_boundary, solar_alignment, wood_advisor, md_tables (G), entities (G, its sampled cases), typing, browser, setup-outcomes, arch-score, budget-raise-gate, policy-docs, CodeQL, hassfest (G).
   - Not finished when this was published: GitHub's `fast (3/4)`, `closures-shard (1)`, `arch-instrument`, `coverage` and `instrument-self-tests`. So golden, stress, harness_headers and arch_score have no result in this review.
   - Red, `tests / replay`: 1 of 234, `synthetic-dhw-only.json: cycle_cost`, cpu_ratio 2.978 over 2.708 and loop_cpu_ratio 0.2003 over 0.1838. Not from this branch: pull request 5068's own tip 52450395, without this code, failed the same check at 2.853, and is now in main. Here, in turn, three runs each: merge base 3.54, 3.29, 3.20 (mean 3.34), head 3.19, 3.28, 3.32 (mean 3.26). The box was busy and is no CI runner, so only the comparison counts. `probe/pre-t-measure-r13-cycle-cost` found the same of main before.
   - Red, `tests / nightly-status`: not a required check. Last night's mutation run ended without a verdict because `tests/arch_score.py` passed its time bound, and its setup-outcomes job was cancelled. Neither names a file of this change.
   - Red, `gate` of the body-edit run 53095667468: it only defers to the code run above, whose gate had not reported.
   - Red in this box only: `tests/typing_ruler.py`, the same 29 errors at the merge base and at the head merged with main. GitHub's `typing` is green.
4. **The body** names this head first, closes #5066 and describes the change and the added check correctly. The body lint gives 0 errors; the red history was not read here. Four lines are out of date, see N1.

## Notes, not blocking

N1. Note: stale-body: "main is not merged in" contradicts the head, where it is; "CI has not run, since no pull request is open" is no longer so; `guard_pins.py` now holds 6 checks of the record, not 5; the scoped gate quoted is that of 3d5815ae5f and b524c0a3.
Carry: dismissed: body text only, the code is described correctly
N2. Note: root-cause-unanswered: `## Red checks` says none, while `tests / replay` and `tests / nightly-status` are red at this head. Both causes are in point 3 and can be copied from there.
Carry: dismissed: answered in this verdict
N3. Note: inherited-red: main is over the processor budget of `synthetic-dhw-only.json` on GitHub's ref23 runners, so every pull request that runs the replay lane there can go red. That needs its own decision, not this branch.
Carry: #3656
