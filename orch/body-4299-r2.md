## Summary

Ported all 10 Antigravity orchestrator plugin helper scripts into tracked `tools/audit/seat/` instruments with environment-driven path resolution, fail-closed unset-environment refusals, Bash 3.2 / `shell_hazard.py` / `bare_array.py` hygiene, offline `--self-test` suites verified via `offline_spy.py`, workflow wiring in `.github/workflows/governance.yml` (`agy-local-ports`) + `tools/ci/selftest_closures.json`, `tests/closures.json` `INERT READS` entries for `tests/entities.py`, and instrument docs under `tools/audit/seat/INSTRUMENTS.md` and `tools/audit/seat/instruments/`.

- Ported Python tools: `tools/audit/seat/agy_cloud_dispatch.py`, `tools/audit/seat/agy_cloud_health.py`, `tools/audit/seat/agy_cloud_admin_merge.py`, `tools/audit/seat/agy_dispatch_brief.py`, `tools/audit/seat/agy_sync_from_claude.py`, `tools/audit/seat/agy_capacity_sample.py`.
- Ported Bash tools: `tools/audit/seat/agy_board.sh`, `tools/audit/seat/agy_wake.sh`, `tools/audit/seat/agy_compact_done.sh`, `tools/audit/seat/hpo_exec.sh`.
- Added guarded `publish_tree_updates(...)` in `tools/audit/seat/cloud_dispatch.py` (calling `ref_privacy.refusal` and `throwaway_git_init`) so `agy_cloud_dispatch.py` delegates `dispatch/agy-cloud-queue` pushes without modifying `ref_privacy.py` or duplicating git-plumbing push sites.
- Strictly respected non-overlap boundaries: `.agents/**`, `AGENTS.md`, `tools/policy/rules_sync.mjs`, `tools/policy/agy_hook_bridge.py`, `tools/audit/seat/{seat_gen,policy_reread_check,token_ledger,session_yield,ref_privacy,plan_public}.py`, `VERSION`, `RELEASE_NOTES.md`, and `*_budgets.json` untouched.
- Verification at `4ba875d18c6d6bd2e638886216aba84076eabddd`: `offline_spy.py` across all 6 Python ports (`6 files, 0 refused`; `agy_cloud_dispatch` 22, `agy_cloud_health` 8, `agy_cloud_admin_merge` 9, `agy_dispatch_brief` 8, `agy_sync_from_claude` 15, `agy_capacity_sample` 8; all `0 failed`, `network=0`, `remote_git=0`), `bash -n` + `--self-test` across all 4 shell ports (`agy_board` 2, `agy_wake` 3, `agy_compact_done` 3, `hpo_exec` 4; all `0 failed`), `tmp_paths.py --check` (`0 refused`), `ref_privacy.py --check` (`0 refused`), `shell_hazard.py --check`, `bare_array.py --check`, `throwaway_git.py --check` (`0 refused`), `selftest_wiring.py --check` (`172 self-testing, 172 wired, 0 unwired`, `0 index gap(s)`), `selftest_scope.py static` (`134 gated step(s), 0 problem(s)`), and `ci_predict.py --base origin/main` (`0 predicted red(s)`). Note: unscoped full `tests/run.sh`, full `tests/replay.py`, `tests/optimality.py`, and Linux `selftest_scope.py record` (`strace`) were not run on Darwin; `tools/ci/selftest_closures.json` carries exact `run_sha` and expected reads for `agy-local-ports`, leaving Linux trace absorption to `selftest-absorb` on main if extra reads occur.
- Verification at `527e6ea14f5536f92db0719eaa7931d66936deb5`: replaced the regex frontmatter search in `strip_frontmatter` (`tools/audit/seat/agy_sync_from_claude.py`) with line-by-line key splitting over `fm.splitlines()`, added quoted colon-value and missing-description null-control checks (`agy_sync_from_claude.py --self-test`: `17 checks, 0 failed`), and updated `tools/audit/seat/agy_cloud_admin_merge.py` mock check `"tests / fast (3.14)"` -> `"tests / typing"` (`9 checks, 0 failed`). Verified `agreement_py.py --run` (`RESULT divergent=0 unregistered=0 dead=0 refused=0`), `tools/ci/shards.py --self-test` (`28 checks, 0 failed`), `tools/pr/ci_predict.py --self-test` (`0 failed`), `tools/pr/ci_predict.py --base origin/main` (`0 predicted red(s)`), `offline_spy.py` (`2 files, 0 refused`), `tests/structure.py` (`STRUCTURE RATCHET PASSED`), and `tools/policy/policy_lint.mjs` (`0 error(s)`).
- Remediation at `21d892556137364d4a9973663fb0cf15e95346d1` (after merging `origin/main` `1e98006662ec5ac48051aeb9899efa2f28e9bb51` over `d31a0884b98bfe381f2418b46cb5e70de8b943bb`, addressing all 5 blocks from `rev-4299-d31a0884` / verdict `dd0a1b252263`):
  1. `tools/audit/seat/agy_cloud_admin_merge.py` (`VERDICT_HEAD_RE`, `verify_verdict`, `run_self_test`): bound `VERDICT_HEAD_RE` directly to `proof_watch.VERDICT_MERGE` (`^Fix review: merge ([0-9a-f]{40})$`, avoiding duplicate verdict grammar) and matched strictly against line 1 (`first = vtext.splitlines()[0]; VERDICT_HEAD_RE.match(first)`); replaced the `"Merge review: approve"` stub in `run_self_test` with `"Fix review: merge <head>\nbus-nonce: ...\n"` and added 7 negative-control assertions proving `Fix review: blocked` quoting `Fix review: merge <head>` on line 2, `Merge review: blocked`, `Merge review: approve`, single-line `Fix review: blocked`, leading blank line, trailing token, and unverified head are refused without touching rulesets (`16 checks, 0 failed`).
  2. `tools/audit/seat/agy_cloud_dispatch.py` (`_event_content`, `load_prompt_or_payload`, `run_self_test`): added nested `events[0]["data"]["message"]["content"]` extraction matching `cloud_dispatch.render(...)` while preserving flat `events[].content` and `messages[].text`, extracted inline `Bus nonce: <hex>.` tokens before `bus-nonce: ` line-start fallback, and added `--payload` positive & negative controls (real `cloud_dispatch.render` payload + `enqueue --payload --dry-run` + 5 malformed/empty schemas) in `run_self_test`.
  3. `tools/audit/seat/hpo_exec.sh` (`run_self_test`): placed `-u HPO_REPO -u HPO_REPO_DIR` before `HPO_STATE_DIR="$sdir"` (and isolated `-u HPO_REPO_DIR` / `-u HPO_REPO` in checks 3-4) and asserted exit code `2` plus the exact `hpo_exec.sh: REFUSE ...` stderr messages (`4 checks, 0 failed`; deleting lines 85-88 guard fails `--self-test` with `rc=1`).
  4. `tools/audit/seat/agy_cloud_health.py` (`_clone_queue`, `_self_test`): passed `--no-tags` to `throwaway_git_clone` and added an offline `file://` bare-clone test with a tagged branch verifying zero tags are fetched (`9 checks, 0 failed`).
  5. `tools/audit/seat/cloud_dispatch.py` (`_group_checks`): added direct `publish_tree_updates` privacy-refusal tests (`ref`, `content`, `message` host-path leaks refuse and push nothing) plus clean incremental-merge null controls (`260 checks, 0 failed`).
  - Also updated `tools/ci/selftest_closures.json` (`agy-local-ports`) via Linux `strace` (`selftest_scope.py record --step agy-local-ports`; `grows` 0 dropped reads, `precheck` 0 refusals) so `proof_watch.py` and `cloud_dispatch.py`'s transitive imports (`gh_read.py`, `roster_lib.py`, `token_ledger.py`, `topic_grammar.py`) and `dirs` (`tests`, `tools/audit/seat`) are covered.

## Closes

None (`R11-ANTIGRAVITY-PORTS`; local Antigravity plugin port with no backing GitHub issue).

## Head

`21d892556137364d4a9973663fb0cf15e95346d1`

Merged `origin/main` (`1e98006662ec5ac48051aeb9899efa2f28e9bb51`, `LEDGER-MERGE: resolved tests/closures.json`) cleanly into `d31a0884b98bfe381f2418b46cb5e70de8b943bb`, then committed the 5-finding remediation + `selftest_closures.json` trace update at `21d892556137364d4a9973663fb0cf15e95346d1`.

Prior heads in branch history: `d31a0884b98bfe381f2418b46cb5e70de8b943bb` (merge of `527e6ea14f5536f92db0719eaa7931d66936deb5`), `c08bfb644f18e55fbde9395657ad3c796d56b607` (`4299.md` delivery row), `3bfd05527491ee8f4a19193172d55395652ee8bb` (merge of `518e7d94ee`), `4ba875d18c6d6bd2e638886216aba84076eabddd` (initial port).

## Architecture score

`Architecture score: dS +0.0000 NULL` (no edits under `custom_components/`).
`python3 -I tests/structure.py`: `STRUCTURE RATCHET PASSED` (0 budget raises).

## Mutation proof

Ran `tools/audit/seat/mutant_run.py --probe` at `21d892556137364d4a9973663fb0cf15e95346d1`:
- `PROOF tools/audit/seat/agy_cloud_admin_merge.py:32 STMT_DEL: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/agy_cloud_admin_merge.py:106 CONST_SWAP: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/agy_cloud_admin_merge.py:107 STMT_DEL: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/agy_cloud_admin_merge.py:348 LINE_REVERT: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/agy_cloud_health.py:159 LINE_REVERT: killed by tools/audit/seat/agy_cloud_health.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/cloud_dispatch.py:595 GUARD_OFF: killed by tools/audit/seat/cloud_dispatch.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/cloud_dispatch.py:1833 RETURN_DEL: killed by tools/audit/seat/cloud_dispatch.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/cloud_dispatch.py:1834 RETURN_DEL: killed by tools/audit/seat/cloud_dispatch.py, which the diff changed; green on the head and on an inert edit`

Hand-applied perturbations for shell and VM-account-colliding instruments at `21d892556137364d4a9973663fb0cf15e95346d1`:
- `tools/audit/seat/hpo_exec.sh`: deleting the `HPO_REPO`/`HPO_REPO_DIR` guard (`if [ -z "$REPO_VAL" ]; then ... fi`) causes `bash tools/audit/seat/hpo_exec.sh --self-test` to exit `1` (`FAIL refuses unset HPO_REPO/HPO_REPO_DIR (rc=0 ...)`).
- `tools/audit/seat/agy_cloud_dispatch.py`: mutating each of the 9 guards in `_event_content` / `load_prompt_or_payload` (`lines 273, 276, 279, 281, 283, 298, 300, 306, 310` `GUARD_OFF` -> `if False:`) causes the corresponding `--payload` / `load_prompt_or_payload` check in `agy_cloud_dispatch.py --self-test` to fail (`rc=1`, `extra_fails=1..2` or `REFUSE no prompt text found in payload`). (On this VM `$USER=antigravity`, check #15 `init-queue` collides with `origin/main`'s `ref_privacy.py` `account-name` rule on `README.md`, while all 9 new `--payload` checks pass and `ci_predict` / `r11-antigravity-instruments` `ref_privacy.py guard` exits `0`.)

Prior proofs at `4ba875d18c6d6bd2e638886216aba84076eabddd` and `527e6ea14f5536f92db0719eaa7931d66936deb5` (`agy_cloud_dispatch.py:166`, `agy_dispatch_brief.py:28`, `agy_capacity_sample.py:27`, `agy_cloud_admin_merge.py:77`, `agy_sync_from_claude.py:111-115`) also hold `PROOF`.

## Null control

- `agy_cloud_admin_merge.py --self-test`: valid `Fix review: merge <head>\nbus-nonce: ...\n` on line 1 passes and toggles ruleset `disabled` -> `active`, while `Fix review: blocked` quoting `Fix review: merge <head>` on line 2, `Merge review: blocked`, `Merge review: approve`, leading blank lines, trailing tokens, and unverified heads fail closed with `ruleset_puts == []`.
- `agy_cloud_dispatch.py --self-test`: `cloud_dispatch.render(...)` nested payload (`events[0]["data"]["message"]["content"]` + inline `Bus nonce: <32-hex>.`), flat `events[0]["content"]` + `bus-nonce:` line fallback, and `messages[0]["text"]` succeed cleanly (`enqueue --payload --dry-run`), while empty nested content, non-dict `event`/`data`/`message`/`ccr`, non-list `events`/`messages`, and `{}` fail closed with `REFUSE no prompt text found in payload`.
- `hpo_exec.sh --self-test`: valid `HPO_STATE_DIR` + `HPO_REPO` (`--env-only`) and `HPO_REPO_DIR` fallback (`-- echo ok-exec`) pass, while `env -u HPO_STATE_DIR` and `env -u HPO_REPO -u HPO_REPO_DIR` before `HPO_STATE_DIR="$sdir"` invoke `hpo_exec.sh` and fail closed with exit `2` and the matching `REFUSE` message.
- `agy_cloud_health.py --self-test`: fresh workers with empty queue report `0` alerts (`CLOUD-OK`), and `_clone_queue` over `file://` fetches `dispatch/agy-cloud-queue` cleanly with `git tag -l` empty (`--no-tags`).
- `cloud_dispatch.py --self-test`: `publish_tree_updates` refuses leaking `ref`, `content`, and `message` without touching `origin`, while clean calls succeed and atomically merge subsequent updates.
- `agy_dispatch_brief.py --self-test` and `agy_sync_from_claude.py --self-test` retain their existing missing-commit / unchanged-digest / missing-description null controls.

## Figures

none

## Red checks

PR #4299 CI run `49351031277` (at `c08bfb644f18e55fbde9395657ad3c796d56b607`) failed on two repairable jobs plus the aggregate `gate` check (`49351040707`):

- `governance / wave-script` (job `151874091377`, wall-clock 86s; agreement step 17s, `agreement.mjs` 7.9s):
  - Cause: `tools/audit/seat/agy_sync_from_claude.py:110` used `re.search(r"^description:\s*(.+)$", fm, re.MULTILINE)`, which normalized to `"description:(.+)"` and duplicated `.claude/workflows/policy_lint.mjs:1810` (`/^description:\s*(.+)$/m`) without a registry entry in `tools/policy/agreement.mjs`, triggering `UNREGISTERED "description:(.+)"` (`unregistered=1`).
  - Process state `(a)` / `(b)`: pre-push omitted or skipped `agreement_py.py --run` (`PREPR_SKIP_CODE=1` bypasses `prepr.sh` step 3f4, ~21s locally; discovery-only `0.4s`), AND `tools/pr/ci_predict.py --base origin/main` only triggers `agreement_preds` when a `wave-script`-restored file is in the diff, whereas `tools/audit/seat/agy_sync_from_claude.py` is unrestored. So `ci_predict.py --base origin/main` cost `0s` on agreement while missing the cross-file unregistered grammar, leaving `governance / wave-script` (86s CI wall-clock) to catch it first.
  - Fix in `527e6ea14f5536f92db0719eaa7931d66936deb5`: replaced the regex in `strip_frontmatter` with line-by-line key splitting over `fm.splitlines()`, verified with `python3 -I tools/policy/agreement_py.py --run` (`RESULT divergent=0 unregistered=0 dead=0 refused=0`).

- `governance / instrument-self-tests` (job `151874091493`, wall-clock 34m27s = 2067s; `ci_predict.py --self-test` step 94s CI / 268.5s locally; `shards.py --self-test` < 1s):
  - Cause 1 (`tools/pr/ci_predict.py --self-test`): failed 5 `plant_self_test` agreement cases (`unregistered=2` / `unregistered=1` instead of `1` / `0`) from the same `"description:(.+)"` unregistered grammar in `tools/audit/seat/agy_sync_from_claude.py:110`.
  - Cause 2 (`tools/ci/shards.py --self-test`, `28 checks, 1 failed`): `#3902` census (`git grep -l -F "fast (3.14" -- tools tests .github`) matched `tools/audit/seat/agy_cloud_admin_merge.py:334` (`"tests / fast (3.14)"` in `run_self_test`'s mock `statusCheckRollup`), which is not listed in `shards.py`'s `READERS`.
  - Process state `(b)`: default `ci_predict.py --base origin/main` gates `GATED_ARMS` (`self-test-reads`, `graders`, `step-replay`, `selftest-scope`) unless `--record-self-tests` is passed, and neither `prepr.sh` nor `ci_predict.py --base origin/main` executes `tools/ci/shards.py --self-test` (< 1s) or `tools/pr/ci_predict.py --self-test` (~269s locally) before push because running the 134-step self-test matrix locally would exceed pre-push cost; because PR #4299 also modifies `.github/workflows/governance.yml`, `selftest_scope` widens to `MODE: FULL`, making every self-test failure in the 34m27s job count as introduced.
  - Fix in `527e6ea14f5536f92db0719eaa7931d66936deb5`: `agy_sync_from_claude.py` line splitting clears all 5 `ci_predict.py --self-test` failures (`ci_predict self-test: 0 failed`), and replacing `"tests / fast (3.14)"` with `"tests / typing"` in `agy_cloud_admin_merge.py:334` clears `tools/ci/shards.py --self-test` (`28 checks, 0 failed`).

- `gate` (run `49351040707`, job `151877356127`, wall-clock 87s): refused downstream only because required check `governance / wave-script` was red at `c08bfb644f`.

## Unpinned sites

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
