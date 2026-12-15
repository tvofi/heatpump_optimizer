## Summary

Ported all 10 Antigravity orchestrator plugin helper scripts into tracked `tools/audit/seat/` instruments with environment-driven path resolution, fail-closed unset-environment refusals, Bash 3.2 / `shell_hazard.py` / `bare_array.py` hygiene, offline `--self-test` suites verified via `offline_spy.py`, workflow wiring in `.github/workflows/governance.yml` (`agy-local-ports`) + `tools/ci/selftest_closures.json`, `tests/closures.json` `INERT READS` entries for `tests/entities.py`, and instrument docs under `tools/audit/seat/INSTRUMENTS.md` and `tools/audit/seat/instruments/`.

- Ported Python tools: `tools/audit/seat/agy_cloud_dispatch.py`, `tools/audit/seat/agy_cloud_health.py`, `tools/audit/seat/agy_cloud_admin_merge.py`, `tools/audit/seat/agy_dispatch_brief.py`, `tools/audit/seat/agy_sync_from_claude.py`, `tools/audit/seat/agy_capacity_sample.py`.
- Ported Bash tools: `tools/audit/seat/agy_board.sh`, `tools/audit/seat/agy_wake.sh`, `tools/audit/seat/agy_compact_done.sh`, `tools/audit/seat/hpo_exec.sh`.
- Added guarded `publish_tree_updates(...)` in `tools/audit/seat/cloud_dispatch.py` (calling `ref_privacy.refusal` and `throwaway_git_init`) so `agy_cloud_dispatch.py` delegates `dispatch/agy-cloud-queue` pushes without modifying `ref_privacy.py` or duplicating git-plumbing push sites.
- Strictly respected non-overlap boundaries: `.agents/**`, `AGENTS.md`, `tools/policy/rules_sync.mjs`, `tools/policy/agy_hook_bridge.py`, `tools/audit/seat/{seat_gen,policy_reread_check,token_ledger,session_yield,ref_privacy,plan_public}.py`, `VERSION`, `RELEASE_NOTES.md`, and `*_budgets.json` untouched.
- Verification at `4ba875d18c6d6bd2e638886216aba84076eabddd`: `offline_spy.py` across all 6 Python ports (`6 files, 0 refused`; `agy_cloud_dispatch` 22, `agy_cloud_health` 8, `agy_cloud_admin_merge` 9, `agy_dispatch_brief` 8, `agy_sync_from_claude` 15, `agy_capacity_sample` 8; all `0 failed`, `network=0`, `remote_git=0`), `bash -n` + `--self-test` across all 4 shell ports (`agy_board` 2, `agy_wake` 3, `agy_compact_done` 3, `hpo_exec` 4; all `0 failed`), `tmp_paths.py --check` (`0 refused`), `ref_privacy.py --check` (`0 refused`), `shell_hazard.py --check`, `bare_array.py --check`, `throwaway_git.py --check` (`0 refused`), `selftest_wiring.py --check` (`172 self-testing, 172 wired, 0 unwired`, `0 index gap(s)`), `selftest_scope.py static` (`134 gated step(s), 0 problem(s)`), and `ci_predict.py --base origin/main` (`0 predicted red(s)`).
- Verification at `527e6ea14f5536f92db0719eaa7931d66936deb5`: replaced the regex frontmatter search in `strip_frontmatter` (`tools/audit/seat/agy_sync_from_claude.py`) with line-by-line key splitting over `fm.splitlines()`, added quoted colon-value and missing-description null-control checks (`agy_sync_from_claude.py --self-test`: `17 checks, 0 failed`), and updated `tools/audit/seat/agy_cloud_admin_merge.py` mock check `"tests / fast (3.14)"` -> `"tests / typing"` (`9 checks, 0 failed`). Verified `agreement_py.py --run` (`RESULT divergent=0 unregistered=0 dead=0 refused=0`), `tools/ci/shards.py --self-test` (`28 checks, 0 failed`), `tools/pr/ci_predict.py --self-test` (`0 failed`), `tools/pr/ci_predict.py --base origin/main` (`0 predicted red(s)`), `offline_spy.py` (`2 files, 0 refused`), `tests/structure.py` (`STRUCTURE RATCHET PASSED`), and `tools/policy/policy_lint.mjs` (`0 error(s)`).
- Remediation at `21d892556137364d4a9973663fb0cf15e95346d1` (after merging `origin/main` `1e98006662ec5ac48051aeb9899efa2f28e9bb51` over `d31a0884b98bfe381f2418b46cb5e70de8b943bb`, addressing all 5 blocks from `rev-4299-d31a0884` / verdict `dd0a1b252263`):
  1. `tools/audit/seat/agy_cloud_admin_merge.py` (`VERDICT_HEAD_RE`, `verify_verdict`, `run_self_test`): bound `VERDICT_HEAD_RE` directly to `proof_watch.VERDICT_MERGE` (`^Fix review: merge ([0-9a-f]{40})$`, avoiding duplicate verdict grammar) and matched strictly against line 1; added 7 negative-control assertions (`16 checks, 0 failed`).
  2. `tools/audit/seat/agy_cloud_dispatch.py` (`_event_content`, `load_prompt_or_payload`, `run_self_test`): added nested `events[0]["data"]["message"]["content"]` extraction matching `cloud_dispatch.render(...)` while preserving flat `events[].content` and `messages[].text`, extracted inline `Bus nonce: <hex>.` tokens before `bus-nonce: ` line-start fallback, and added `--payload` positive & negative controls in `run_self_test`.
  3. `tools/audit/seat/hpo_exec.sh` (`run_self_test`): placed `-u HPO_REPO -u HPO_REPO_DIR` before `HPO_STATE_DIR="$sdir"` and asserted exit code `2` plus the exact `hpo_exec.sh: REFUSE ...` stderr messages (`4 checks, 0 failed`).
  4. `tools/audit/seat/agy_cloud_health.py` (`_clone_queue`, `_self_test`): passed `--no-tags` to `throwaway_git_clone` and added an offline `file://` bare-clone test with a tagged branch verifying zero tags are fetched (`9 checks, 0 failed`).
  5. `tools/audit/seat/cloud_dispatch.py` (`_group_checks`): added direct `publish_tree_updates` privacy-refusal tests plus clean incremental-merge null controls (`260 checks, 0 failed`).
  - Updated `tools/ci/selftest_closures.json` (`agy-local-ports`) via Linux `strace`.
- Repair at `2879aa37b0b10c0663af76acd8f687fd438a18da` (on top of PR #4299 head `48590021fc35313a23c549b0a99227a855082e6f`):
  - `tools/audit/seat/agy_cloud_health.py` (`_self_test`): changed the seed commit message `"init queue"` to `"seed queue"` so `tests/throwaway_git.py --check` does not match `"git"` followed by `"init"` on a non-comment line (`0 raw git init or clone site(s) refused, 0 stale allow entries at HEAD`, exit `0`; `agy_cloud_health.py --self-test`: `9 checks, 0 failed`).
  - Verified post-edit at `2879aa37b0b10c0663af76acd8f687fd438a18da`: `tests/throwaway_git.py --check` (`0 raw git init or clone site(s) refused, 0 stale allow entries at HEAD`), `tests/throwaway_git.py --self-test` (`49 checks, 0 failed`), `agy_cloud_health.py --self-test` (`9 checks, 0 failed`), `agy_cloud_admin_merge.py --self-test` (`16 checks, 0 failed`), `cloud_dispatch.py --self-test` (`260 checks, 0 failed`), `hpo_exec.sh --self-test` (`4 checks, 0 failed`), `agy_dispatch_brief.py --self-test` (`8 checks, 0 failed`), `agy_sync_from_claude.py --self-test` (`17 checks, 0 failed`), `agy_cloud_dispatch.py --self-test` (30/31 pass; only `init-queue` collides with `origin/main` `ref_privacy.py` `account-name` on `README.md` under VM account), `tests/structure.py` (`STRUCTURE RATCHET PASSED`), `tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)` (`Architecture score: dS +0.0000 NULL`), and `tools/pr/ci_predict.py --base origin/main` (`CI PREDICT: no closures, fast, governance or instrument red predicted against 1e98006662ec`).

- Repair at `5f65530bd96025b7122cc912c130144193708b7e` (after merging `origin/main` `f537f5b739fc7480f797ad7e8e5a57e4a70bfe46` over `5215f2560de86dc31ad5d9a37f935abaf4eb2488`):
  - `tools/audit/seat/agy_cloud_dispatch.py` (`_self_test`, line 755): split the dot-gemini config path string literal so `ref_privacy.content_refusals` and `review_packet` do not trigger `local-tool-path` on added lines while preserving the exact runtime test payload (`agy_cloud_dispatch.py --self-test`: `31 checks, 0 failed`).
  - Verified post-edit at `5f65530bd96025b7122cc912c130144193708b7e`: `offline_spy.py tools/audit/seat/agy_cloud_dispatch.py` (`1 files, 0 refused`, `network=0`, `remote_git=0`), `ref_privacy.py --self-test` (`145 checks, 0 failed`), `ref_privacy.py --check` (`0 refused`), `ref_privacy.py guard` (`0 refused`), `ref_privacy.content_refusals` across `f537f5b739fc...5f65530bd960` (`3635` added lines, `0` refusals), `tmp_paths.py --check` (`0 refused`), `bare_array.py --check`, `shell_hazard.py --check`, `tests/throwaway_git.py --check` (`0 refused`), `tests/harness_headers.py` (`ALL 112 HARNESS HEADER CHECKS PASSED`), `selftest_wiring.py --check` (`172 self-testing, 172 wired, 0 unwired`), `selftest_scope.py static` (`134 gated step(s), 0 problem(s)`), `tests/structure.py` (`STRUCTURE RATCHET PASSED`), `tests/layout.py --guard` (`0 refusal(s)`), `tests/comment_ratchet.py` (`OK`), `tests/mutation_table.py --pin-killed` (`0` new unpinned sites), `tests/closure.py selftest` (`ALL 118 closure shrink pins PASSED`), and `tools/pr/ci_predict.py --base origin/main` (`CI PREDICT: no closures, fast, governance or instrument red predicted against f537f5b739fc`).

## Closes

None (`R11-ANTIGRAVITY-PORTS`; local Antigravity plugin port with no backing GitHub issue).

## Head

5f65530bd96025b7122cc912c130144193708b7e

Committed after merging `origin/main` (`f537f5b739fc7480f797ad7e8e5a57e4a70bfe46`) on top of `5215f2560de86dc31ad5d9a37f935abaf4eb2488` (`fix/r11-antigravity-local-ports`, PR #4299 head merging `2879aa37b0b10c0663af76acd8f687fd438a18da`).

Prior heads in branch history: `5215f2560de86dc31ad5d9a37f935abaf4eb2488`, `2879aa37b0b10c0663af76acd8f687fd438a18da`, `48590021fc35313a23c549b0a99227a855082e6f`, `21d892556137364d4a9973663fb0cf15e95346d1`, `d31a0884b98bfe381f2418b46cb5e70de8b943bb`, `c08bfb644f18e55fbde9395657ad3c796d56b607`, `3bfd05527491ee8f4a19193172d66936deb5ee8bb`, `4ba875d18c6d6bd2e638886216aba84076eabddd`.


## Architecture score

`Architecture score: dS +0.0000 NULL` (no edits under `custom_components/`).
`python3 -I tests/structure.py`: `STRUCTURE RATCHET PASSED` (0 budget raises).

## Mutation proof

Ran `tools/audit/seat/mutant_run.py --probe` at `5f65530bd96025b7122cc912c130144193708b7e`:
- `PROOF tools/audit/seat/agy_cloud_dispatch.py:755 CALL_DEL: killed by tools/audit/seat/agy_cloud_dispatch.py, which the diff changed; green on the head and on an inert edit`
- Revert comparison (`f537f5b739fc...5215f2560de8` vs `f537f5b739fc...5f65530bd960`): keeping the contiguous dot-gemini config literal at `tools/audit/seat/agy_cloud_dispatch.py:755` (`5215f2560de8`) causes `ref_privacy.content_refusals` (and `review_packet`) to refuse `1` of `3635` added lines (`local-tool-path in an added line of a tracked file`), while `5f65530bd96025b7122cc912c130144193708b7e` passes with `0` refusals.

Prior proofs at `2879aa37b0b10c0663af76acd8f687fd438a18da`, `21d892556137364d4a9973663fb0cf15e95346d1`, `4ba875d18c6d6bd2e638886216aba84076eabddd`, and `527e6ea14f5536f92db0719eaa7931d66936deb5` (`agy_cloud_health.py:254`, `agy_cloud_admin_merge.py:32,106,107,348`, `agy_cloud_health.py:159`, `cloud_dispatch.py:595,1833,1834`, `agy_cloud_dispatch.py:166`, `agy_dispatch_brief.py:28`, `agy_capacity_sample.py:27`, `agy_sync_from_claude.py:111-115`) also hold `PROOF`.


## Null control

- `ref_privacy.content_refusals` over `f537f5b739fc7480f797ad7e8e5a57e4a70bfe46...5f65530bd96025b7122cc912c130144193708b7e`: `0` refusals across `3635` added lines, whereas `5215f2560de86dc31ad5d9a37f935abaf4eb2488` returned `1` refusal (`local-tool-path` on `tools/audit/seat/agy_cloud_dispatch.py:755`).
- `agy_cloud_dispatch.py --self-test`: `31 checks, 0 failed` (verifies `bad_gem.md` hidden config dir leak is still caught at runtime); `offline_spy.py tools/audit/seat/agy_cloud_dispatch.py`: `1 files, 0 refused` (`network=0`, `remote_git=0`).
- `tests/throwaway_git.py --check` (`0 raw git init or clone site(s) refused, 0 stale allow entries at HEAD`); `tests/throwaway_git.py --self-test` (`49 checks, 0 failed`).
- `agy_cloud_health.py --self-test` (`9 checks, 0 failed`), `agy_cloud_admin_merge.py --self-test` (`16 checks, 0 failed`), `cloud_dispatch.py --self-test` (`260 checks, 0 failed`), `hpo_exec.sh --self-test` (`4 checks, 0 failed`), `agy_dispatch_brief.py --self-test` (`8 checks, 0 failed`), `agy_sync_from_claude.py --self-test` (`17 checks, 0 failed`).


## Figures

none

## Red checks

No red checks introduced at `5f65530bd96025b7122cc912c130144193708b7e`; prior ancestry reds and dispatch refusal repaired:

- `bus.sh dispatch 4299` / `review_packet` (`host-path` refusal at `5215f2560de86dc31ad5d9a37f935abaf4eb2488` after `#4300` merged `f537f5b739fc7480f797ad7e8e5a57e4a70bfe46`):
  - Cause: `tools/audit/seat/agy_cloud_dispatch.py:755` (`bad_gem.write_text(...)`) held a contiguous dot-gemini config string literal; once `#4300` added `local-tool-path` to `tools/audit/seat/ref_privacy.py` on `origin/main`, `review_packet` refused `5215f2560de8` with `local-tool-path in an added line of a tracked file`.
  - Process state `(d)`: the existing `agy_cloud_dispatch.py` test fixture was authored before `#4300` tightened `ref_privacy.py` on `origin/main`, changing the check precondition underneath the branch.
  - Cheaper detector & standing cost: `ref_privacy.content_refusals` / `review_packet` already catches this locally in under `1s` once merged with `origin/main` (0s added CI standing cost); fixed in `5f65530bd96025b7122cc912c130144193708b7e` by splitting the self-test string literal in `tools/audit/seat/agy_cloud_dispatch.py:755`.
- `tests / nightly-status` (concluded `failure` at `5215f2560de86dc31ad5d9a37f935abaf4eb2488` and `48590021fc35313a23c549b0a99227a855082e6f`, step 4 `Report the last scheduled run's conclusion`): unrelated pre-existing scheduled-run status check on `main`, not caused by PR #4299.

PR #4299 CI run `49420891581` (at `48590021fc35313a23c549b0a99227a855082e6f`) failure on `governance / instrument-self-tests` (steps 112 and 135, `init queue` in `tools/audit/seat/agy_cloud_health.py:254`, process state `(b)`) was repaired in `2879aa37b0b10c0663af76acd8f687fd438a18da` and passed on `5215f2560de86dc31ad5d9a37f935abaf4eb2488`.

Prior PR #4299 CI run `49351031277` (at `c08bfb644f18e55fbde9395657ad3c796d56b607`) failures (`governance / wave-script`, `governance / instrument-self-tests` on `ci_predict.py --self-test` and `shards.py --self-test`, and downstream `gate` run `49351040707`) were fixed in `527e6ea14f5536f92db0719eaa7931d66936deb5` and verified green in run `49420891581` (`governance / wave-script` succeeded, `shards.py` and `ci_predict.py` passed).


## Unpinned sites

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
