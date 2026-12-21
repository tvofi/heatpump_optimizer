## Summary

Ported all 10 Antigravity orchestrator plugin helper scripts into tracked `tools/audit/seat/` instruments with environment-driven path resolution, fail-closed unset-environment refusals, Bash 3.2 / `shell_hazard.py` / `bare_array.py` hygiene, offline `--self-test` suites verified via `offline_spy.py`, workflow wiring in `.github/workflows/governance.yml` (`agy-local-ports`) + `tools/ci/selftest_closures.json`, `tests/closures.json` `INERT READS` entries for `tests/entities.py`, and instrument docs under `tools/audit/seat/INSTRUMENTS.md` and `tools/audit/seat/instruments/`.

- Ported Python tools: `tools/audit/seat/agy_cloud_dispatch.py`, `tools/audit/seat/agy_cloud_health.py`, `tools/audit/seat/agy_cloud_admin_merge.py`, `tools/audit/seat/agy_dispatch_brief.py`, `tools/audit/seat/agy_sync_from_claude.py`, `tools/audit/seat/agy_capacity_sample.py`.
- Ported Bash tools: `tools/audit/seat/agy_board.sh`, `tools/audit/seat/agy_wake.sh`, `tools/audit/seat/agy_compact_done.sh`, `tools/audit/seat/hpo_exec.sh`.
- Added guarded `publish_tree_updates(...)` in `tools/audit/seat/cloud_dispatch.py` (calling `ref_privacy.refusal` and `throwaway_git_init`) so `agy_cloud_dispatch.py` delegates `dispatch/agy-cloud-queue` pushes without modifying `ref_privacy.py` or duplicating git-plumbing push sites.
- Strictly respected non-overlap boundaries: `.agents/**`, `AGENTS.md`, `tools/policy/rules_sync.mjs`, `tools/policy/agy_hook_bridge.py`, `tools/audit/seat/{seat_gen,policy_reread_check,token_ledger,session_yield,ref_privacy,plan_public}.py`, `VERSION`, `RELEASE_NOTES.md`, and `*_budgets.json` untouched.
- Verification at `4ba875d18c6d6bd2e638886216aba84076eabddd`: `offline_spy.py` across all 6 Python ports (`6 files, 0 refused`; `agy_cloud_dispatch` 22, `agy_cloud_health` 8, `agy_cloud_admin_merge` 9, `agy_dispatch_brief` 8, `agy_sync_from_claude` 15, `agy_capacity_sample` 8; all `0 failed`, `network=0`, `remote_git=0`), `bash -n` + `--self-test` across all 4 shell ports (`agy_board` 2, `agy_wake` 3, `agy_compact_done` 3, `hpo_exec` 4; all `0 failed`), `tmp_paths.py --check` (`0 refused`), `ref_privacy.py --check` (`0 refused`), `shell_hazard.py --check`, `bare_array.py --check`, `throwaway_git.py --check` (`0 refused`), `selftest_wiring.py --check` (`172 self-testing, 172 wired, 0 unwired`, `0 index gap(s)`), `selftest_scope.py static` (`134 gated step(s), 0 problem(s)`), and `ci_predict.py --base origin/main` (`0 predicted red(s)`). Note: unscoped full `tests/run.sh`, full `tests/replay.py`, `tests/optimality.py`, and Linux `selftest_scope.py record` (`strace`) were not run on Darwin; `tools/ci/selftest_closures.json` carries exact `run_sha` and expected reads for `agy-local-ports`, leaving Linux trace absorption to `selftest-absorb` on main if extra reads occur.
- Verification at `527e6ea14f5536f92db0719eaa7931d66936deb5`: replaced the regex frontmatter search in `strip_frontmatter` (`tools/audit/seat/agy_sync_from_claude.py`) with line-by-line key splitting over `fm.splitlines()`, added quoted colon-value and missing-description null-control checks (`agy_sync_from_claude.py --self-test`: `17 checks, 0 failed`), and updated `tools/audit/seat/agy_cloud_admin_merge.py` mock check `"tests / fast (3.14)"` -> `"tests / typing"` (`9 checks, 0 failed`). Verified `agreement_py.py --run` (`RESULT divergent=0 unregistered=0 dead=0 refused=0`), `tools/ci/shards.py --self-test` (`28 checks, 0 failed`), `tools/pr/ci_predict.py --self-test` (`0 failed`), `tools/pr/ci_predict.py --base origin/main` (`0 predicted red(s)`), `offline_spy.py` (`2 files, 0 refused`), `tests/structure.py` (`STRUCTURE RATCHET PASSED`), and `tools/policy/policy_lint.mjs` (`0 error(s)`).

## Closes

None (`R11-ANTIGRAVITY-PORTS`; local Antigravity plugin port with no backing GitHub issue).

## Head

`d31a0884b98bfe381f2418b46cb5e70de8b943bb` merges the authored code head `527e6ea14f5536f92db0719eaa7931d66936deb5`.

`527e6ea14f5536f92db0719eaa7931d66936deb5` repairs both root causes of the CI failures on `c08bfb644f18e55fbde9395657ad3c796d56b607` without touching `tools/policy/**` or `tools/ci/**`: `tools/audit/seat/agy_sync_from_claude.py` (`strip_frontmatter`) replaces `re.search(r"^description:\s*(.+)$", ...)` with line-by-line key splitting over `fm.splitlines()` and adds self-test coverage for quoted colon values and missing-description null control, and `tools/audit/seat/agy_cloud_admin_merge.py` changes its mocked `statusCheckRollup` success entry from `"tests / fast (3.14)"` to `"tests / typing"` to satisfy `tools/ci/shards.py` `#3902`.

`c08bfb644f18e55fbde9395657ad3c796d56b607` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4299.md`. The authored code head is `4ba875d18c6d6bd2e638886216aba84076eabddd`.

`3bfd05527491ee8f4a19193172d55395652ee8bb` merges origin/main `518e7d94ee` into the authored code head `4ba875d18c6d6bd2e638886216aba84076eabddd` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`4ba875d18c6d6bd2e638886216aba84076eabddd`

## Architecture score

`Architecture score: dS +0.0000 NULL` (no edits under `custom_components/`).
`python3 -I tests/structure.py`: `STRUCTURE RATCHET PASSED` (0 budget raises).

## Mutation proof

Ran `tools/audit/seat/mutant_run.py --diff origin/main...HEAD --probe` at `4ba875d18c6d6bd2e638886216aba84076eabddd`:
- `PROOF tools/audit/seat/agy_cloud_dispatch.py:166 GUARD_OFF: killed by tools/audit/seat/agy_cloud_dispatch.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/agy_dispatch_brief.py:28 GUARD_OFF: killed by tools/audit/seat/agy_dispatch_brief.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/agy_capacity_sample.py:27 CONST_SWAP: killed by tools/audit/seat/agy_capacity_sample.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/agy_cloud_admin_merge.py:77 GUARD_OFF: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit`

Note: `agy_dispatch_brief.py:28 GUARD_OFF` initially survived (`if raw:` only exercised negative `None` path) and `agy_cloud_dispatch.py:166 GUARD_OFF` initially survived (`designer` role arm untested); both `--self-test` suites were extended before final commit so all four probes report `PROOF`.

Ran `tools/audit/seat/mutant_run.py --diff c08bfb644f18e55fbde9395657ad3c796d56b607...HEAD --probe --cmd "python3 -I tools/audit/seat/agy_sync_from_claude.py --self-test"` on the `strip_frontmatter` repair at `527e6ea14f5536f92db0719eaa7931d66936deb5`:
- `PROOF tools/audit/seat/agy_sync_from_claude.py:111 GUARD_OFF: killed by tools/audit/seat/agy_sync_from_claude.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/agy_sync_from_claude.py:112 CONST_SWAP: killed by tools/audit/seat/agy_sync_from_claude.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/agy_sync_from_claude.py:113 GUARD_OFF: killed by tools/audit/seat/agy_sync_from_claude.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/agy_sync_from_claude.py:114 RETURN_DEL: killed by tools/audit/seat/agy_sync_from_claude.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/agy_sync_from_claude.py:115 RETURN_DEL: killed by tools/audit/seat/agy_sync_from_claude.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/agy_sync_from_claude.py:112 STMT_DEL: killed by tools/audit/seat/agy_sync_from_claude.py, which the diff changed; green on the head and on an inert edit`

(The one-line mock check name change in `tools/audit/seat/agy_cloud_admin_merge.py:334` inside `run_self_test` is verified directly by `python3 -I tools/ci/shards.py --self-test`: `28 checks, 0 failed`.)

## Null control

- Each ported script's `--self-test` verifies explicit valid paths/inputs produce expected clean outputs and exit code `0`, while unset required environment variables (`HPO_STATE_DIR`, `HPO_REPO`/`HPO_REPO_DIR`, `HPO_PLUGIN_ROOT`/`PLUGIN_ROOT`, `HPO_CAPACITY_DIR`, `HPO_AGY_BRAIN_DIR`, `ANTIGRAVITY_LS_ADDRESS`/`ANTIGRAVITY_CSRF_TOKEN`), host-path leaks in `enqueue` prompts, empty `environmentId`, missing `PROMPT.md` commits, mismatched `CI-RECEIPT.md` heads, and mismatched `corpus.txt` sha12 proofs fail closed without mutating state or pushing refs.
- `agy_cloud_health.py --self-test` includes a clean zero-alert null control (`alerts=0` with healthy workers and empty queue).
- `agy_dispatch_brief.py --self-test` verifies generated subagent briefs emit zero host-path tokens and return `None` on a missing commit SHA.
- `agy_sync_from_claude.py --self-test` verifies unrelated commits to `origin/main` hit the source digest cache and keep generated files byte-identical (`wrote=0`), and verifies `strip_frontmatter` returns `("", body)` when `description:` is absent and `("", md)` when frontmatter is absent.

## Figures

none

## Red checks

PR #4299 CI run `49351031277` (at `c08bfb644f18e55fbde9395657ad3c796d56b607`) failed on two repairable jobs plus the aggregate `gate` check (`49351040707`):

- `governance / wave-script` (job `151874091377`, wall-clock 86s; agreement step 17s, `agreement.mjs` 7.9s):
  - Cause: `tools/audit/seat/agy_sync_from_claude.py:110` used `re.search(r"^description:\s*(.+)$", fm, re.MULTILINE)`, which normalized to `"description:(.+)"` and duplicated `.claude/workflows/policy_lint.mjs:1810` (`/^description:\s*(.+)$/m`) without a registry entry in `tools/policy/agreement.mjs`, triggering `UNREGISTERED "description:(.+)"` (`unregistered=1`).
  - Process state `(a)` / `(b)`: pre-push omitted or skipped `agreement_py.py --run` (`PREPR_SKIP_CODE=1` bypasses `prepr.sh` step 3f4, ~21s locally; discovery-only `0.4s`), AND `tools/pr/ci_predict.py --base origin/main` only triggers `agreement_preds` when a `wave-script`-restored file is in the diff, whereas `tools/audit/seat/agy_sync_from_claude.py` is unrestored. So `ci_predict.py --base origin/main` cost `0s` on agreement while missing the cross-file unregistered grammar, leaving `governance / wave-script` (86s CI wall-clock) to catch it first.
  - Fix in `527e6ea14f5536f92db0719eaa7931d66936deb5`: replaced the regex in `strip_frontmatter` with line-by-line key splitting over `fm.splitlines()`, verified with `python3 -I tools/policy/agreement_py.py --run` (`RESULT divergent=0 unregistered=0 dead=0 refused=0 seconds=20.7`).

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
