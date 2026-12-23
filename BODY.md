Wires diff-scoped `class_ratchet` evaluation into `tools/pr/ci_predict.py` and `tools/audit/seat/review_packet.py`, and adds an advisory shadow-pilot top-8 open-production-class digest (`<= 1,200` UTF-8 bytes) to `review_packet.py` packets when the three-dot diff touches `custom_components/`.

Reuses `eval_class_ratchet` from `tools/pr/ci_predict.py` inside `review_packet.py` so diff-selection and `ratchet.read_key` parsing have one owner. `review_packet.py` stays pure/deterministic in `build()` with zero clock reads, and `class_ratchet_at`/`open_class_digest_at` archive the target `head` when `HEAD != --head`.

## Head

`fc812189c61a66298ac9ed00e07f6d695a4d1907` merges `origin/main` `ed93672c0413` (2026-12-23T17:12:37Z) into `efb26448b4d2` and repairs what that merge breaks. Figures are measured at this head's code unless a line names another.

- **The break.** Main gained the classes `N-order-coupling`, `N-record-before-send`, `N-restore-race` and `N-unbudgeted-background`. `ci_predict.py` held the read scopes in `CLASS_READS`, a second table keyed by class id, with no entry for them; a class with no entry is selected by every diff, so 12 checks of the self-test failed.
- **The scopes have one owner.** `CLASS_READS` is deleted. Each class in `dev/audit/config/class_ratchet.json` declares its own `reads`, the 14 old scopes unchanged. The four new classes read `pkg_py`: each enumerator globs the package's top-level `*.py` and nothing else in the tree.
- **A missing scope fails by name.** `tests/class_ratchet.py` refuses a class whose `reads` is absent, empty or no list of scopes, in the pull request that adds the class; `ci_predict.py --self-test` names it too. The selector still selects such a class on every diff.
- **A later class breaks no other check.** The self-test's exact selections are held over the 18 classes they were written for.
- **Alternatives.** Four entries in `CLASS_READS`: the next class breaks it again. Deriving the scope by running the enumerator under the read hook at prediction time: it runs every enumerator, the cost the selection exists to avoid, and `manifest.json` is an existence test the hook does not see.
- **Selection.** The config selects every class, and a diff deleting it is refused. `tests/hastub/**` selects `N-staleness`, `N-leaf-imports-solver` and `N-step-grid`; the translations select `N-leaf-imports-solver`; `manifest.json` selects `N-solve-recompute`, `N-stale-step-actuation` and `P2`.
- **The domain rule.** `ci_predict.py --class-reads` runs all 18 enumerators under an audit hook that follows their Python children, and names every tracked file opened whose change would not select its class. The self-test runs the same rule over the 15 classes the config marks `gate_self_test`.
- **The default call.** `class-ratchet` is in `GATED_ARMS`: `prepr.sh` step 6d runs it, `body_push.sh`'s predictor call does not. `review_packet.py handoff`, which `body_push.sh` also runs, still evaluates the selected classes.
- **A missing dependency.** An enumerator stopped by an absent `numpy` or `voluptuous` is reported `UNAVAILABLE`, a note and never a refusal; any other failed import refuses.

## Mutation proof

On the lines this repair adds, each mutant applied by hand in a scratch worktree at `842d23d946f8` (this head's code; the later commit is a recording), against `class_ratchet_self_test` with `class_reads` stubbed, or `tests/class_ratchet.py N-dropped-refresh`. Both read green unmutated.

- Killed, 8 of 9: in the selector, an empty list taken as a scope, a string taken as a scope, and an undeclared class skipped (`a class with no reads, or one that is no list, fails closed`); in `undeclared_reads`, the list, empty, blank and str tests each dropped, and the function naming nothing (`FAIL reads:`).
- Survives, 1 of 9: `main()` not calling `reads_controls()`. It removes a control, not a behaviour, as for `judge_controls` and `exit_controls` beside it.
- The refusal loop in `main()` is driven by the null control below, on the real config.
- The arm's own 41 mutants were 41 killed at `857c7d280ed7`; not re-run here.

## Null control

- `reads` removed from `N-restore-race`: `tests/class_ratchet.py N-restore-race` prints `FAIL N-restore-race: its entry in class_ratchet.json declares no reads`, rc 1; the self-test names it and returns to 12 failures.
- A planted class `N-future` with no `reads`: refused by name in `tests/class_ratchet.py`, and 1 self-test failure, the check that names it.
- The same class with a scope wider than any here (the package, the stubs, the manifest, `docs/*`): 0 failures in both.
- Non-production diff over a tree holding a planted seam: no enumerator runs, rc 0, no notes, in the predictor and in `handoff`.
- Clean production diff: the selected classes run and pass, rc 0, in both.
- `docs/guide.md` and an empty diff select no class; `services.yaml` selects only `N-step-grid`; a nested package module selects no top-level-only class.
- A tree with no config, untouched by the diff, predicts nothing; the same tree with the deletion in the diff is refused.
- A failed import of `heatpump_optimizer.gone` is refused where one of `voluptuous` is a note.
- The domain rule fed a read outside every scope, and a class with no reads, names both. Before the scopes were added it named 66 unselected reads (37 stub files and `translations/en.json` for `N-leaf-imports-solver`, 28 stub files for `N-step-grid`).

## Figures

- `python3 -I tools/pr/ci_predict.py --self-test`: `0 failed`. At the bare merge `8f0f907f86f3` its class-ratchet part, run alone, reads 12 failed.
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`, all 18 classes in two halves: `failed=0` in each. The bare merge reads `failed=0` too.
- `python3 tools/pr/ci_predict.py --class-reads`: `CLASS READS: 18 class(es), 0 unselected read(s), 0 stopped early`.
- `python3 -I tools/audit/seat/review_packet.py --self-test`: `165 checks, 0 failed`.
- `python3 tools/ci/selftest_scope.py record --step ci-predictor`: four enumerators added to its recording, which `ci_predict.py --only selftest-scope` had named UNDER-SCOPED. After it: rc 0, no red predicted.
- `ci_predict.py --base origin/main --only class-ratchet`: rc 0, no red predicted, all 18 classes run.
- `bash tools/pr/prepr.sh --self-test`: `628 passed, 0 failed` on Linux.
- `selftest_wiring.py --check`: 0 unwired, 0 index gaps. `roster_lib.py --self-test`: `135 checks, 0 failed`. `ref_privacy.py --check`: `0 refused`. `tests/closure.py selftest`: 137 pins passed. `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `tests/closure.py select`: `MODE: FULL`, because the diff changes `tools/ci/selftest_closures.json`; CI runs it, not this seat.
- `python3 -I tools/audit/archscore/gate.py --base ed93672c0413 --head 842d23d946f8`: `PASS: dS +0.0000 NULL, no gate metric rose`.
- Call times, taken at `857c7d280ed7` with 14 classes and not re-run: one comment added to `coordinator.py`, the default predictor call 6.5 s, `--only class-ratchet` 86 s.

## Red checks

- `governance / instrument-self-tests` at `9e1cd56edd92`, two steps. Roster library: `tools/pr/ci_predict.py:1461: module constant: round11`, a round literal in a `tools/` default; fixed by `29f7f12df603`, and `roster_lib.py --self-test` prints `135 checks, 0 failed`. Pre-PR self-check: `607 passed, 1 failed` (`an unpinned site warns, never refuses`), the class-ratchet arm running its enumerators on a fixture branch under a `python3` without `voluptuous`; fixed by removing `class_ratchet.json` from that fixture, and `prepr.sh --self-test` prints `608 passed, 0 failed` on a macOS host, which may have `voluptuous`. Cheaper detector: the two self-tests run before the handoff, a few minutes.
- `tests / graders-head-copy` at `9e1cd56edd92`: cancelled at its `timeout-minutes: 10` bound, in the `field_coverage.mjs` step. No finding was printed; no cheaper detector is known.
- `ci_predict.py --self-test` on that macOS host prints `5 failed` (agreement-lane arms) both at `857c7d280ed7` and at `9e1cd56edd92`, whose CI run passed those arms.
- The stand-in run at `efb26448b4d2` over main `e24da1b7f0dc` (`ciproxy/4830-efb26448-r2`), two reds. `ci-predictor`, 12 failed: the missing scopes, repaired here. `tests/class_ratchet.py`: main's own, `N-swallowed-failure` reads 56 above its recorded 54 at `e24da1b7f0dc` without this branch, and #4808 repaired it on main. Five more self-tests (`prepr`, `open-pr`, `pr-args`, `beatd`, `update-pr`) exited there with missing `bg/` files, which its notes call a possible replay fault.
- `governance / wave-script` at `efb26448b4d2`: the agreement lane read `unregistered=1`, one hunk-header grammar in both `tools/audit/rca/r11-class-open-axis/hunks.py` and `tools/pr/hunks.py`. Main renamed the first to the second, and the job restored main's copy beside this branch's older one. The merge carries the rename; `python3 -I tools/policy/agreement_py.py --run` at this head reads `unregistered=0`. No cheaper detector: the red comes from main moving after the push.
- Cheaper detector for the missing scopes: none existed at the merge that added the classes; `tests/class_ratchet.py` is now that detector.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
