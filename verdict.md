Fix review: blocked f6b680b606923372ff3dbed150c3043be2e49305 correctness: a restart changes which experiment an armed system identification runs, so the fit a user armed comes back as the ceiling probe that just missed

Round 1 of #4843, full scope. This sha is a local merge and is not pushed: it merges the pull request's head 3a00e18d32d81381aae3db0eb2f99f2d76431ab5 into the batch da7d20be5edd0dacec41f8c16ef4565ab7d79b22. I reviewed `git diff da7d20be f6b680b6` and the resolution against both parents. The block is in the pull request's own code, so it holds at 3a00e18d too. The resolution itself is sound.

pending-ci: gate. No cloud test has run on this merge.

## Block

**`SystemIdentification.restore_state` does not restore the armed kind; it decides again.** It calls `arm_from_config`, which runs `armable` and overwrites the `kind` read from the store. Only the sweep is passed on. #4456 states the property as: every field that gates or carries an arm survives, `kind` named among them. Two ways it fails, both driven on real coordinators (`ev/restart_kind.py`, `ev/restart_kind.txt`):

1. Always, whichever store loads first. A ceiling probe that meets a flat price aborts with "the next press arms the fit". The next press arms the fit, and that arm clears `probe_missed` as designed, so the store holds `kind: fit, probe_missed: false`. After a restart or an options save the experiment is armed as `ceiling_probe` again, since the top is still unlearned and `probe_run` was never set. The user's fit is gone and the same probe can miss again. Without a restart it stays `fit`.
2. Depending on load order. `learner_samples` comes from the thermal store, and the two stores are read by separately spawned tasks. On a converged house whose last probe missed, the armed `ceiling_probe` survives when the thermal store lands first and becomes `fit` when the accuracy store does. `_may_start` then drops a fit on a converged house, which is the lost arm #4456 reports.

The check "an armed sysid record re-arms and keeps its stored last attempt" restores a record with `kind: fit` and compares only `phase` and `last_attempt`, so it does not see this.

To clear it: re-arm the stored kind instead of choosing one again, so the restored arm does not depend on the learner's sample count. Assert `kind` after the restart for a fit armed behind a missed probe, and for both load orders. Carry: R12-SEAM-learners-admission

## Findings

Note: features-model-red-on-this-machine: `tests/features_model.py` on this merge reads 1 of 359 failed, the physics oracle subprocess (`flat-price 1z valved`, an expected failure that passes). `tests/physics_metamorphic.py` gives the same single failure on da7d20be and on main ed93672c0413, so it is not this diff's. I did not look for its cause; the cloud test on Linux decides whether it is this machine. Carry: dismissed: identical on main and on the batch without this pull request

Note: stale-body: the body names 3a00e18d as its head and its figures are from earlier heads. It has to name the pushed merge. Carry: dismissed: set when the merge is pushed

Note: class-ratchet-owed: the body says `tests/class_ratchet.py` reads N-stale-step-actuation 31 against 30 until topic `r12-instr-stale-step-precision` lands. I did not run it on this merge. Carry: dismissed: the cloud test on the merge shows it

## The resolution

- One hand-resolved conflict, in `tests/features_model.py`: both sides appended sections before the closing line. Both blocks are whole. Apart from the conflict markers the merge adds the `)` that closes the batch's last check, which the sides shared, and one blank line.
- `tests/structure_budgets.json` was resolved by the ledger driver, both deltas applied: `class_excess_loc` 16322 and `max_class_loc` 7375. RESULT measured on the merged tree: all 21 metrics equal their caps (`ev/structure_measure.txt`).
- The pull request's own patch, before and after the merge, was compared by reading the merge's remerge diff: no other file was resolved by hand.

## Evidence for the rest, which I find sound

- #4457: the override is recorded after the band accepts the target and saved before the options write. A target set by anything else records nothing.
- #4444: the room-source store is in the reset, the undo and the wait-for-read lists, in matching order, and is flushed after the unload.
- #4698, #4697: the override asks the freeze table first; the hybrid row now also covers `PLANT`, whose two readers are both tank temperatures.
- The quiet-period arithmetic moved to `ComfortLearner.observe_quiet_period` with the same guards in the same order.
- `async_update_thermal_params` now saves both learners before the write that reloads the entry.
- RESULT `tests/features_actuation.py`: 212 checks, all passed. `tests/features_model.py`: every section of this pull request passed.
- RESULT mutants of mine, 5 of 5 killed (`ev/reviewer_mutants.txt`): the override not recorded, recorded but not saved, the room-source store not voided, not flushed, the freeze gate off.
- `VERSION`, the manifest, the notes, goldens and claim files are untouched.
- Not run: the finder's harnesses, `tests/features.py`, `tests/entities.py`, `tests/finite_boundary.py`, `tests/guard_pins.py`, `tests/golden.py`, `tests/stress.py`, the mutation table, the gate.
