Fix review: merge 6ca319baea0f518493b35bff689ccec5170bcead

bus-nonce: c65e1524cbe4a01d843563ff86567947
pending-ci: gate

Round 2 of review, scope `delta` over f446f34269da02ce487dd7f3a4bf68b77e5f7ac3. The delta touches no `custom_components/` file, so nothing widened it. Every point of the previous verdict is resolved.

## Previous verdict, point by point

1. **P11 blindness: resolved.** The lambda and held-object plants that passed at 2 now read 20 above 19 when appended to the real package (`ev/p11-plants.txt`). Removing `not delivers_to(...)` from `_command_frequency` now fails `tests/class_ratchet.py P11` (`ev/mutants.txt`). The movement 23 to 19 is accounted for: the body's guard lines, sole callers and no-device-write entries were read in the source and hold (`ev/dispositions.txt`).
2. **`D14-s2-03` and `D14-s2-02`: resolved.** The finder's harnesses, base then head: `post_write_log_escape` 1, 0; `dup_method_dropped` 1, 0 (`ev/finder-harnesses.txt`).
3. **Missing controls: resolved.** With each named return-code guard or enumerator shape disabled in turn, the gate check exits 1 (`ev/delta-mutants.txt`). The one exception is the step-grid missing-file guard, which is equivalent: python exits 2 on a missing file and the return-code guard refuses it. With both removed, the control fires.
4. **Notes: resolved.** The `tests/features.py` arm is back in the `N-staleness` barrier, no `issue: 0` is left, and `bugclasses.json` changes only nine entries, all classes this change counts.

## Findings

- Residual: `n_restore_race._is_cached` accepts any attribute write as "kept". A `_store` that builds a store per call and also assigns it to an attribute nothing reads goes from seams=1 to seams=0 (`ev/verify_findings.txt`). No production site is in that shape at this head. Precondition for a repair: a lookup of the same attribute is required, and that fixture reads 1. Carry: #4751
- Residual: `N-restore-race` does not list `coordinator.py` 8076 `_async_load_price_model`, which awaits a load and then calls `self._price_learner.restore(stored)` with no release check; siblings that apply the value by plain assignment are listed. An effect made through a method call is not read. The round-1 head missed it too. Whether the site does harm was not measured. Control: a fixture applying the loaded value by a method call must read 1. Carry: #4751
- Residual: Arms of the controls that are themselves unpinned: with any one of these disabled the gate check stays at exit 0. In `ratchet.py`, the null value check, the perturbation value check and the `says` comparison of `refusals`; in `tests/class_ratchet.py`, adding refusal failures to the exit code. The first two are the same on main. Control: `exit_controls` entries whose null prints 1, whose perturbation does not move, and whose refusal text differs. Carry: #4738
- Residual: Enumerator arms with no plant (disabling each leaves exit 0): P11's polarity for an enclosing `if` (`p11-guard-any-if`), `n_order_coupling`'s method arm of unload-order and cancel-no-await, `n_step_grid`'s callee lookup of namesakes, and `n_unbudgeted_background`'s late in-flight `if`. The P11 arm behaves correctly at this head: four polarity plants read as they should (`ev/p11-plants-2.txt`). Carry: #4738
- Residual: Unsafe shapes that `n_order_coupling`, `n_record_before_send` and `n_unbudgeted_background` read as 0, at the round-1 head as well: a cancel on an attribute, a mutation inside `try` or `async with`, a discarded admission result. Fixtures and outputs are in `ev/delta-mutants.txt`. Carry: #4738

## Evidence

- RESULT counts: `tests/class_ratchet.py` prints `RESULT classes=18 controls_run=15 void=2 failed=0`, and all 11 counts in the body reproduce. No class main already records has a higher count.
- RESULT P11: `seams=23`, `flagged=19`; null 0 and 17 plants at 1 each (`ev/p11-tree.txt`, `ev/p11-controls.txt`).
- RESULT reviewer's P11 mutants: 9 run beside an unmutated control, 8 killed, 1 survived (listed above).
- RESULT reviewer's P11 plants on the real package: 12 of 14 read as expected. The other two, a write recorded before it is sent in a loop and a record made with `setattr`, are outside the seam the module states.
- RESULT finder harnesses: the rest match the body too: `false_unsnapped_writes` 2, 0; `missing_step_grid_rc` 0, 1; `phantom_no_clear_seams` 1, 0; `unrun_control_classes` 3, 3. The null runs read 0 at both ends.
- RESULT self-tests: enumerate 167 arms, product_reads 87 arms, check-wave-script 310 passed, fold_ledger 0 violations, structure passed, `policy_lint --budgets` exit 0 (`ev/figures.txt`).
- RESULT merge: `git merge-tree --write-tree origin/main` exits 0 against 733cc7fc7f; the driver resolved `tests/closures.json` as a set.
- RESULT protected files: no VERSION, notes, golden, budget or production file is in the diff, so no drift or claim is owed.
- Not re-derived: the 589-function guard corpus, which the body says was run by hand and is not committed; `ci_predict.py`, the closure selection and the seven selected scripts, left to CI.
- Provenance: the mutants and plants are the reviewer's own (`ev/mut.py`, `ev/plants.py`, `ev/plants2.py`), not the finder's. The dispositions, finder runs and delta mutants were carried out by delegated readers; the two restore-race findings were re-run by this seat.
- RESULT carry audit: 5 routed, 0 bad, read with `--roster-ref origin/handoff/audit-r12-roster`. Without that flag the tool resolves the round-11 roster branch, where #4751 and #4738 have no owner.
- RESULT CI: polled from 09:02 to 09:30 UTC; `classify --pr 4839` last printed `WAIT ... pending: gate red: none` (`ev/classify.txt`). The head was unchanged on a re-read at 09:30.

Posting note (dispatch seat): at this head arch-score, budget-raise-gate and one gate run show CANCELLED because the programme's own queue rule cancelled them; they are not results. The stand-in ciproxy/4839-6ca319ba is PASS at this exact head, and its owed-reds list names arch-score, budget-raise-gate and gate.
