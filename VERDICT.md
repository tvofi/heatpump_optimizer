Fix review: merge d6ea9fadadcdf37b094ebe553cf8f590c3857d58
bus-nonce: 1770adb1

Round: 1
Branch: refs/heads/handoff/r12-batch-v-dev
Head: d6ea9fadadcdf37b094ebe553cf8f590c3857d58
Dispatch base: 0e416f880c488d0d67600b2907b38a4f490a7830 (PR #4982)
Live origin/main: b94d5b453d8fe8f802266602f403484c6741490f (PR #4963)
Merge-base (origin/main, HEAD): 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af

## Scope and diff check
- `d6ea9fadad` beyond `0e416f880c` (PR #4982): 8 files, +27/-28 (`.claude/workflows/web-fix-wave.js`, `.claude/workflows/web-fragments.md`, `.claude/workflows/web-stamp.js`, `.claude/workflows/web-triage.js`, `.github/workflows/tests.yml` comment, `tests/README.md`, `tests/entities.py` comment, `tests/run.sh` comment). Zero overlap with `0e416f880c..b94d5b453d` (#4963).
- Full three-dot diff vs `origin/main` (`0a62438dcd...HEAD`): 14 files, +813/-97 (the remaining 6 files and hunks already merged in `0e416f880c` / #4982; `git diff 0e416f880c HEAD` matches `git show d6ea9fadad` plus deleted `dev/programme/delivery/4982.md`).
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`: untouched (`ev/git_checks.txt`).
- `custom_components/`: untouched (`ev/git_checks.txt`); `fix-review.md` step 18 (added on `origin/main` after `0a62438dcd`) and steps 1, 2, 4, 16, 17 have no production delta in scope.
- `git merge-tree --write-tree 0e416f880c HEAD`: `0a72a282e35b2c6238c9c38f8923306ddd4e6843`, rc=0.
- `git merge-tree --write-tree origin/main HEAD`: `3c6db50cf2a31c8f3f679f953ffd1d1b394d42f2`, rc=0.

## Checks run
RESULT fragments_sync=PASS rc=0 (13 canonical fragments match across 3 scripts; ev/fragments_policy.txt)
RESULT policy_lint_budgets=PASS rc=0 (tests/README.md 438/800 lines ~6636/6686 tok; web-fragments.md 151/168 lines ~2387/2427 tok; all 5 aggregate caps within band; ev/fragments_policy.txt)
RESULT brief_lint=PASS rc=0 (0 errors across 42 files, all fixture/self-test arms ok; ev/brief_lint_summary.txt)
RESULT comment_ratchet=PASS rc=0 (base=0a62438dcd9d files=262 long_units_base=1909 long_units_head=1908; ev/comment_ratchet.txt)
RESULT install_replay_selftest=PASS rc=0 (20/20 checks passed; ev/install_replay_selftest.txt)
RESULT ref_privacy_check=PASS rc=0 (806 lines judged, 0 refused; ev/privacy_tmp.txt)
RESULT ref_privacy_guard=PASS rc=0 (strict over 0a62438dcd9d; ev/privacy_tmp.txt)
RESULT tmp_paths_check=PASS rc=0 (0 refused, 0 stale allow entries; ev/privacy_tmp.txt)
RESULT doc_claims=PARTIAL rc=-1 (lines 1-618 had 0 failures before 600s command timeout inside check_supported_installs(); recorded CI runtime 444.9s; standalone si_block_drift=[], si_unnamed_gates=[], si_unreferenced=[], enumerate.py --self-test --production rc=0 passed; standalone si_plan_published reached planted solve failure before 600s timeout; ev/doc_claims_partial.txt, ev/doc_claims_si_block.txt, ev/doc_claims_tail.txt)
RESULT merge_tree_origin_main=PASS rc=0 tree=3c6db50cf2a31c8f3f679f953ffd1d1b394d42f2 (ev/git_checks.txt)
RESULT merge_tree_dispatch_base=PASS rc=0 tree=0a72a282e35b2c6238c9c38f8923306ddd4e6843 (ev/git_checks.txt)
RESULT readme_live_queries=PASS (ha_contract DIVERGENT, golden 50 6 57, gate_lock MACHINE_MEASURING=(tests/stress.py, tests/harness_headers.py), 4 Node harnesses default HPO_PLANDATA, threadpoolctl pinned; ev/readme_queries.txt)

## Notes
Note: pre-existing-closure: `dev/audit/config/bundles.json` is read at top level by `tests/entities.py:21651` (merged in #4982, `0e416f880c`, untouched by `d6ea9fadad`) and by `tools/replay/install_replay.py --self-test`, yet `closure.is_inert("dev/audit/config/bundles.json")` is `True` (not in `tests/closure.py` `INERT_EXCEPT`), absent from `closures["tests/entities.py"]` and `inert_reads["tests/entities.py"]` in `tests/closures.json`, and absent from `tests/closure.py` `replay_reach` (`closure.py select --files dev/audit/config/bundles.json` returns 0 scripts; `replay-reach` returns `replay=false`; `closure.py affected` returns `REDERIVE tests/entities.py`; `ev/closure_bundles.txt`). Carry: dev/governance/rules/gate-scoping.md
Note: harness-minor: `tools/replay/install_replay.py` `Probe.copying` (merged in #4982, untouched by `d6ea9fadad`) keys pending iteration by `id(obj)` without clearing on partial iteration or GC reuse. Carry: tools/replay/install_replay.py
Note: prose-minor: `tests/README.md` omits `NEVER_LIGHT` (`.github/`) and git-quoted paths when summarizing `tools/ci/prelude.py`'s `light()` gate for `GATE_SCOPE=auto` and `browser` `STAND_DOWN`. Carry: tests/README.md
Note: comment-minor: `tests/entities.py:21649` states the two-tree replay is run by hand and `--self-test` runs in `replay`, without mentioning lines 21651-21665 also pin the register and refusals in `entities.py`. Carry: tests/entities.py
Note: doc-claims-timeout: full `tests/doc_claims.py` hit the 600s command timeout inside `check_supported_installs()` under shared VM load (lines 1-618 passed with 0 failures; standalone `si_block_drift`, `si_unnamed_gates`, `si_unreferenced`, and `enumerate.py --self-test --production` all passed; CI `doc_claims.py` recorded 444.9s). Carry: tests/doc_claims.py
