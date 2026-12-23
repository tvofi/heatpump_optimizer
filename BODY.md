Wires diff-scoped `class_ratchet` evaluation into `tools/pr/ci_predict.py` and `tools/audit/seat/review_packet.py`, and adds an advisory shadow-pilot top-8 open-production-class digest (`<= 1,200` UTF-8 bytes) to `review_packet.py` packets when the three-dot diff touches `custom_components/`.

Reuses `eval_class_ratchet` from `tools/pr/ci_predict.py` inside `review_packet.py` so diff-selection and `ratchet.read_key` parsing have one owner. `review_packet.py` stays pure/deterministic in `build()` with zero clock reads, and `class_ratchet_at`/`open_class_digest_at` archive the target `head` when `HEAD != --head`.

## Head

`857c7d280ed7cf5d872da133add639f71b4ab081` repairs the verdict on `e7631e9abd6111489b7ffb28b6cbf780dff93cce`. Every figure below is measured at this head's code against `origin/main` `733cc7fc7f6e` (2026-12-23T07:45:18Z).

- **Selection.** `class_ratchet_select` covers every file an enumerator opens. The config selects every class, and a diff deleting it is refused. `tests/hastub/**` selects `N-staleness`, and also `N-leaf-imports-solver` and `N-step-grid`, which the verdict's probe could not see: both give their child processes a `PYTHONPATH` of their own. The translations select `N-leaf-imports-solver`; `manifest.json`, an existence test no `open` shows, selects `N-solve-recompute`, `N-stale-step-actuation` and `P2`.
- **The domain rule.** `ci_predict.py --class-reads` runs all 14 enumerators under an audit hook that follows their Python children, and names every tracked file opened whose change would not select its class. The self-test runs the same rule over the 11 classes the config marks `gate_self_test`.
- **The default call.** `class-ratchet` is in `GATED_ARMS`: `prepr.sh` step 6d runs it, `body_push.sh`'s predictor call does not. `review_packet.py handoff`, which `body_push.sh` also runs, still evaluates the selected classes; that is this PR's feature, and its call site states the bound.
- **A missing dependency.** An enumerator stopped by an absent `numpy` or `voluptuous` is reported `UNAVAILABLE`, a note and never a refusal; any other failed import refuses.
- The `prepr.sh` fixture edit is reverted: the gated arm no longer runs there. `review_packet.py`'s redundant final byte cap is deleted.

## Mutation proof

Each mutant is applied in a scratch worktree and run against `ci_predict.class_ratchet_self_test` or `review_packet.py --self-test`. The set is the reviewer's 28, less R11 (its line is deleted), plus 14 on the lines this repair adds.

- 41 of 41 killed. The reviewer's survivors C5, C6, C9, C11, C12, C13, R7, R8, R12 and R14 are now killed.
- The repair's own reverts: config dropped from the selector, `the config selects every ratcheted class` and `a config-only diff recording a count below the tree predicts refusal` fail; each `tests/hastub` scope dropped, the stub select check fails; the arm ungated, `runs under --record-self-tests and by name, never on a default call` fails; the hook not following children, `the hook follows a child process given a PYTHONPATH of its own` fails.
- `handoff drops unavailable` first survived; the check `handoff under a python3 without voluptuous` was added for it and kills it.

## Null control

- Non-production diff over a tree holding a planted seam: no enumerator runs, rc 0, no notes, in the predictor and in `handoff`.
- Clean production diff: the selected classes run and pass, rc 0, in both.
- `docs/guide.md` and an empty diff select no class; `services.yaml` selects only `N-step-grid`; a nested package module selects no top-level-only class.
- A tree with no config, untouched by the diff, predicts nothing; the same tree with the deletion in the diff is refused.
- A failed import of `heatpump_optimizer.gone` is refused where one of `voluptuous` is a note.
- The domain rule fed a read outside every scope, and a class with no reads, names both. Before the scopes were added it named 66 unselected reads (37 stub files and `translations/en.json` for `N-leaf-imports-solver`, 28 stub files for `N-step-grid`).

## Figures

- `python3 tools/pr/ci_predict.py --class-reads`: `CLASS READS: 14 class(es), 0 unselected read(s), 0 stopped early`; with this repair's scopes for `N-leaf-imports-solver` and `N-step-grid` absent it named 66.
- The verdict's two cases on the real tree, `ci_predict.py --base HEAD~1 --only class-ratchet`: `N-finally-return` re-recorded to 0 gives rc 1, `seams=1 above recorded 0`; a raise in `tests/hastub/homeassistant/util/dt.py` gives rc 1, `N-staleness: enumerator printed no flagged= line`. Both were rc 0 at `e7631e9abd61` (the verdict's logs).
- One comment added to `coordinator.py`, 4-core host, one run each: the default predictor call takes 6.5 s (the verdict: 5 s at the base, 55 s at `e7631e9abd61`); `--only class-ratchet`, all 14 enumerators, takes 86 s.
- The same edit under a `python3` without `voluptuous`: default call rc 0 in 7.4 s; `--only class-ratchet` rc 0 with `CLASS RATCHET UNAVAILABLE N-staleness`.
- `python3 -I tools/audit/seat/review_packet.py --self-test`: `165 checks, 0 failed`.
- `python3 -I tools/pr/ci_predict.py --self-test`, under a `python3` without `voluptuous`: `0 failed`.
- `bash tools/pr/prepr.sh --self-test`, on Linux with `voluptuous`: `608 passed, 0 failed`.
- `selftest_wiring.py --check`: 0 unwired, 0 index gaps. `roster_lib.py --self-test`: `135 checks, 0 failed`. `ref_privacy.py --check`: `0 refused`. `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `GATE_SCOPE=auto` (`tests/closure.py select`, before the scope recording joined the diff): `MODE: SCOPED -- 0 script(s) run`.
- `ci_predict.py --base origin/main --only selftest-scope`: rc 0 with both recordings in place. `bash tools/pr/prepr.sh` with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`: rc 0, the code steps reported skipped.
- `python3 -I tools/audit/archscore/gate.py` over `d7de0b05fb22..857c7d280ed7`: `PASS: dS +0.0000 NULL, no gate metric rose`.

## Red checks

- `governance / instrument-self-tests` at `9e1cd56edd92`, two steps. Roster library: `tools/pr/ci_predict.py:1461: module constant: round11`, a round literal in a `tools/` default; fixed by `29f7f12df603`, and `roster_lib.py --self-test` prints `135 checks, 0 failed`. Pre-PR self-check: `607 passed, 1 failed` (`an unpinned site warns, never refuses`), the class-ratchet arm running its enumerators on a fixture branch under a `python3` without `voluptuous`; fixed by removing `class_ratchet.json` from that fixture, and `prepr.sh --self-test` prints `608 passed, 0 failed` on a macOS host, which may have `voluptuous`. Cheaper detector: the two self-tests run before the handoff, a few minutes.
- `tests / graders-head-copy` at `9e1cd56edd92`: cancelled at its `timeout-minutes: 10` bound, in the `field_coverage.mjs` step. No finding was printed; no cheaper detector is known.
- `ci_predict.py --self-test` on that macOS host prints `5 failed` (agreement-lane arms) both at this head and at `9e1cd56edd92`, whose CI run passed those arms.
- No check has run at this head. Predicted before the handoff and repaired: `ci_predict.py --only selftest-scope` named `ci-predictor` and `review-packet` UNDER-SCOPED, since their self-tests now run the enumerators; both are re-recorded in `tools/ci/selftest_closures.json`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


