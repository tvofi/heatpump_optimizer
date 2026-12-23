Implements four CI critical-path speedups (`A5` + `B5`) without weakening any required gate (`gate` remains required and unscoped on full `main` pushes), plus two repairs (`r2`) for the cloud `prepr` receipt (`handoff/prepr-r12-owner-ci-fastpath-v2` @ `90c41ad2f6ab:RECEIPT.md`):

**Authorisation.** The code and this body cite an owner authorisation of 2026-12-22 for these changes. `dev/programme/RULINGS.md` does not record it, so nothing in the tree verifies it. tvofi's review of the code-owned paths settles it.

1. `.github/workflows/ci.yml`: restores `CI-main` coalescing on `push` attempt 1 with `cancel-in-progress: false` (owner 2026-12-22, revisiting the 2026-11-25 retirement of CI-5), leaving `CI-pr-<number>` (non-bot `synchronize` attempt 1, `cancel-in-progress: true`) and `CI-<run_id>` (every other run and re-run) unchanged. Updates only exact pin assertions in `tests/entities.py` (`_ci_umbrella_defects`, `_CI_PLANTS`, `_CC_COALESCED`, and adjacent comments).
2. `.github/workflows/merge-main.yml` and `tools/pr/merge_main_bot.py`: requires `mergeable_state == "dirty"` when present alongside `mergeable is False`, skips refreshing heads whose `head_sha` already has a green (`completed`/`success`) or active (non-`action_required`) `ci.yml` run (`skip-already-green` / `skip-ci-active`, fail-closed `skip-ci-unread` on refresh), and adds the `existing-ci` step before dispatch so token-push dispatches never duplicate an existing green/active run at the same SHA (fail-open to dispatch on API errors).
3. `.github/workflows/tests.yml`: keeps incremental PR `tests / closures` recording through `closure-scope` (`--scripts-from`, full derivation on non-light `main` pushes), and adds fail-closed guards in `Re-record the closures` refusing non-Linux hosts (`uname -s != "Linux"`) and empty `SCOPE_SCRIPTS` when `SCOPE_CASE == "scoped"`.
4. `.github/workflows/governance.yml` and `tools/ci/prelude.py`: scopes PR and light-push `instrument-self-tests` strictly to diffs touching `tools/` or `tests/` (`SELFTEST_PREFIXES`; empty/unread fails closed), skips runner allocation when `inputs.selftests == 'none'`, and preserves `schedule` and non-light `main` push runs.
5. `tools/pr/prepr.sh` (`r2`): bounds `summary_end`'s `elapsed` self-test check between `1000` and `$SECONDS` read immediately after `summary_end` (`AFTER`), eliminating scheduling-pause flakes (`1002s` on a heavily loaded runner) while still rejecting constants and absent values.
6. `tests/entities.py` (`r2`): rewords `_PT_EXEMPT["tools/audit/seat/gh_read_run.py"]` prose from `in --self-test` to `in its self-test` so `ci_predict.self_test_hosts` stops falsely matching `tools/ci/prelude.py` (11 lines above), `tools/ci/codescan_wait.py` (6 lines above), and `tools/audit/seat/gh_read_run.py` (2 lines above) within `SELF_TEST_WINDOW = 12`. It adds no closure entry for those three: `tests/entities.py` never runs `prelude.py --self-test` or reads `tools/ci/fixtures/gate_requeued_needs_runs.json`.

## Review round 1, answered

Verdict at `c0ebda6cf2b19dc5016d13ac779af1e4b72ac6e5`, one line per point:

- Block 1, the two `tests.yml` guards: `tests/entities.py` `_rerec_drive` runs the step's own `run:` with `uname`, `git`, `cat` and `derive_closures.sh` stubbed; `_REREC_ROWS` wants a non-zero exit and no recording, each guard on its own rows, and a null control removes each exit in turn.
- Block 2, `merge_main_bot.py existing-ci`: `_mm_joined` runs the existing-ci step's own `run:` with `gh` stubbed, then the dispatch step over the file it wrote (heads with an active, a green, no and an unreadable CI run; token push and PAT push), with a null control.
- Block 3, `prelude.selftests_touched`: two mixed rows in `prelude.py --self-test`, `const.py` with `tools/ci/gate.py` and with `tests/entities.py`, both wanting `picked`.
- Note stale-comment: corrected in `main-cancel.yml`'s header, the `merge_main_bot.py` docstring (also its `mergeable_state` condition) and `merge-main.yml`'s header.
- Note ruling-unrecorded: answered under **Authorisation** above.
- Not asked to be pinned (`bad_chunk_none`, `exhausted_pages`, `gv_drop_schedule`): left as the verdict disposes them; all three still survive.

Sibling sweep, each command run at the head:

- Guard pinned by text only: `git diff $(git merge-base origin/main HEAD)...HEAD -- tests/entities.py | grep -nE '^\+.*( not)? in (step|str\(steps|str\(st)'` returns three lines: a step lookup by name in `_mm_joined`, and two `_mm_defects` lines (the existing-ci call, `ci-present.txt` in the dispatch step). Both of those behaviours are now also executed by `_mm_joined`. The `_rerec_guards_ok` substring check is gone.
- `any`/`all` predicate in the production diff: `git diff $(git merge-base origin/main HEAD)...HEAD -- tools/ | grep -nE '^\+.*\b(any|all)\('` returns `selftests_touched` alone, pinned by the mixed rows.
- Stale text: `git grep -nE 'starts at once|a group per run|CI-main|green (or|/) ?active|green/active' -- .github tools tests/entities.py dev/governance` leaves no line saying main runs start at once (its two `tools/plan/replan.py` hits are about plan admission). It led to one further defect, corrected here: `ci.yml`'s concurrency comment had lost the end of a sentence, and said a started main run is never cancelled, which `main-cancel.yml` can do.

## Head

`9a162b35c3a31171b549bd19ca9e380639dc48ec` adds the round-1 repair to `c0ebda6cf2b19dc5016d13ac779af1e4b72ac6e5` in three commits; production code is unchanged, only comments, a docstring, checks and one `inert_reads` entry.

`c0ebda6cf2b19dc5016d13ac779af1e4b72ac6e5` merges the authored code head `b4c58a628015ff0d02da0424656a8888e6e7c16d`.

`b4c58a628015ff0d02da0424656a8888e6e7c16d` adds one commit to `a3b383331e990c0180d983c1add763fb1c45916a`: it splits one comment sentence in `tests/entities.py` and changes no code.

`a3b383331e990c0180d983c1add763fb1c45916a` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4841.md`. The authored code head is `07bdeae73564bb72ccc0a3b89619cdeac27eb25a`.

`c6b3a78f4c86afc3e51ae79bfaabb62ca315c3a5` merges origin/main `7aaeca63f4` into the authored code head `07bdeae73564bb72ccc0a3b89619cdeac27eb25a` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`07bdeae73564bb72ccc0a3b89619cdeac27eb25a` (repairs `3b5ab7087bc4896aefd09a93d06d491a83ddd6df`, based on `d7de0b05fb22349f9b7c58a4119450266cc92116`). Clean merge tree against `origin/main` (`c6dc0116eab5`, tree `0708d381f528941ddc4f4e63a8d848cb93456972`) and `962631f3ecf2` (tree `88744b939c59a7af643b9d526931d0de38b7d983`).

## Mutation proof

Round 1, at `9a162b35c3a3`: the reviewer's own specs (`ev/harness/` on `probe/rev-4841-fd77d2a8`) through `python3 -I tools/audit/seat/mutant_run.py --copy-tree --spec <spec>`, the command being both tools' `--self-test` and the reviewer's `lazy.py` with the three new check labels added to its selection:

- `prelude`: 9 of 9 killed, `sel_any_to_all` now among them.
- `merge_main_bot`: 15 of 17 killed, `cli_out_empty` now among them; `bad_chunk_none` and `exhausted_pages` survive.
- Workflow specs: 17 of 18 killed, with `mm_out_other_file`, `mm_pat_guard_inverted`, `ts_linux_exit0`, `ts_linux_exit_deleted`, `ts_empty_exit0` and `ts_empty_exit_deleted` now among them; `gv_drop_schedule` survives.
- `SURVIVED NULL` in all five runs, and four comment-only or docstring-only edits (`tests.yml`, `merge-main.yml`, `merge_main_bot.py`, `prelude.py`) survive, so the checks do not key on comments.

Earlier rounds:

Python branch proofs (`python3 -I tools/audit/seat/mutant_run.py --spec <spec> --cmd "bash -c 'python3 -I tools/ci/prelude.py --self-test && python3 -I tools/pr/merge_main_bot.py --self-test'" --copy-tree`, baseline 6.4s, from `3b5ab7087bc4`):

- `SURVIVED NULL`
- `KILLED prelude:selftests_touched_always_true`
- `KILLED prelude:selftests_touched_always_false`
- `KILLED prelude:selftests_drop_tests_prefix`
- `KILLED prelude:outputs_skip_selftests_guard`
- `KILLED mmbot:mergeable_state_guard_off`
- `KILLED mmbot:ci_unread_guard_off`
- `KILLED mmbot:ci_green_guard_off`
- `KILLED mmbot:ci_active_guard_off`
- `KILLED mmbot:head_ci_state_sha_filter_off`
- `KILLED mmbot:head_ci_state_page_bound`
- `KILLED mmbot:existing_ci_heads_drop_active`
- `KILLED mmbot:existing_ci_heads_include_unread`
- `KILLED mmbot:plan_pr_drop_mergeable_state`
- `KILLED mmbot:plan_pr_drop_ci_state`

Workflow pin mutations (executed against `tests/entities.py` predicates, from `3b5ab7087bc4`):

- `KILLED ci:drop_CI_main`
- `KILLED ci:rerun_in_CI_main`
- `KILLED ci:CI_main_cancel_true`
- `KILLED mm:drop_existing_ci_step`
- `KILLED mm:ignore_ci_present`
- `KILLED ts:drop_linux_guard`
- `KILLED ts:drop_empty_scripts_guard`
- `KILLED gv:revert_ist_if`
- `KILLED gv:drop_push_nonlight`
- `KILLED gv:drop_selftests_neq_none`
- `KILLED gv:drop_machinery_neq_false`

`r2` targeted mutations (executed at `07bdeae73564`):

- `SURVIVED NULL` (`prepr.sh:4456-4467` baseline: `t=1000 after=1000 rc=0`; simulated 2s pause: `t=1002 after=1002 rc=0`)
- `KILLED prepr:summary_end_elapsed_0` (`t=0 after=1000 rc=1`)
- `KILLED prepr:summary_end_elapsed_999` (`t=999 after=1000 rc=1`)
- `KILLED prepr:summary_end_elapsed_1005` (`t=1005 after=1000 rc=1`)
- `KILLED prepr:summary_end_elapsed_empty` (`t=EMPTY after=1000 rc=1`)
- `KILLED entities:restore_in_dash_dash_self_test` (`ci_predict.self_test_hosts` returns `['tests/entities.py']` for `tools/ci/prelude.py` instead of `[]`)

## Null control

Round 1: at `c0ebda6cf2b1` the verdict's eight named mutants survive every check (the reviewer's `ev/mut_*.txt`). The in-tree null controls are listed under "Review round 1, answered".

Before applying workflow or production edits (`3b5ab7087bc4`):

- `python3 -I tools/ci/prelude.py --self-test`: exit 1 (`179 checks, 8 failed` on `README.md`, `docs`, `product`, `record row`, `product + record row`, `prefix boundary`, `CI-2`, and record-only light push).
- `python3 -I tools/pr/merge_main_bot.py --self-test`: exit 1 (`TypeError: decide() got an unexpected keyword argument 'mergeable_state'`).
- Unmodified `origin/main` `.github/workflows/ci.yml` under updated `_ci_umbrella_defects`: `["concurrency group under push/None attempt 1 sender hpo-author[bot] renders 'CI-99', want 'CI-main'", ...]`.
- Unmodified `.github/workflows/{merge-main,tests,governance}.yml`: `existing-ci: False`, `ci-present.txt: False`, `uname -s: False`, `SCOPE_SCRIPTS//[[:space:]]/: False`, `instrument-self-tests if: inputs.machinery != 'false'`.
- First run of `_rerec_guards_ok` caught a double occurrence of `uname -s` in the test mutation; tightened to exact `[ "$(uname -s)" != "Linux" ]` (`ok=True mut_uname=True mut_empty=True`).
- `gv:ist_drop_schedule` survived because empty `inputs.machinery` and `inputs.selftests` on `schedule` also evaluate true; `gv:drop_push_nonlight` is killed on `push` with `light='false'` and `selftests='none'`.

Before applying `r2` fixes (at `3b5ab7087bc4`):

- `prepr.sh:4466` old `case "$t" in 1000|1001)` under a simulated 2s pause between `SECONDS=1000` and `summary_end deadbeef`: `t=1002 old_rc=1` (matches cloud receipt `got 1, wanted 0`); new bound `1000 <= t <= after`: `t=1002 after=1002 new_rc=0`.
- `ci_predict.self_test_hosts` on `tools/ci/prelude.py`, `tools/ci/codescan_wait.py`, and `tools/audit/seat/gh_read_run.py`: all returned `['tests/entities.py']` because line 34938 contained `in --self-test` within 12 lines; `ci_predict.self_test_reads` on `tools/ci/prelude.py` reproduced the exact receipt refusal: `[('closures', "SELF-TEST READS UNDER-SCOPED tests/entities.py: tools/ci/fixtures/gate_requeued_needs_runs.json (its run of tools/ci/prelude.py's self-test, recorded by closure._exec_record)")]`.

## Figures

At `9a162b35c3a3`:

- `python3 -I tools/ci/prelude.py --self-test`: `prelude self-test: 181 checks, 0 failed`.
- `python3 -I tools/pr/merge_main_bot.py --self-test`: `merge_main_bot self-test: 103 checks, 0 failed`.
- `python3 -I tools/ci/gate.py --self-test`: `gate self-test: 180 checks, 0 failed`.
- `python3 -I tools/ci/selftest_scope.py --self-test`: `selftest_scope self-test: 185 checks, 0 failed`.
- `python3 -I tools/pr/cancel_superseded.py --self-test`: `cancel_superseded self-test: 88 checks, 0 failed`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; no budget is raised.
- `python3 tests/comment_ratchet.py --base origin/main`: `long_units_base=2250 long_units_head=2250`, `comment_ratchet: OK`.
- `python3 tools/pr/ci_predict.py`: no closures, fast, governance or instrument red predicted. It does not see a child process's file read, so the selected checks were run under `strace -f`: one tracked file was read and not recorded, `tools/pr/merge_main_bot.py`, which is INERT and is now in `tests/closures.json` `inert_reads` for `tests/entities.py`.
- `git merge-tree --write-tree origin/main HEAD` with origin/main at `733cc7fc7f6e`: exit 0.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <body>`: rc 0, scoped by owner ruling, its code and closures steps skipped, so it wrote no receipt.
- The new and changed `tests/entities.py` checks were run through `lazy.py` (11 selected, 0 failed), not through a full `tests/entities.py` run.

At `07bdeae73564` (`r2` checks):

- `bash -n tools/pr/prepr.sh` and `python3 -m py_compile tests/entities.py`: exit 0.
- `prepr.sh:4456-4467` targeted check: `baseline: t=1000 after=1000 rc=0`, `pause-2s: t=1002 after=1002 old_rc=1 new_rc=0`.
- `ci_predict.self_test_hosts` for `tools/ci/gate.py`, `tools/ci/prelude.py`, `tools/ci/codescan_wait.py`, `tools/audit/seat/gh_read_run.py`: all `[]`.
- `ci_predict.self_test_reads` for `tools/ci/prelude.py`: `[]`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (exit 0).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since d7de0b05fb22`.
- `python3 -I tools/ci/prelude.py --self-test`: `prelude self-test: 179 checks, 0 failed`.
- `python3 -I tools/pr/merge_main_bot.py --self-test`: `merge_main_bot self-test: 103 checks, 0 failed`.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-owner-ci-fastpath-r2 --commits HEAD --over origin/main -C .`: exit 0.
- `git merge-tree --write-tree origin/main HEAD`: `0708d381f528941ddc4f4e63a8d848cb93456972` (exit 0); against `962631f3ec`: `88744b939c59a7af643b9d526931d0de38b7d983` (exit 0).

Carried unchanged from `3b5ab7087bc4`:

- `python3 -I tools/ci/gate.py --self-test`: `gate self-test: 180 checks, 0 failed`.
- `python3 -I tools/ci/selftest_scope.py --self-test`: `selftest_scope self-test: 185 checks, 0 failed`.
- `python3 -I tools/ci/shards.py --self-test`: `shards self-test: 28 checks, 0 failed`.
- `python3 -I tools/ci/sweep.py --self-test`: `sweep self-test: 165 checks, 0 failed`.
- `python3 -I tools/pr/cancel_superseded.py --self-test`: `cancel_superseded self-test: 88 checks, 0 failed`.
- `python3 -I tools/audit/seat/ref_privacy.py --self-test`: `ref_privacy self-test: 145 checks, 0 failed`.
- `node tools/policy/policy_lint.mjs --budgets`: exit 0 (`always-loaded: ~3610`, `corpus: ~72268`, `role fixer: ~6268`).
- `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check`: `RESULT uncovered_files=0 count`.
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok`.
- `node tools/policy/fragments_sync.mjs --check`: `FRAGMENTS ok`.
- `node tools/policy/brief_lint.mjs`: exit 0 (`TREEREV ok`, `PLAYBOOK ok`, `REPIN ok`).
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"`: `MODE: FULL` (expected because `.github/workflows/ci.yml`, `.github/workflows/tests.yml`, and `tools/ci/prelude.py` are gate files).
- Modified `tests/entities.py` pin checks executed directly against the tree: `_CI_DEFECTS=[]`, `_CI_PLANT_MISSED=[]`, `_CC_FOUND=[]`, `_rerec_guards_ok` (`ok=True mut_uname=True mut_empty=True`), `_IST_BAD=[]` (`_IST_OLD_BAD` non-empty), `_MM_DEFECTS=[]`, `_MM_NULL` missed `[]`, `_bp_undeclared=[]`, `_mc_shape=True`.
- Baseline measurement of `selftest_scope.select` on `d7de0b05fb`: `delivery row` selected 45 steps (`machinery=True`), `product+row` selected 45 steps (`machinery=True`), `docs` selected 23 steps (`machinery=False`), `CLAUDE.md` selected 23 steps (`machinery=True`), `tools/ci/gate.py` selected 40 steps (`machinery=True`). After change, `prelude.outputs` emits `selftests=none` for all non-`tools/`/non-`tests/` PR and light-push diffs.
- Note on `queued-train` PRs: `tools/audit/seat/merge_train.py` keeps its queue file locally and publishes only a timestamped `refs/heads/train-hold` commit with no PR list; GitHub exposes `mergeable` / `mergeable_state`, so `merge_main_bot.py` restricts refreshes to `mergeable is False` and `mergeable_state == "dirty"` (when present), driver-only conflict-free merges, no verdict held, no pins running, and not already green/active at `head`.

## Red checks

`tests / fast (3.14, 3/4)` (and `gate`, which aggregates it) at `a3b383331e99`: the `doc_claims` comment ratchet, one added comment sentence in `tests/entities.py` over 40 words. Fixed at `b4c58a628015`, where `tests/comment_ratchet.py --base origin/main` prints `long_units_base=2250 long_units_head=2250` and `comment_ratchet: OK`. Cheaper detector: that same ratchet run before the handoff; it needs no recording and runs in minutes.

Cloud `prepr` receipt `handoff/prepr-r12-owner-ci-fastpath-v2` @ `90c41ad2f6ab:RECEIPT.md` against `3b5ab7087bc4896aefd09a93d06d491a83ddd6df` (`PRE-PR: 3b5ab7087bc4896aefd09a93d06d491a83ddd6df 00000000000000000002000010000000000 elapsed=6021s`):

- `self-test` (`1769s`, `607 passed, 1 failed`): `and the result line carries the run's elapsed read from the clock: SECONDS set to 1000 before summary_end prints 1000 or 1001, so a constant fails (got 1, wanted 0)`. Cause: `tools/pr/prepr.sh:4465` accepted only `1000|1001`, which fails when a loaded runner pauses >=2 wall-clock seconds between `SECONDS=1000` and `summary_end`. Fixed at `07bdeae73564` by capturing `SECONDS` immediately after `summary_end` and asserting `1000 <= t <= after`.
- `ci predict` (`2665s`): `PREDICT tests / closures SELF-TEST READS UNDER-SCOPED tests/entities.py: tools/ci/fixtures/gate_requeued_needs_runs.json (its run of tools/ci/prelude.py's self-test, recorded by closure._exec_record)`. Cause: `_PT_EXEMPT["tools/audit/seat/gh_read_run.py"]` at `tests/entities.py:34938` contained the prose substring `--self-test`, 11 lines below `"tools/ci/prelude.py":` (inside `ci_predict.SELF_TEST_WINDOW = 12`), so `self_test_hosts` falsely attributed `prelude.py --self-test` (plus `codescan_wait.py` and `gh_read_run.py`) to `tests/entities.py`. Fixed at `07bdeae73564` by rewording `in --self-test` to `in its self-test` in that exemption string; `tests/closures.json` stays untouched.

## Forward-carry

- PRs touching `.github/workflows/governance.yml` without touching `tools/` or `tests/` skip `instrument-self-tests` on the PR and are verified on the subsequent non-light `main` push (strict `tools/` or `tests/` scope). Carry: dismissed: owner-authorized strict scope (2026-12-22).
- `tests/entities.py` full run (recorded 3936.8 s in CI) was not completed locally; CI `tests / fast` grades it on the PR. Carry: dismissed: covered by CI `tests / fast`.
- `tools/pr/prepr.sh --self-test` full suite (1769 s in cloud `prepr`) was not re-run locally; only the changed `summary_end` elapsed check and its mutants were run locally; CI / cloud `prepr` runs the full self-test. Carry: dismissed: covered by cloud `prepr` and CI.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`


