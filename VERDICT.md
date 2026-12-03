Fix review: blocked ce521dadad1b460a0c1980a0802fa482e9c245d7 test-gap: tests/replay.py record_held control survives the not_frozen exemption widened from held cycles to the whole entity

bus-nonce: 3515835e71d135cdd0e4f2560b38fbef

## Block

- The delta adds an exemption to `tests/replay.py`'s `not_frozen`. A `RECORD_KEYS` entity (`sensor.heat_pump_optimizer_duty_step`) is skipped on a cycle where its `start` did not turn over. The `RECORD_KEYS` comment claims "a new row closed on a stale reading is still caught". The control that should pin that claim is `not_frozen:record_held`. It does not pin it.
- Mutant R2: `or k in same` -> `or same`. This exempts every cycle of an entity once any one cycle is held. All 44 `controls()` still pass. The reason is that the control's bad arm (`["a","b","c","d","e"]`) has no held cycle at all, so it cannot tell per-cycle exemption from whole-entity exemption.
- The difference shows on real-shaped data. A row is held at cycle 1 and then turns over at cycle 4 onto a stuck 3.0 while the input moves 3.0 -> 2.0 (`ev/r2demo.py`, keys `["a","a","b","c","d"]`). At the head that prints `['sensor.row.tank_close stayed 3.0 at cycle 4 while sensor.in moved 3.0 -> 2.0']`. Under R2 it prints `[]`.
- A duty_step row holds for many cycles in every replay fixture. So under R2 the replay lane would go blind to this entity, and no check would notice.
- Repair: give `record_held`'s bad arm a held cycle before the stuck turn-over, e.g. keys `["a","a","b","c","d"]` as in `ev/r2demo.py`. Then R2 has to fail it. Re-run `controls()` with and without R2 and put both runs in the body.

## Findings

- Note: root-cause-unanswered: `tests / mutation` is red at this head (job 144444403323): `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 10 not started for --budget-minutes`. The `tests/env_drift.py` baseline alone took 440 s (`ev/mutation-lane-tail.txt`). The body's `## Red checks` answers `df9c92cd`'s different mutation red (4 unpinned sites), not this budget overrun. This check is in the `owed-reds` set. Carry: dismissed: owed by this PR's body at its next head, which the block above already moves
- Note: figure-stale: the body quotes `tests/block_duty.py` at 185 of 185 (and 184 / 180 in older passages). At this head it reads `ALL 194 BLOCK DUTY CHECKS PASSED`, because the delta adds 3 checks. Carry: dismissed: paperwork on this PR's body, corrected with the block's re-push
- Note: carry-control: this was the prior verdict's note (at 2d665d77) and it is still unresolved. The roster carry to R11-OUTSIDE-DHW-SHORT-CHARGE on `handoff/audit-r11-roster` still states n2/r3 as unmeasured. It does not state the control as a precondition: measure a contributor's tank series before `TANK_RISE_C` or the close window moves. Carry: R11-OUTSIDE-DHW-SHORT-CHARGE

## Evidence

- Round: delta, per the dispatch (owner ruling 11-09), over `git diff df9c92cd ce521dad`. That diff touches `tests/replay.py`, `tests/block_duty.py` and three `tests/mutation_ledger/killed_by/` files. It touches no production line, so the scope does not widen. The packet printed `Review scope: full` because no ref names a verdict at df9c92cd: the only archived verdict is `archive/probe/rev-4044-05c2dfae`, at 2d665d77. `review_carry.py 2d665d77 df9c92cd` printed `FRESH-REVIEW`. So this round confirms that verdict's findings and the reds the body records at df9c92cd (replay `not_frozen`; mutation, 4 unpinned).
- Contract: `git diff <merge-base>...origin/main -- dev/governance/roles/` touches only `fixer.md`, so `fix-review.md` is current.
- Head ce521dadad1b460a0c1980a0802fa482e9c245d7 (`ev/HEAD.txt`) matches the body's `## Head`. `git merge-tree --write-tree origin/main ce521dad` exit 0, tree 1b02f63936. The ledger driver resolved `tests/closures.json` and the D6 claims files (`ev/merge-tree.txt`).
- Delta mutants, each applied alone to a detached worktree at the head and then restored (`ev/mutants.txt`, driver `ev/mut.sh`). Unmutated: `ALL 194 BLOCK DUTY CHECKS PASSED`, and `controls 44 failed 0`.
  - M1 `_STORE_MINOR_VERSION` 2 -> 3: 1 of 194 failed (killed).
  - M2 close `0.0 <=` -> `0.0 <`: 6 of 194 failed (killed).
  - M3 close `<= grace` -> `< grace`: 1 of 194 failed (killed).
  - M4 `supply_source` always `plan`: 1 of 194 failed (killed).
  - M5 boost read on the DHW channel only: 1 of 194 failed (killed).
  - R1 `or k in same` dropped: `control:not_frozen:record_held` failed (killed).
  - R2 `or k in same` -> `or same`: survived (see `## Block`).
  - R3 `ks[k] is not None` guard dropped: survived. It is equivalent, because a None key only arises when the entity is unavailable, and its published values are then None and already skipped.
  - R4 `RECORD_KEYS` attribute renamed: `control:not_frozen:record_keys_name_the_ledger_row` failed (killed).
- Prior findings:
  - Replay red at df9c92cd: repaired by the `RECORD_KEYS` rule, which still has the gap above. `tests / replay` was still in progress at this head when this verdict was written.
  - Mutation unpinned (4 sites): the three `killed_by` files pin them (`close.CMP_BOUND.98338b5f` covers both sites). M1–M4 above re-kill the block_duty-pinned sites. CI's mutation lane at this head did not measure them, because of a budget overrun (Findings).
  - The 2d665d77 verdict's arch-score `dead_members` note is resolved: the body carries the line, and `arch-score / arch-score` is success at this head. Its carry-control note is still open (Findings).
- CI: `merge_train.py classify ce521dad --pr 4044` printed `WAIT ce521dadad1b460a0c1980a0802fa482e9c245d7 pending: gate red: none` (rc 3). The verdict is a block on tests, so no CI wait was spent.
  - Live check runs: `ev/check-runs.txt`. The failures are `gate`, `tests / mutation`, `tests / nightly-ha (stable)` and `tests / nightly-status`.
  - The last two are not in `owed-reds`.
  - Several lanes were still in progress: replay, closures, coverage, fast 2/4 and 3/4, arch-instrument and instrument-self-tests.
- Not re-run: `env_drift.py --all`. The delta touches no golden or claim file, nor `VERSION`, the manifest or `RELEASE_NOTES.md`.
