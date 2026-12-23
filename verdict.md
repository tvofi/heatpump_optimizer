Fix review: merge 794b5d7880cf409bc5202d30ff9c673d15663294

Round 2, a delta review: `git diff 1486de06f3583db0a69437344f1f17c4c8143403 794b5d7880cf409bc5202d30ff9c673d15663294`, merge base 3938f8d7d18771a3200b4f18f1765b1f9e280caf. The previous verdict is `probe/pre-untracked-task-df432638` (blocked at df43263889, and stated there to hold at 1486de06f3). The delta touches no file under `custom_components/`, so nothing widens it.

## Findings of the previous verdict

1. **Two spawns on neither list: resolved.** `circulation.py:47 _send` is now listed and the count is 9. `coordinator.py:6820 _tibber_start_reauth` is on the left-out list with its reason, which matches Home Assistant 2026.12.3's `async_start_reauth`: it opens a reauthentication flow and runs none of the entry's work.
   Carry: dismissed: resolved in this delta
2. **Untracked spawns passed as owned, or not seen: resolved.** The previous reviewer's 29 plants, run unchanged at this head: 27 read as wanted. The two left, an overwritten slot and a computed spawner name, are named in the docstring's residue, as asked. (`ev/attack_prior.txt`)
   Carry: dismissed: resolved in this delta
3. **Note, count of a tuple-bound alias and `entry` alias: resolved.** They read 2 and 0, as wanted.
   Carry: dismissed: resolved in this delta
4. **Note, carry-missing for the coroutine timers: resolved.** The class's `residual` names `pump_arbiter.py`'s two `_tick` and `off_restore.py`'s `_due`. My scan of the package finds exactly these three coroutine timer actions (`ev/residue.txt`). See note A for the design.
   Carry: R12-SEAM-cycle-lifecycle
5. **Note, pending CI.** Still pending, see note D.
   Carry: dismissed: superseded by note D
6. **Note, `N-swallowed-failure` 56 against 54: resolved by main.** On the merge of this head with `origin/main` ed93672c04 it reads 54 at its recorded 54, and this class 9 at 9 (`ev/merged_swallowed.txt`, `ev/merged_row.txt`).
   Carry: dismissed: fixed on main

## Blocking

None.

## Notes

- Note A: carry-gap: the design at `design/r12-seam-cycle-lifecycle` 3dfeec0688 names the two `_tick` functions but not `_due`; it speaks only of "the existing 300 s timer". The brief of that group should name `off_restore.py`'s `_due`.
  Carry: R12-SEAM-cycle-lifecycle
- Note B: predicate: of 35 new plants of mine (`ev/attack2.py`, the reviewer's instrument, not the finder's), 8 are untracked spawns it misses and 1 is an owned call it lists, the safe direction. The misses: a literal `True` after a splat; `s = hass.services; s.call(...)`; a handed-on service caller used through the instance's attribute outside its class; `.items()` keys cancelled instead of values; a local name rebound before the cancel, in the unload and in the spawner; `async_start_reauth` on any receiver; a Home Assistant helper that spawns, such as `discovery_flow.async_create_flow`. No package line has any of these shapes: I read all eleven owned sites, every `async_call` site and a transitive census of Home Assistant's synchronous calls. The docstring's residue does not name them, so it is a little shorter than the truth.
  Carry: dismissed: no package line has these shapes
- Note C: survivor-reason: `:447 CONST_SWAP` is described as printed text only, no count moves. It can move one: with two subpackage modules whose names differ in the last letter, the head reads 2 and the mutant 1 (`ev/subpackage_key.txt`). The package has no subpackage, so nothing is wrong today; the code itself is right.
  Carry: dismissed: package has no subpackage
- Note D: pending-ci: re-read just before posting, none is red. `tests / mutation`, `closure-scope`, `arch-score`, `budget-raise-gate`, `hassfest` and CodeQL passed; `gate`, the four `tests / fast` lanes, `closures`, `coverage`, `typing`, `browser` and `instrument-self-tests` were still queued.
  Carry: dismissed: CI gate decides it
- Note E: red: at 1486de06f3 `tests / fast (3.14, 4/4)` and `gate` were red. The lane's log shows one failed script, `class_ratchet.py`, on `N-swallowed-failure`. The body explains that failure but names the script, not the two checks.
  Carry: dismissed: cause answered in body

## What I ran at this head

- Enumerator: `seams=9 owned=11`; at the round-12 baseline 3b7bae2f98 the same nine functions; at 1486de06f3 `seams=8 owned=10`. Both of the body's tables match line for line.
- `--controls`: null 0, 54 plants, two refusals, `failed=0`.
- The body's mutation table: all eight rows reproduce with the stated counts and exit codes, each in its own copy (`ev/table.txt`).
- Drawn mutants: 350, the tracked driver's own draw, judged in-process by a driver of mine: 324 killed (one by a 20 s limit), 26 survived, exactly the body's list. Run again as a process through `tests/class_ratchet.py`, `:764` and both `:765` die, as the body says, and 23 remain. I read each: all equivalent, printed text or the convenience route, but for note C.
- `ha_task_spawners.py` on the 2026.12.3 wheel: `known=4 left=2`, and the two left are what the body says.
- `_async_process_on_unload` in 2026.12.3 cancels the background tasks and waits up to 10 s for both kinds, as the body says.
- `fold_ledger.py check` 0 violations, `agreement_py.py --run` ok, `check-wave-script.mjs` 310 passed, `structure.py` passed.
- `entities.py`: `ALL 3256 ENTITY CHECKS PASSED`. `doc_claims.py`: exit 0.
- `git merge-tree` against `origin/main` ed93672c04: clean. `VERSION`, the manifest, the notes heading, goldens and claim files are untouched.

## Not run

- The previous reviewer's real-Home-Assistant measurement of `_send` was not repeated: its code is unchanged in this delta.
- `env_drift.py`: no production, golden or claim file moves. The full gate and CI's mutation table: CI's.
- Steps 16 and 17: no actuator or UI change.

RESULT blocking=0 notes=5
