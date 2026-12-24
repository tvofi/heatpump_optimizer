Fix review: merge 5a7fd4e22427956b6a614df0ef65f7a1a32e993c
pending-ci: gate

PR #4809, delta review of `bcd41aa8cd51c762ee9186345243b0b6ed4bdaed` (prior merge verdict) to `5a7fd4e22427956b6a614df0ef65f7a1a32e993c`. The range is two merges of `origin/main`: `ffd2a7c306` (main `114a0cb4cb`) and `5a7fd4e224` (main `957fc661c1`). No other branch commit.

## Resolution

Method: `git merge-tree --write-tree` of each merge's parents, with the repository's merge drivers installed, against the committed tree.

- `ffd2a7c306` differs from the automatic merge in one file, `dev/audit/config/class_ratchet.json`, the only conflict.
- `5a7fd4e224` equals the automatic merge, byte for byte.
- `features_frozen_budgets.json` and `guard_pins.py`, named in the dispatch, did not conflict. Both equal the reviewed head's, as do `tests/features.py` and `structure_budgets.json`. `lines` 106186 is `wc -l tests/features.py`.

`class_ratchet.json`, compared key by key with both parents and the merge base:

- Main's `_rule` text and its `reads` on every class both sides hold are kept, and main's N-stale-step-actuation 26 (from 30).
- The three classes only this side holds (N-registry-leak, N-unreleased-hold, P7) are kept with their counts and gain a `reads` list. N-unreleased-hold stays out of `void`, as on this side.
- P1 is 75: below this side's 80, above main's 39. The raise over main is #4878's, whose own head has a merge verdict; this delta only lowers it.
- Enumerators run directly at this head: P1 75, P7 31, N-registry-leak 1, N-unreleased-hold 1, N-stale-step-actuation 26. Each equals its record.

No numeric leaf of a budget or ratchet file exceeds both parents in either merge.

## The PR's own diff

- `custom_components/` is identical at `bcd41aa8` and at this head, so the reviewed production code is unchanged.
- Added and deleted lines per file, branch against main, before and after: apart from `class_ratchet.json`, the after set holds no added line the before set lacked. It gains only deletions of lines the wave's other pull requests have since put on main, which this branch already replaced.
- `VERSION`, manifest, `RELEASE_NOTES.md` and `tests/golden`: no difference from main `957fc661c1`.

## Mutants, on the resolved entries

The delta writes no production line, so these are on the resolution.

| mutant | `tests/class_ratchet.py` | `ci_predict.py --class-reads` |
|---|---|---|
| null: one character of `measured_at` | passes | passes |
| P7 `reads` absent | fails, names P7 | passes |
| P1 count 74 | fails, 75 above 74 | passes |
| N-registry-leak `reads` without `pkg_types.py` | passes | fails |

## Runs at this head

- `entities.py`: ALL 3292 ENTITY CHECKS PASSED. `features_plan.py`: ALL 377 FEATURE CHECKS (PLAN SEAM) PASSED.
- `class_ratchet.py`: 21 classes, 0 failed. `ci_predict.py --class-reads`: 0 unselected reads.
- `features_surface.py`: ALL 868. `features_model.py`: ALL 351. `features_inputs.py`: ALL 183. `features_cycle.py`: ALL 6. `guard_pins.py`: ALL 647. `wood_advisor.py`: ALL 37.
- `structure.py`: STRUCTURE RATCHET PASSED. `typing_ruler.py`: 12 source checks passed (mypy not run).
- `features_freeze.py --check`: HOLDS. `closure.py no-copies`: clean. `env_drift.py --claims-only origin/main`: ok.
- `ci_predict.py --base origin/main`: no closures, fast, governance or instrument red predicted. The prior verdict's inherited wave-script red is no longer predicted.
- `git merge-tree` of `origin/main` `0bd38e01a5` with this head: no conflict.
- Not run: `features.py`, the drift capture, the mutation table, the stress sweep. They are CI's.

## Notes

Note: ancestry: open draft #4878 (`5bcf50b61e`) is an ancestor of this head and not of main, so merging #4809 lands it too. It was already in the reviewed head. No other open pull request's head is in this one, #4809's own old head aside.
Carry: #4878

Note: stale-body: the pull request body names head `b779d7ff06` and figures of an earlier tree; it needs this head and the P1 re-record before the push.
Carry: dismissed: paperwork, refreshed by the push that adopts this head

Note: test-gap, from the prior verdict: no driven script notices the owner lost between the coordinator and the log latch. Production code is unchanged here, so it stands as it was.
Carry: dismissed: forwarding unchanged by this delta, consequence limited to repeated warnings

Carry destinations: the body's Forward-carry is `none`; the prior verdict's three carries are all dismissals, two restated above, the third (inherited wave-script red) no longer predicted.

RESULT hand_resolved_files=1 budget_over_both_parents=0 production_files_changed=0
RESULT mutants_killed=3 null_survived=1
