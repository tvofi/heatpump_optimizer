Fix review: blocked 9e745e558d1de6b0989523405a26c223fd41c10e regression: sysid.armable's probe-first arm ([CE] 2) never lets the fit run again on an unconverged install whose probe cannot run (flat price) or cannot fit (no 2-cycle step within the bound)

bus-nonce: 26789393b8a91c629aa531ac9660aacb

Round: first review of #3933 (no earlier reviewed head).

## Block

`custom_components/heatpump_optimizer/sysid.py` `armable` (head lines 1376-1378) returns `KIND_PROBE` before the fit whenever `probe` is set, `_probe_waits` is `None` and `learned_max_kw` is `None`. The design note this ports (9aa450f5 `design.md`, item 2 and the owner decision on [CE] 2) gives the precondition that makes the reorder safe: "Three probe runs at the 7-day unlearned clock learn the top; the fit resumes after." On two configurations the harness accepts, the probe never stores a sample, so the top stays unlearned and the fit never resumes. At the merge base the same presses run the fit.

1. Flat price. `conditions_met` refuses the probe on a flat horizon (`_hour_price_refusal(..., needs_spread=True)`: "a flat price has no cheap hour to probe in"). Nothing expires an armed experiment, and a second press is refused with "already armed". So the armed probe waits forever. The fit does run on a flat price, as the design reviewer noted at item 105. Measured with `ev/flat_starve.py` (unconverged 150 < 200 samples, empty `DrawRange`, ten 30-minute cycles from 23:00):
   - base `83cb5937`: `flat: kind=fit`, which settles, steps and relaxes.
   - head `9e745e55`: `flat: kind=ceiling_probe`, `armed` on all ten cycles.
   - Null arm, a spread horizon on the same night: the head's probe runs and finishes. Only the flat price makes the difference.
2. No probe step fits. On a light house, `_begin_bounded` aborts with "no probe step of two cycles fits within the comfort bound" before it sets `probe_run`, so the probe's clock never moves. Every later press arms the probe again and it aborts again. Measured with `ev/abort_starve.py` (three nights, a spread price, `HousePlant(ua=0.10, capacity=1.5)`, 8 kW top):
   - base: night 0 runs the fit.
   - head: every night is `kind=ceiling_probe phase=aborted`, and no fit is armed.

The existing check at `tests/features.py` part B ("null: the same flat night arms a probe that never starts") runs a converged house (482 samples), so the fit is not an option there and the starvation goes unseen. The [CE] 2 checks (`_sw_ce`) cover the clock but not a probe that cannot run.

What would end it on a valid configuration (fix-review step 16, by analogy): fall back to the fit when the probe cannot run. For example, `armable` could skip the probe-first branch where the probe cannot start (a flat horizon), or where it has already aborted unfitted since the last fit. Or an armed probe that has not started could yield after a bound. Add a check that drives both entry states to the fit.

## Evidence

- Head reviewed: `9e745e558d1de6b0989523405a26c223fd41c10e` (`ev/HEAD.txt`). It matches the PR head and the body's `## Head`.
- Mutation proof (step 1), carry 8: I changed `draw_range.py:1070` `elif not sweep:` to `else:` and ran the part B block through `features_block.py`, using the prelude from `--emit-prelude`.
  - Mutated: rc=1, `5 of 71 FEATURES BLOCK FAILED`. The five failing checks are the ones the body lists (`ev/mutant_fold_elif_not_sweep.log`).
  - Restored: `ALL 71 FEATURES BLOCK PASSED` (`ev/block_restored.log`).
  - The body says 70 checks. I count 71 at this head, which is a figure discrepancy, not a defect.
- Merge with main: `git merge-tree --write-tree origin/main <head>` exits 0 (tree `365a6763`, origin/main `1059c04a`), so it merges cleanly.
- `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and both claim files are untouched in the three-dot diff against `83cb5937`.
- Roles drift: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- Budgets: `module_excess_loc` goes from 21590 to 21953, raised under mandate 6893738184 per `## Raise justification`. `class_excess_loc` and `max_class_loc` go down. I did not judge the raise's payments, because the block above comes first.
- CI: `merge_train.py classify 9e745e55 --pr 3933` printed `WAIT 9e745e558d1de6b0989523405a26c223fd41c10e pending: gate red: none` on every run (`ev/classify_poll.log`). I stopped waiting once the code block was established.
  - At render time the packet digest showed `tests / fast (3.14, 1/4)`, `tests / mutation`, `budget-raise-gate` and `gate` as failure. The body's `## Red checks` answers each by name: the features freeze, the unpinned sites, the raise awaiting approval, and their consequences.
- My two harnesses (`ev/flat_starve.py`, `ev/abort_starve.py`) are the reviewer's own, not the finder's. Their outputs at both trees are `ev/flat_starve.out` and `ev/abort_starve.out`.
- This probe ref already held an earlier verdict at this same head (`d8033118`, 2026-11-29T00:12Z, `blocked ... features-freeze`). I confirmed its finding again: `tests / fast (3.14, 1/4)` reads failure in the packet digest, `tests / fast (3.14)` is in `owed-reds`, and the body says it stays red until part B moves after #3845. So that block stands alongside the one above. This commit has `d8033118` as its parent instead of being parentless, so the push fast-forwards and does not overwrite that verdict.
