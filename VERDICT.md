Fix review: blocked d31a0884b98bfe381f2418b46cb5e70de8b943bb harness: agy_cloud_admin_merge.py fail-open VERDICT_HEAD_RE, agy_cloud_dispatch.py broken --payload parser, hpo_exec.sh vacuous HPO_REPO self-test, agy_cloud_health.py missing --no-tags, cloud_dispatch.py:595 unkilled mutant

bus-nonce: e9160f0aaee5e3e7027a5f5d8e7c55ef
Round: 1

## Block

- **Fail-open verdict check in `tools/audit/seat/agy_cloud_admin_merge.py:28,102,344` (`VERDICT_HEAD_RE`, `verify_verdict`, `run_self_test`) bypasses branch protection**:
  - `VERDICT_HEAD_RE = re.compile(r"^(?:Merge review:\s*\S+|Fix review:\s*merge)\s+([0-9a-f]{40})\b", re.I | re.M)` scans the entire `VERDICT.md` with `re.M` instead of matching only line 1, and accepts arbitrary `Merge review: <non-whitespace>` (which is outside `fix-review.md` grammar and accepts `Merge review: blocked` / `Merge review: reject`).
  - Because `run_admin_merge` disables ruleset `23698884` (`main-protect-checks`) before merging, a `Fix review: blocked` verdict whose body cites `Fix review: merge <head>` on line 2+ or a `Merge review: blocked <head>` verdict passes `verify_verdict` (`ev/repros.log`: `verify_verdict(blocked_quoting_merge_line2): ACCEPTED tip=d31a0884b98bfe381f2418b46cb5e70de8b943bb`; `verify_verdict(merge_review_blocked): ACCEPTED tip=d31a0884b98bfe381f2418b46cb5e70de8b943bb`).
  - `run_self_test` (`line 344`) stubs `VERDICT.md` as `"Merge review: approve {head}\n"` and omits negative controls for `Fix review: blocked` and multi-line verdicts quoting `Fix review: merge <head>`.
  - Fix: restrict `verify_verdict` to line 1 matching strict `^Fix review: merge ([0-9a-f]{40})$`, and cover `Fix review: blocked` (single-line and multi-line quoting `Fix review: merge <head>`) and wrong-head refusals in `--self-test`.

- **Broken `--payload` parser and missing `--self-test` coverage in `tools/audit/seat/agy_cloud_dispatch.py:278-291` (`load_prompt_or_payload`)**:
  - `load_prompt_or_payload` checks `e.get("content")` (`line 280`) and `ccr.get("messages")` (`line 283`), missing `tools/audit/seat/cloud_dispatch.py:506`'s nested `events[0]["data"]["message"]["content"]` schema (which sibling `agy_dispatch_brief.py:43` handles). Passing a payload from `cloud_dispatch.render(...)` to `agy_cloud_dispatch.py enqueue --payload ... --dry-run` exits `1` with `agy_cloud_dispatch: REFUSE no prompt text found in payload <tmp>/cd_payload.json` (`ev/repros.log`).
  - Lines `287-290` also require a line beginning with `"bus-nonce: "`, missing `cloud_dispatch.py`'s inline `Bus nonce: <32-hex>.` seat line, and `--self-test` does not exercise `--payload`.
  - Fix: extract `e["data"]["message"]["content"]` (matching `cloud_dispatch.py:506` / `agy_dispatch_brief.py:43`) and inline `Bus nonce:` tokens, and test `--payload` with `cloud_dispatch.render(...)` in `--self-test`.

- **Vacuous `HPO_REPO`/`HPO_REPO_DIR` unset-env check in `tools/audit/seat/hpo_exec.sh:36-42`**:
  - Check #2 runs `env HPO_STATE_DIR="$sdir" -u HPO_REPO -u HPO_REPO_DIR /bin/bash "$self" --env-only`, placing `NAME=VALUE` before `-u`. GNU `env` exits `127` with `env: '-u': No such file or directory` without invoking `hpo_exec.sh`, and line 36 does not check `REFUSE` output.
  - Deleting the production `HPO_REPO`/`HPO_REPO_DIR` guard (`lines 81-84`) leaves `hpo_exec.sh --self-test` green (`ev/repros.log`: `deleted_guard_rc=0`, `hpo_exec self-test: 4 checks, 0 failed`).
  - Fix: place `-u HPO_REPO -u HPO_REPO_DIR` before `HPO_STATE_DIR="$sdir"` in `env`, assert the `REFUSE` stderr message, and verify the deleted-guard mutant fails `--self-test`.

- **Missing `--no-tags` on queue clone in `tools/audit/seat/agy_cloud_health.py:158` (`_clone_queue`)**:
  - `throwaway_git_clone(repo_url, dest, "-q", "--depth", "1", "--branch", BRANCH)` omits `--no-tags`, fetching archive tags on every health poll against `agy_board.sh`'s 15 s timeout and repo `--no-tags` policy.
  - Fix: pass `--no-tags` to `throwaway_git_clone` and pin it in `--self-test`.

- **Unkilled mutant in `tools/audit/seat/cloud_dispatch.py:595` under `cloud_dispatch.py --self-test`**:
  - `mutant_run.py --probe --diff origin/main...HEAD --cmd "python3 -I tools/audit/seat/cloud_dispatch.py --self-test" --mutant "tools/audit/seat/cloud_dispatch.py:595 GUARD_OFF"` returned `SURVIVED tools/audit/seat/cloud_dispatch.py:595 GUARD_OFF: not killed, so no proof` (`RC=1`, `ev/probes.log`), because `publish_tree_updates` privacy refusal is only exercised by `agy_cloud_dispatch.py --self-test`, not by `cloud_dispatch.py --self-test` itself.
  - Fix: add direct `publish_tree_updates` privacy-refusal coverage to `cloud_dispatch.py --self-test`.

## Non-blocking

- `tools/audit/seat/agy_cloud_dispatch.py:70` (`_ROLE_INSTRUCTIONS["reviewer"]`) instructs cloud reviewers to push both `probe/rev-<pr>-<nonce8>` and `review/<pr>`, whereas `cloud_dispatch.py` / `cloud_relay.sh` normally routes via `probe/` unless explicit dual-ref dispatch is configured. Carry: dismissed: matches explicit Round 11 cloud-queue dual-ref dispatch instructions while default `cloud_dispatch.py` remains untouched.
- PR `#4299` modifies `.github/workflows/governance.yml`, matching `.github/CODEOWNERS` (`/.github/workflows/ @tvofi`), so `@tvofi` GitHub approving review is required before merge (`reviewDecision=REVIEW_REQUIRED`, `mergeStateStatus=BLOCKED`). `tools/ci/selftest_closures.json` is unowned per `.github/CODEOWNERS:133`. Carry: dismissed: GitHub code-owner approval is an orchestrator/owner gate outside branch defects.
- Commit `c08bfb644f` had `pr-contract / pr-contract` red (`job 151931648084`: body omitted `governance / wave-script` under `## Red checks`); the body was subsequently updated and `d31a0884` `pr-contract` passed (`job 152032133385`: `PR-BODY: 0 error(s)`). Carry: dismissed: resolved by updated PR body prior to reviewed head.
- Unrequired `tests / nightly-status` (`job 151956186575`) failed due to scheduled `main` run `49188968197` (`mutation-nightly`); `merge_train.py classify` at `d31a0884b98bfe381f2418b46cb5e70de8b943bb` (`--stage verdict`) exits `0` (`GREEN`). Carry: dismissed: unrequired nightly lane failure on `main`.
- `tools/audit/seat/agy_cloud_dispatch.py --self-test` failed check #15 (`init-queue`) on this VM (`$USER=antigravity`) under `origin/main`'s `ref_privacy.py` (`account-name in README.md`), while passing `22 checks, 0 failed` on CI (`job 151956186407`) and passing `registry_refusals (0)` under `origin/handoff/r11-antigravity-instruments:tools/audit/seat/ref_privacy.py` (which only flagged `agy_cloud_dispatch.py:733` via its unmerged `local-tool-path` fixture check). Carry: dismissed: VM username collision fixed in unmerged handoff `ref_privacy.py` and clean on CI runner.

## Evidence

- Target head & mergeability (`ev/HEAD.txt`, `ev/merge_tree.txt`, `ev/classify.txt`):
  - `HEAD`: `d31a0884b98bfe381f2418b46cb5e70de8b943bb`, merge-base with `origin/main`: `518e7d94ee78dc36bb6c9ffd598f2755d38f4cac` (`26 files changed, 3468 insertions(+)`).
  - `VERSION`, `RELEASE_NOTES.md`, `custom_components/heatpump_optimizer/manifest.json`: diff empty (`0` changes).
  - `git merge-tree --write-tree origin/main HEAD`: `2b6f74c06066da6aedd15a76069aacd4be092d60` (`LEDGER-MERGE: resolved tests/closures.json`, exit `0`).
  - `merge_train.py classify d31a0884b98bfe381f2418b46cb5e70de8b943bb --repo tvofi/heatpump_optimizer --pr 4299 --stage verdict`: `GREEN ... pending: none red: none stage: verdict ready cause: none reds: tests / nightly-status=unread` (exit `0`).
  - `carry_audit.py pr 4299`: `CARRY-AUDIT #4299: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)` (exit `0`).
- Port `--self-test` and shell checks (`ev/selftests.log`, `ev/ci_summary.txt`):
  - Local passing: `agy_cloud_health.py` (`8 checks, 0 failed`), `agy_cloud_admin_merge.py` (`9 checks, 0 failed`), `agy_dispatch_brief.py` (`8 checks, 0 failed`), `agy_capacity_sample.py` (`8 checks, 0 failed`), `agy_sync_from_claude.py` (`17 checks, 0 failed`), `cloud_dispatch.py` (`255 checks, 0 failed`), `agy_board.sh` (`bash -n` + `2 checks, 0 failed`), `agy_compact_done.sh` (`bash -n` + `3 checks, 0 failed`), `agy_wake.sh` (`bash -n` + `3 checks, 0 failed`), `hpo_exec.sh` (`bash -n` + `4 checks, 0 failed`, check #2 vacuous per `ev/repros.log`).
  - Local VM-account collision: `agy_cloud_dispatch.py --self-test` (`22 checks, 1 failed` on `init-queue` `account-name in README.md`); CI `governance / instrument-self-tests` (`job 151956186407`) ran all 10 `agy-local-ports` checks and passed (`22 checks, 0 failed` for `agy_cloud_dispatch`).
- Mutation probes (`ev/probes.log`):
  - Killed (`PROOF`): `agy_dispatch_brief.py:28 GUARD_OFF`, `agy_capacity_sample.py:27 CONST_SWAP`, `agy_cloud_admin_merge.py:77 GUARD_OFF`, `agy_sync_from_claude.py:{111 GUARD_OFF, 112 CONST_SWAP, 113 GUARD_OFF, 114 RETURN_DEL, 115 RETURN_DEL}`, `agy_cloud_health.py:91 GUARD_OFF`.
  - Survived (`RC=1`): `cloud_dispatch.py:595 GUARD_OFF` against `cloud_dispatch.py --self-test`.
- Static, scope, and hygiene checks (`ev/static_checks.log`, `ev/selftest_scope.log`, `ev/ref_privacy_h.log`, `ev/checks_final.log`):
  - `selftest_wiring.py --check`: `172 self-testing, 172 wired, 0 unwired`, `0 index gap(s)`.
  - `selftest_scope.py static`: `134 gated step(s), 0 problem(s)`; `selftest_scope.py --self-test`: `185 checks, 0 failed`.
  - `tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`.
  - `shell_hazard.py --check`: exit `0`; `bare_array.py --check`: exit `0`.
  - `tests/throwaway_git.py --check`: `0 raw git init or clone site(s) refused, 0 stale allow entries at HEAD`.
  - `offline_spy.py` (6 Python ports): `network=0`, `remote_git=0` on all 6 (`5` `rc=0`, `agy_cloud_dispatch.py` `rc=1` solely from `init-queue` `account-name`).
  - `tests/structure.py`: `STRUCTURE RATCHET PASSED` (0 budget raises); `tests/comment_ratchet.py`: `comment_ratchet: OK` (`2262 -> 2262`).
  - `tests/closure.py select`: `MODE: FULL` (`tools/ci/selftest_closures.json` changed); `tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
  - `tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 518e7d94ee78`.
  - `tools/ci/shards.py --self-test`: `28 checks, 0 failed`.
  - `tools/policy/agreement_py.py --run`: `RESULT divergent=0 unregistered=0 dead=0 refused=0` (`AGREEMENT ok`, `28 closure file(s)` covered).
  - `tests/doc_claims.py`: timed out locally after ~10 min (`exit -1`) without BLAS thread pinning during Coordinator simulation claims; covered on `d31a0884` by green CI `tests / fast (3.14, 2/4)` (`job 151967809351`) and `tests / closures` (`job 151967809424`). `tests/entities.py` skipped full walk locally (`PR` touches zero `custom_components/` files and adds `6` `.py` ports to `inert_reads` in `tests/closures.json`); covered by CI `tests / fast (3.14, 1/4)` (`job 151967809439`).
  - Final checks (`ev/checks_final.log`, `ev/checks2_summary.log`): `node tools/policy/policy_lint.mjs` (`TOTAL: 0 error(s) across 58 policy file(s)`; `KNOWN-BAD: 5 of 5`; `FIXTURE ok: 96 error(s) hold 281 pins`), `review_strength.py --self-test` (`146 checks, 0 failed`), `carry_audit.py --self-test` (`462 checks, 0 failed`), `archscore --diff 518e7d94ee78` (merge-base: `Architecture score: dS +0.0000 NULL`; vs advanced `origin/main`: `dS -0.0023 WORSENS (inadmissible: coord_footprint 2489->2493)`).
