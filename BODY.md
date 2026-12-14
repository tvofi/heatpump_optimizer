## Summary

Ported all 10 Antigravity orchestrator plugin helper scripts into tracked `tools/audit/seat/` instruments with environment-driven path resolution, fail-closed unset-environment refusals, Bash 3.2 / `shell_hazard.py` / `bare_array.py` hygiene, offline `--self-test` suites verified via `offline_spy.py`, workflow wiring in `.github/workflows/governance.yml` (`agy-local-ports`) + `tools/ci/selftest_closures.json`, `tests/closures.json` `INERT READS` entries for `tests/entities.py`, and instrument docs under `tools/audit/seat/INSTRUMENTS.md` and `tools/audit/seat/instruments/`.

- Ported Python tools: `tools/audit/seat/agy_cloud_dispatch.py`, `tools/audit/seat/agy_cloud_health.py`, `tools/audit/seat/agy_cloud_admin_merge.py`, `tools/audit/seat/agy_dispatch_brief.py`, `tools/audit/seat/agy_sync_from_claude.py`, `tools/audit/seat/agy_capacity_sample.py`.
- Ported Bash tools: `tools/audit/seat/agy_board.sh`, `tools/audit/seat/agy_wake.sh`, `tools/audit/seat/agy_compact_done.sh`, `tools/audit/seat/hpo_exec.sh`.
- Added guarded `publish_tree_updates(...)` in `tools/audit/seat/cloud_dispatch.py` (calling `ref_privacy.refusal` and `throwaway_git_init`) so `agy_cloud_dispatch.py` delegates `dispatch/agy-cloud-queue` pushes without modifying `ref_privacy.py` or duplicating git-plumbing push sites.
- Strictly respected non-overlap boundaries: `.agents/**`, `AGENTS.md`, `tools/policy/rules_sync.mjs`, `tools/policy/agy_hook_bridge.py`, `tools/audit/seat/{seat_gen,policy_reread_check,token_ledger,session_yield,ref_privacy,plan_public}.py`, `VERSION`, `RELEASE_NOTES.md`, and `*_budgets.json` untouched.
- Verification at `4ba875d18c6d6bd2e638886216aba84076eabddd`: `offline_spy.py` across all 6 Python ports (`6 files, 0 refused`; `agy_cloud_dispatch` 22, `agy_cloud_health` 8, `agy_cloud_admin_merge` 9, `agy_dispatch_brief` 8, `agy_sync_from_claude` 15, `agy_capacity_sample` 8; all `0 failed`, `network=0`, `remote_git=0`), `bash -n` + `--self-test` across all 4 shell ports (`agy_board` 2, `agy_wake` 3, `agy_compact_done` 3, `hpo_exec` 4; all `0 failed`), `tmp_paths.py --check` (`0 refused`), `ref_privacy.py --check` (`0 refused`), `shell_hazard.py --check`, `bare_array.py --check`, `throwaway_git.py --check` (`0 refused`), `selftest_wiring.py --check` (`172 self-testing, 172 wired, 0 unwired`, `0 index gap(s)`), `selftest_scope.py static` (`134 gated step(s), 0 problem(s)`), and `ci_predict.py --base origin/main` (`0 predicted red(s)`). Note: unscoped full `tests/run.sh`, full `tests/replay.py`, `tests/optimality.py`, and Linux `selftest_scope.py record` (`strace`) were not run on Darwin; `tools/ci/selftest_closures.json` carries exact `run_sha` and expected reads for `agy-local-ports`, leaving Linux trace absorption to `selftest-absorb` on main if extra reads occur.

## Closes

None (`R11-ANTIGRAVITY-PORTS`; local Antigravity plugin port with no backing GitHub issue).

## Head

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

## Null control

- Each ported script's `--self-test` verifies explicit valid paths/inputs produce expected clean outputs and exit code `0`, while unset required environment variables (`HPO_STATE_DIR`, `HPO_REPO`/`HPO_REPO_DIR`, `HPO_PLUGIN_ROOT`/`PLUGIN_ROOT`, `HPO_CAPACITY_DIR`, `HPO_AGY_BRAIN_DIR`, `ANTIGRAVITY_LS_ADDRESS`/`ANTIGRAVITY_CSRF_TOKEN`), host-path leaks in `enqueue` prompts, empty `environmentId`, missing `PROMPT.md` commits, mismatched `CI-RECEIPT.md` heads, and mismatched `corpus.txt` sha12 proofs fail closed without mutating state or pushing refs.
- `agy_cloud_health.py --self-test` includes a clean zero-alert null control (`alerts=0` with healthy workers and empty queue).
- `agy_dispatch_brief.py --self-test` verifies generated subagent briefs emit zero host-path tokens and return `None` on a missing commit SHA.
- `agy_sync_from_claude.py --self-test` verifies unrelated commits to `origin/main` hit the source digest cache and keep generated files byte-identical (`wrote=0`).

## Figures

none

## Red checks

none

## Unpinned sites

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
