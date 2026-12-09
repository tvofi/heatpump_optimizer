Fix review: blocked 3ef958909f27dd96fd2c0bb7b29f165a7fb01626 code-defect: fold's module-global _FOLD_CTX races when precheck's base_trace thread and the head's trace_steps fold concurrently

bus-nonce: d66792d79c53131a1eac1f54ec02642b

## Block

`tools/ci/selftest_scope.py` `fold()` now passes its per-call arguments to `_fold_file` through the module global `_FOLD_CTX` (set at :652, cleared in `finally` at :661, read at :613). `fold()` is not called from one thread only: `precheck` (reached by `tools/pr/ci_predict.py:724`) starts `base_trace` (:974), which runs `trace_steps` -> `fold` (:915) in a `threading.Thread` (:992) over the merge base's scratch clone, while the main thread runs the head's own `trace_steps` -> `fold` (:1043) over a different root. When the two folds overlap, one call's `finally` clears the other's context (`TypeError: fold_trace() missing 5 required positional arguments`), or one call's in-process files or forked pool read the other call's `root`/`tracked` set, folding undecorated paths against the wrong tree. Before this diff `fold` passed these as locals and was thread-safe.

Measured with `ev/race.py` (reviewer-built, not the finder's): two threads fold two git roots concurrently, 150 000-line traces of undecorated opens, each result compared with that root's serial fold.
- head `3ef958909f27dd96fd2c0bb7b29f165a7fb01626`: jobs=1 1/20 and 2/50 concurrent folds failed, jobs=4 1/20, every failure the TypeError above (`ev/race_head.txt`).
- null control, merge base `d6da72aa`'s `selftest_scope.py`: 0/20 and 0/50 (`ev/race_base.txt`).

No self-test arm drives two concurrent folds, so the four new arms pass under the defect. Repair direction (the fixer's call): keep the context per call, e.g. pass it through `Pool(initializer=...)` or a `functools.partial` with the in-process branch using locals, or serialise `fold` with a lock; then add a check that drives two concurrent `fold`s over different roots and fails at this head.

## Evidence

- RESULT mutation: the body's mutants re-run by hand at the head against `python3 -I tools/ci/selftest_scope.py --self-test`; each was killed: `jobs == 1` -> `jobs == 2`, -> `True`, the `min(..., len(files)) or 1` clamp dropped, `int(env) > 0` -> `>= 0`, the uncountable-CPU fallback `or 1` -> `or 2`, and `_fold_file` dropping `trace_state` (9 failed) (`ev/mutants.txt`).
- RESULT null control: the self-test prints 182 checks with 0 failed at the head (`ev/selftest_head.txt`). The body's base figure of 178 was not re-taken.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS` (`ev/vacuous_probe.txt`).
- merge-tree with origin/main: clean (exit 0). VERSION, the manifest and RELEASE_NOTES are untouched. The diff has no `custom_components/` path, so no kernels or D12 matrix are owed.
- Finder's harness: none named. `dev/audit/harnesses/r11_selftest_timeout.py` is the fixer's own instrument. Its census figures (60.8 to 118.4 min, 85.5 vs 78.9 median sums, fold 54.9 s vs 25.3 s) were not re-derived, so they are not verified.
- CI: `merge_train.py classify 3ef958909f27dd96fd2c0bb7b29f165a7fb01626 --pr 4203` printed `WAIT ... pending: gate red: none` through 16:54Z. I stopped polling once the code block was established, so this verdict does not rest on CI.
- Review round: first.
