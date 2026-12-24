Fix review: merge 84d758181f660e157d983181df6d8ce2400ad6d0
pending-ci: gate

Third review round, a delta review: the change since 1cf7c1bace89f04fc23e852344581f3f336e73a2, the head the previous merge verdict (2c2ee841) names. The delta is one commit, the merge of origin/main 957fc661c1.

## The merge

- `git show --remerge-diff` shows two differences from the automatic merge, both in `coordinator.py` and both named by the body:
  - `_whatif_solve`: the conflicted inline `hybrid_source.forecast` line stays removed. The snapshot carries that series.
  - `_capture_whatif`: the moved call takes main's reader, `_live_reader(coord)`. It returns `entry_reader(coord.hass, ctx._config, now=dt_util.utcnow)`, the reader the branch had inline.
- The PR's own diff against main, before and after the merge, differs only in that reader call and in the three budget rows. Main's diff as landed differs from main's own only in the same places.
- No file added by either parent is missing and no file deleted by either parent is back, mutation ledger rows included.
- Budgets: class_excess_loc 16307 (parents 16343, 16326), max_class_loc 7381 (7393, 7410), module_excess_loc 21452 (21487, 21469), functions_cc_over_15 24 (25, 24). None is above either parent. `tests/structure.py` passes, measuring the budgeted values.
- Main also changed `quiet_windows.py`, whose entity reads `state_snapshot` lists. I compared the two: main's change reads options through `EntryConfig` and adds no entity read.
- The head merges with the current origin/main 0bd38e01a5 without a conflict.

## The resolved line, driven

`source_probe.py` (mine) gives a house with a valve and a hybrid source to `_whatif_solve` and reads the source series the solve is handed. Main 957fc661c1 and this head give the same answer in four states: cost fresh, cost entity stamped nine days old, source unavailable, source off. In the first two both hand over 6.0 kW at 0.77; in the last two both hand over none.

Mutant: `source=snap.source` replaced by `source=None`. `tests/features_model.py` goes red on "528634e4: _whatif_solve forwards hybrid second_source and source_cost" (1 of 348); unmutated it passes 348 of 348.

## The earlier block stays resolved

An ask that changes nothing must read a steady monthly cost delta (`identity_monthly_steady_cost_delta`) of 0; every 0 below is that figure. At this head:

- `rv_key.py --sequential`: nothing moved, 1 held solve and 0, so the half is still reused. Prices, heat loss, target, humidity and room temperature each re-solve (2 held solves) and read 0.
- `rv_reach.py` with WIN=fetch, the real refresh path: unchanged prices 1 held solve and 0; new prices 2 held solves and 0.
- The finder's `race_steady_pair.py`: -0.0 and a floor gap of 0.0000 in the race, sequential and no-writer arms. Main reads 41.67 with 1 held solve in the sequential arm.

## Other checks at this head

- `tests/features_plan.py`: ALL 377 passed. `tests/features_model.py`: ALL 348 passed. `tests/entities.py`: ALL 3293 passed.
- `env_drift.py --all` against 957fc661c1: no unclaimed drift, no stale fixture, 57 scenarios. `--claims-only`: ok. Claim files, goldens, VERSION, the manifest and RELEASE_NOTES.md are untouched.
- `score.py --diff 957fc661c1`: dS +5.6361 IMPROVES, as the body states. `class_ratchet.py` rc=0, with the same 2 void controls as at the previous head. `features_freeze.py --check`: HOLDS.
- The body names this head and describes both hand resolutions as they are.

## Findings

None. The body's Forward-carry is `none`, so there is no `Carry:` destination to check.

## Not measured

- `tests/features.py`, the mutation table and the mutation ledger pins were not run by me; the body's results for them are not re-derived.
- This head had no check runs when I read it, and the PR still stood at 0a82d6fb54. The verdict rests on no CI result.
- `source_probe.py`, `rv_key.py` and `rv_reach.py` are reviewers' instruments, not the finder's.
