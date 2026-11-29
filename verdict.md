Fix review: blocked 0b3ed121557e82610a57abe2d3979d6921d5b0e9 features-crash: merge resolution 9874918943 makes pump_arbiter._share read inp.state through _sweep_tank_cold, so tests/features.py aborts at its R10-PROD-RESIDUE-PINS fixture and required tests / fast (3.14, 3/4) is red

bus-nonce: 916b6accdb59d464ac9a698d1720424c

## Block

- The cause is the merge resolution `9874918943`, which is this PR's own code. It adds `or _sweep_tank_cold(inp)` to `pump_arbiter._share`. `_sweep_tank_cold` reads `getattr(inp.state, "dhw_temperature", None)` before it checks `_experiment_kind(inp) == KIND_SWEEP`. So every `_share` call now needs `inp.state`, including a plan pass that has no experiment.
- The fixture `_rp2_inp` at `tests/features.py:94486` (`_PaNS(mode=..., disinfecting=..., plan=..., config=...)`) has no `state`. At this head `tests/features.py` dies at `:94493` with `AttributeError: 'types.SimpleNamespace' object has no attribute 'state'` (`tests / fast (3.14, 3/4)`, job 141476590545; `ev/ci_fast_3of4_features_crash.txt`). Every check after that line in `tests/features.py` does not run.
- I reproduced it locally: `pump_arbiter._sweep_tank_cold(SimpleNamespace(mode="auto"))` raises the same AttributeError.
- The same shard is green at main `14c2dbc9fb` and at `1d9255838f`, so this red belongs to this PR. `tests / fast (3.14)` is in the `merge_train.py owed-reds` set.
- `tests / coverage-ratchet` (owed) is red at this head and green at both main commits: `every module >= 95.0 % (6 below)`. The six modules are room_history, rooms, room_record, duty_legs, slab_seed and comfort_floor. This PR touches none of them, so the red is consistent with the aborted features.py run (`ev/ci_coverage_ratchet_tail.txt`). I did not re-measure coverage with the crash fixed.
- The resolution's own commit message says the exemption's checks pass. They do, in `tests/features_surface.py`, which runs `ALL 101 FEATURE CHECKS (surface) PASSED` at the head. But nothing at this head ran `tests/features.py`, which also calls `_share`.
- Repair: make `_sweep_tank_cold` test the experiment kind first, so a pass with no sweep reads no tank and no `inp.state`. Or give the fixture a `state`. The first fixes the cause, which is a predicate that reads an input it does not need on a non-sweep pass. Then re-run `tests/features.py` in full and re-read coverage-ratchet.
- The second block is `merge_train.py classify ... --pr 3933`, which prints `RED ... introduced: 2` on both runs (`ev/classify1.out`, `ev/classify2.out`). The two INTRODUCED steps of `governance / instrument-self-tests` are `Show a planted owner-only canary reaching no public path of the audit pipeline` and `Show the self-tests outside tools/audit/seat/ refusing their own fixtures`.
- The job is green at main `14c2dbc9fb`. Its FAIL lines at this head (`ev/ci_instrument_self_tests_fails.txt`) are a `SCOPES null` arm and the `D1`/`D2 mode=cells universe=109` rows. By defect-root-cause.md, an INTRODUCED step is this PR's finding and a block.
- I did not establish which line of the diff turns them red. The body's `## Red checks` answers `instrument-self-tests` only for an ancestor commit, not for this head.

## Findings

- Note: figure-stale: `## Raise justification` and `## Figures` still describe a `tests/features_frozen_budgets.json` raise to 106470/107068 and a part B span listing. At this head the three-dot diff touches no `*_budgets.json` but `tests/structure_budgets.json`: part B moved to `tests/features_surface.py`, and `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`. The `## Forward-carry` item to R11-ARBITER-PLANT still says the move is owed. Carry: dismissed: paperwork corrected by the repair head's body, which re-measures both
- Note: root-cause-unanswered: `tests / fast (3.14, 3/4)` and `tests / coverage-ratchet` at this head are not named under `## Red checks`. The review packet also flags `red-unanswered: tests / coverage-ratchet`. A cheaper detector than CI existed: running `tests/features.py` (or the scoped gate the body's `## Figures` names) at the merge-resolution commit. Carry: dismissed: the block's repair head answers it in its body

## Evidence

- Round: delta review, the second at a moved head. The previous verdict was at `9e745e558d1de6b0989523405a26c223fd41c10e` (verdict/3933 `348af139`, two blocks: features-freeze and the probe-first starvation regression). `review_carry.py 9e745e558d 0b3ed12155` prints `FRESH-REVIEW` (`83f85230b8 is not the automatic merge of its parents`), so I reviewed the delta: fix `4fbdd024a9`, freeze repair `e4a95d4c88`/`b98094984a`, the part B move into `tests/features_surface.py` and merge resolution `9874918943`.
- Head: `0b3ed121557e82610a57abe2d3979d6921d5b0e9`, the same at the start and the end of the review (`git ls-remote origin refs/pull/3933/head`; `ev/HEAD.txt`). Merge base is `14c2dbc9fb`. `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- Merge: `git merge-tree --write-tree origin/main <head>` exits 0 against origin/main `1d9255838f` (`ev/merge_tree.out`).
- Prior block 1 (features freeze) is resolved. `features_freeze.py --check` at the head prints `FEATURES FREEZE: HOLDS (0 refusal(s))`. `tests / fast (3.14, 1/4)` is green, and its entities run shows `ALL 101 FEATURE CHECKS (surface) PASSED`.
- Prior block 2 (starvation) is resolved, re-measured with the previous reviewer's own harnesses from probe/rev-3933-26789393 plus a two-press variant I built (`ev/flat_two_press.py`, reviewer's instrument). Output is in `ev/starve_harnesses.out`.
  - At `9e745e55`: flat press 0, 1 and 2 stay `ceiling_probe armed`, with no fit. The light house is `ceiling_probe aborted` every night.
  - At this head: the flat press 0 probe is `aborted` on its first cycle (`a flat price has no cheap hour to probe in; the next press arms the fit`). Press 1 runs `kind=fit` through settle, step and `relax`.
  - At this head, the light house: night 0 is the probe aborted, night 1 is `kind=fit phase=relax`.
  - Null arm, a spread price: the probe runs to `done` at both heads.
  - Converged and flat: the probe waits armed at both heads, unchanged.
- Mutation proof of the fix (`ev/mutants.py`, reviewer's driver, run against `tests/features_surface.py`; `ev/mutants.out`). Unmutated, all 101 checks pass. M1 to M5 and M7 are killed:
  - M1: the `armable` `not probe_missed` check dropped. 3 checks fail.
  - M2: the flat-refusal abort deleted. 1 fails.
  - M3: the no-step abort no longer sets `probe_missed`. 1 fails.
  - M4: the fit arm never clears `probe_missed`. 1 fails.
  - M5: the flat abort no longer gated on `_fit_waits`. 1 fails, the converged null.
  - M7: the sweep stand-down exemption removed from `_share`. 2 fail.
  - M6 survives, and it is equivalent. It drops `experiment.kind == KIND_PROBE` from the flat-abort predicate. `PROBE_FLAT_REASON` comes only from `_hour_price_refusal(..., needs_spread=True)`, and its one caller passes `self.kind == KIND_PROBE` (`sysid.py:1893`), so the reason never arises for another kind.
- Step 16 (actuator): the flat-price abort ends an armed probe that is waiting, and it skips no write the plan demands. What ends it is the next press, which arms the fit; checks M1 and M2 drive that. `probe_missed` is not persisted, like `probe_run`. A restart tries the probe first once more and self-clears by the same path. The `_share` exemption bypasses the minimum mode legs only on a sweep pass with a cold tank, like the existing boost, block and disinfection exemptions (orchestrator ruling under mandate 6893738184, per the body).
- Versions and claims: VERSION, manifest.json, RELEASE_NOTES.md, tests/golden and both claim files are untouched in the three-dot diff.
- Structure: `tests/structure.py` prints `STRUCTURE RATCHET PASSED` at the head. Against main's budgets, `module_excess_loc` goes 21590 to 21976, `class_excess_loc` 17187 to 17171 and `max_class_loc` 7754 to 7740. I did not re-judge the raise's payments, because the head is blocked.
- CI at this head:
  - `classify` RED, as above.
  - Owed reds: `tests / fast (3.14, 3/4)` and `coverage-ratchet` (the block); `tests / mutation`, the unpinned sites, mutation-autofix's lane, with `mutation-pins (4-12)` still queued or running; and `budget-raise-gate`, the raise approval.
  - `tests / fast (3.14, 2/4)` is red on `tests/entities.py`'s `RUN_PART=fast skips the arch pair ... RUN_PART=arch runs only it` (1 of 2822). Main `1d9255838f`'s own fast 2/4 fails the same check (1 of 2821; `ev/ci_fast_2of4_inherited.txt`), so it is inherited and not this PR's.
  - `tests / nightly-status` is red but outside the owed set.
- Not run: the full `tests/features.py`, the gate and the mutation table. I cite CI's runs for those.
