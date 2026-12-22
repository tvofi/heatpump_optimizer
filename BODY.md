Implements the four owner-authorized CI critical-path speedups (`A5` + `B5`, 2026-12-22) without weakening any required gate (`gate` remains required and unscoped on full `main` pushes).

1. `.github/workflows/ci.yml`: restores `CI-main` coalescing on `push` attempt 1 with `cancel-in-progress: false` (owner 2026-12-22, revisiting the 2026-11-25 retirement of CI-5), leaving `CI-pr-<number>` (non-bot `synchronize` attempt 1, `cancel-in-progress: true`) and `CI-<run_id>` (every other run and re-run) unchanged. Updates only exact pin assertions in `tests/entities.py` (`_ci_umbrella_defects`, `_CI_PLANTS`, `_CC_COALESCED`, and adjacent comments).
2. `.github/workflows/merge-main.yml` and `tools/pr/merge_main_bot.py`: requires `mergeable_state == "dirty"` when present alongside `mergeable is False`, skips refreshing heads whose `head_sha` already has a green (`completed`/`success`) or active (non-`action_required`) `ci.yml` run (`skip-already-green` / `skip-ci-active`, fail-closed `skip-ci-unread` on refresh), and adds the `existing-ci` step before dispatch so token-push dispatches never duplicate an existing green/active run at the same SHA (fail-open to dispatch on API errors).
3. `.github/workflows/tests.yml`: keeps incremental PR `tests / closures` recording through `closure-scope` (`--scripts-from`, full derivation on non-light `main` pushes), and adds fail-closed guards in `Re-record the closures` refusing non-Linux hosts (`uname -s != "Linux"`) and empty `SCOPE_SCRIPTS` when `SCOPE_CASE == "scoped"`.
4. `.github/workflows/governance.yml` and `tools/ci/prelude.py`: scopes PR and light-push `instrument-self-tests` strictly to diffs touching `tools/` or `tests/` (`SELFTEST_PREFIXES`; empty/unread fails closed), skips runner allocation when `inputs.selftests == 'none'`, and preserves `schedule` and non-light `main` push runs.

## Head

`3b5ab7087bc4896aefd09a93d06d491a83ddd6df` (based on `d7de0b05fb22349f9b7c58a4119450266cc92116`, `origin/main`).

## Mutation proof

Python branch proofs (`python3 -I tools/audit/seat/mutant_run.py --spec <spec> --cmd "bash -c 'python3 -I tools/ci/prelude.py --self-test && python3 -I tools/pr/merge_main_bot.py --self-test'" --copy-tree`, baseline 6.4s):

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

Workflow pin mutations (executed against `tests/entities.py` predicates):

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

## Null control

Before applying workflow or production edits:

- `python3 -I tools/ci/prelude.py --self-test`: exit 1 (`179 checks, 8 failed` on `README.md`, `docs`, `product`, `record row`, `product + record row`, `prefix boundary`, `CI-2`, and record-only light push).
- `python3 -I tools/pr/merge_main_bot.py --self-test`: exit 1 (`TypeError: decide() got an unexpected keyword argument 'mergeable_state'`).
- Unmodified `origin/main` `.github/workflows/ci.yml` under updated `_ci_umbrella_defects`: `["concurrency group under push/None attempt 1 sender hpo-author[bot] renders 'CI-99', want 'CI-main'", ...]`.
- Unmodified `.github/workflows/{merge-main,tests,governance}.yml`: `existing-ci: False`, `ci-present.txt: False`, `uname -s: False`, `SCOPE_SCRIPTS//[[:space:]]/: False`, `instrument-self-tests if: inputs.machinery != 'false'`.
- First run of `_rerec_guards_ok` caught a double occurrence of `uname -s` in the test mutation; tightened to exact `[ "$(uname -s)" != "Linux" ]` (`ok=True mut_uname=True mut_empty=True`).
- `gv:ist_drop_schedule` survived because empty `inputs.machinery` and `inputs.selftests` on `schedule` also evaluate true; `gv:drop_push_nonlight` is killed on `push` with `light='false'` and `selftests='none'`.

## Figures

- `python3 -I tools/ci/prelude.py --self-test`: `prelude self-test: 179 checks, 0 failed` (baseline before edit: `168 checks, 0 failed`).
- `python3 -I tools/pr/merge_main_bot.py --self-test`: `merge_main_bot self-test: 103 checks, 0 failed` (baseline before edit: `72 checks, 0 failed`).
- `python3 -I tools/ci/gate.py --self-test`: `gate self-test: 180 checks, 0 failed`.
- `python3 -I tools/ci/selftest_scope.py --self-test`: `selftest_scope self-test: 185 checks, 0 failed`.
- `python3 -I tools/ci/shards.py --self-test`: `shards self-test: 28 checks, 0 failed`.
- `python3 -I tools/ci/sweep.py --self-test`: `sweep self-test: 165 checks, 0 failed`.
- `python3 -I tools/pr/cancel_superseded.py --self-test`: `cancel_superseded self-test: 88 checks, 0 failed`.
- `python3 -I tools/audit/seat/ref_privacy.py --self-test`: `ref_privacy self-test: 145 checks, 0 failed`.
- `node tools/policy/policy_lint.mjs --budgets`: exit 0 (`always-loaded: ~3610`, `corpus: ~72268`, `role fixer: ~6268`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (exit 0).
- `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check`: `RESULT uncovered_files=0 count`.
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok`.
- `node tools/policy/fragments_sync.mjs --check`: `FRAGMENTS ok`.
- `node tools/policy/brief_lint.mjs`: exit 0 (`TREEREV ok`, `PLAYBOOK ok`, `REPIN ok`).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD`.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-owner-ci-fastpath --commits HEAD --over origin/main -C .`: `REF_PRIVACY_OK`.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"`: `MODE: FULL` (expected because `.github/workflows/ci.yml`, `.github/workflows/tests.yml`, and `tools/ci/prelude.py` are gate files).
- Modified `tests/entities.py` pin checks executed directly against the tree: `_CI_DEFECTS=[]`, `_CI_PLANT_MISSED=[]`, `_CC_FOUND=[]`, `_rerec_guards_ok` (`ok=True mut_uname=True mut_empty=True`), `_IST_BAD=[]` (`_IST_OLD_BAD` non-empty), `_MM_DEFECTS=[]`, `_MM_NULL` missed `[]`, `_bp_undeclared=[]`, `_mc_shape=True`. Full `tests/entities.py` (CI recorded time 3936.8 s in `tests/closures_recorded/tests/`) was stopped after 5 minutes at 1,949 lines with 0 failures and is left to CI.
- Baseline measurement of `selftest_scope.select` on `d7de0b05fb`: `delivery row` selected 45 steps (`machinery=True`), `product+row` selected 45 steps (`machinery=True`), `docs` selected 23 steps (`machinery=False`), `CLAUDE.md` selected 23 steps (`machinery=True`), `tools/ci/gate.py` selected 40 steps (`machinery=True`). After change, `prelude.outputs` emits `selftests=none` for all non-`tools/`/non-`tests/` PR and light-push diffs.
- Note on `queued-train` PRs: `tools/audit/seat/merge_train.py` keeps its queue file locally and publishes only a timestamped `refs/heads/train-hold` commit with no PR list; GitHub exposes `mergeable` / `mergeable_state`, so `merge_main_bot.py` restricts refreshes to `mergeable is False` and `mergeable_state == "dirty"` (when present), driver-only conflict-free merges, no verdict held, no pins running, and not already green/active at `head`.

## Red checks

`none`

## Forward-carry

- PRs touching `.github/workflows/governance.yml` without touching `tools/` or `tests/` skip `instrument-self-tests` on the PR and are verified on the subsequent non-light `main` push (strict `tools/` or `tests/` scope). Carry: dismissed: owner-authorized strict scope (2026-12-22).
- `tests/entities.py` full run (recorded 3936.8 s in CI) was not completed locally; CI `tests / fast` grades it on the PR. Carry: dismissed: covered by CI `tests / fast`.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
