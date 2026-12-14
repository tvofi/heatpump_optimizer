Fix review: merge 3858f6e476f8f7e72d29228cc6bc216fc549f092

bus-nonce: 270fe4cd87a53b6c5061d395a356f5ce
Round: 2

RESULT verdict=merge
RESULT head=3858f6e476f8f7e72d29228cc6bc216fc549f092

## Summary

Round 2 adversarial fix-review of PR #4291 (`fix/r11-ci-flake-hardening`) at head `3858f6e476f8f7e72d29228cc6bc216fc549f092` (merge base `68501a2054e48a4d479fad2c41ff25f5ce6fa13e`, Round 1 head `7aad44c4fe75bfc1b60e37ac43c37a581920301e`, Round 2 code commit `50f4e0cd9de1d1b11a00895ec7199ceb90830431`).
All three Round-1 `harness` blockers are fixed and killed under targeted mutant probes. The full three-dot diff against `origin/main` (`dev/programme/delivery/4291.md`, `tests/replay.py`, `tools/ci/gate.py`) passes all scoped self-tests, ratchets, and policy checks, and live CI (`49302681818` `gate`, `49302694227`, `49304542970`) is green (`merge_train.py classify --stage verdict`: `GREEN`).

## Verification of Round-1 Findings

1. `tools/ci/gate.py:383-398` (`_stale_budget_raise_jobs`): Fixed to exempt non-required job `failure` as well as `skipped` conclusions (`j.get("conclusion") in ("skipped", "failure")` when `name not in req`, `name not in ("prelude", "gate")`, and `not shards.is_fast(j.get("name") or "")`). Verified against live GitHub Actions job payloads from PR #3940 (`46135118033`) and PR #4290 (`49229151933`) where `tests / nightly-status` failed alongside `budget-raise-gate / budget-raise-gate`: both now evaluate to `True`, while sharded or unsharded required test failures, `pr-contract / pr-contract`, `prelude`, skipped `gate`, and skipped required jobs evaluate to `False`.
2. `tools/ci/gate.py:392-393,416-418,477-479` (`GUARD_OFF` and fail-open `review_state`): Fixed `refresh` (`ctx.get("action") != "dismissed" and (ctx.get("review_state") or "").lower() == "approved"`) and `main --refresh` (always populates `review_state` on `pull_request_review`), and added `in_progress`/`cancelled` `budget-raise-gate`, missing/`None`/empty/`changes_requested` `review_state`, and `main --refresh` null controls (`gate.py --self-test`: 180 checks, 0 failed). Targeted mutant probes (`tools/audit/seat/mutant_run.py`) kill `GUARD_OFF` at `:392`, `RETURN_DEL` at `:393`, `GUARD_OFF` at `:395`, `CMP_BOUND` at `:398`, `GUARD_OFF` at `:438/:439/:477`, plus revert probes for non-required failure exemption and fail-open `review_state`.
3. `tests/replay.py:1440-1493` (`control:cycle_cost:cpu_spike_confirmation`): Fixed by adding clean-pass (`c_clean == (0, 0)`), short-doubling (`c_short_cpu`, `c_short_loop`), zero-count (`c_zero_cyc`, `c_zero_ent`), and populated `COST_ARMS_SKIPPED` (`should_confirm_cpu_spike` with full `hots` and `graded`) assertions (`replay.controls()`: 45/45 passed). Targeted mutant probes kill `bool(offenders)` removal, `cpu_spike_only -> True`, `short_doubling` removal, `COST_ARMS_SKIPPED` removal, `cycles > 0 and entities > 0` removal, plus 8 additional confirmation/guard mutants (13/13 `KILLED`, `SURVIVED NULL`). AST equality against merge base `68501a2054e48a4d479fad2c41ff25f5ce6fa13e` confirms `COST_BUDGETS`, `COST_CLASS_BUDGETS`, `COST_RUNNER_CLASSES`, `COST_ARMS_SKIPPED`, `COST_DETECTION`, and `COST_CUTS` are unchanged.

## Evidence

- `git merge-tree --write-tree origin/main 3858f6e476f8f7e72d29228cc6bc216fc549f092`: exit 0 (`3504ffd651ce8a28e4bd96a136eb040ec87a0b53`).
- `python3 -I tools/audit/seat/merge_train.py classify 3858f6e476f8f7e72d29228cc6bc216fc549f092 --repo tvofi/heatpump_optimizer --pr 4291 --stage verdict`: `GREEN 3858f6e476f8f7e72d29228cc6bc216fc549f092 pending: none red: none stage: verdict ready cause: none reds: tests / nightly-status=introduced`.
- Live CI on `3858f6e476f8f7e72d29228cc6bc216fc549f092`: `CI code` (`49302681818`) `gate` `success`, `tests / replay` `success` (`ALL 213 replay checks PASSED`, `2213.2 s`), `tests / mutation` `success` (`MUTATION TABLE PASSED (empty scope)`), `governance / instrument-self-tests` `success` (`gate.py`, `shards.py`, `sweep.py`, `selftest_scope.py` `success`), `pr-contract / pr-contract` `success` (`CARRY-AUDIT: 0 finding item(s)`, `record red-history: 6 commit(s) between origin/main and this head, every failure conclusion across them: tests / nightly-status`), `arch-score / arch-score` `success`, `budget-raise-gate / budget-raise-gate` `success`; `CI edit` (`49302694227`, `49304542970`) `gate` `success`.
- `python3 -I tools/ci/gate.py --self-test`: `gate self-test: 180 checks, 0 failed`.
- `PYTHONPATH=tests/hastub python3 -c "import sys; sys.path.insert(0, 'tests'); import replay; r=replay.controls(); print(len(r), [x for x in r if not x[1]])"`: `45 []`.
- `tools/audit/seat/mutant_run.py`:
  - `tools/ci/gate.py` `--probe --diff`: 22/22 production mutants `PROOF` (`392 GUARD_OFF`, `393 RETURN_DEL`, `395 GUARD_OFF`, `398 CMP_BOUND`, `421 GUARD_OFF`, `423 GUARD_OFF`, `425 CALL_DEL`, `428 GUARD_OFF`, `429 GUARD_OFF`, `432 GUARD_OFF`, `432 CMP_BOUND`, `437 CONST_SWAP`, `438 GUARD_OFF`, `439 GUARD_OFF`, `439 CONST_SWAP`, `440 STMT_DEL`, `443 STMT_DEL`, `444 STMT_DEL`, `446 CONST_SWAP`, `477 GUARD_OFF`, `478 STMT_DEL`, `479 STMT_DEL`).
  - `tools/ci/gate.py` `--spec`: 13/13 `KILLED`, `SURVIVED NULL`.
  - `tests/replay.py` `--spec`: 13/13 `KILLED`, `SURVIVED NULL`.
- `python3 tools/audit/machinery_ratchet.py --self-test` (`72 checks, 0 failed`) and `--check --base origin/main` (`nonproduction_merges 429 <= 454 + band 5`, `churn_per_kilo_product_lines 19053 <= 34898 + band 3636`, `target nonproduction_merges 429 <= 454 + band 5`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (zero metric growth).
- `python3 tests/comment_ratchet.py`: `comment_ratchet: OK` (`files=229 long_units_base=2262 long_units_head=2262`).
- `PYTHONPATH=tests:tests/hastub python3 tests/doc_claims.py`: `ALL 473 checks PASSED`.
- `PYTHONPATH=tests:tests/hastub python3 tests/env_drift.py --claims-only origin/main` and against merge base `68501a2054e48a4d479fad2c41ff25f5ce6fa13e`: `claims hygiene: origin/main ok` and `claims hygiene: 68501a2054e48a4d479fad2c41ff25f5ce6fa13e ok`.
- `python3 tests/layout.py --base origin/main`: `layout: GITIGNORE: 0 finding(s)`, `layout: GUARD: 0 refusal(s) against 68501a2054e4`, `layout self-test: ok`.
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 96 error(s) hold 281 pins across 12 check classes`.
- `python3 -I tools/ci/selftest_scope.py --self-test` (`185 checks, 0 failed`) and `static` (`133 gated step(s), 0 problem(s)`).
- `python3 -I tools/audit/carry_audit.py pr 4291`: `CARRY-AUDIT #4291: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)`.
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json` version, and `RELEASE_NOTES.md` headings untouched (`0` diffs against merge base `68501a2054e48a4d479fad2c41ff25f5ce6fa13e`).
- CODEOWNERS: PR #4291 touches `tools/ci/gate.py` (`/tools/ci/ @tvofi`), requiring `@tvofi` approving review at merge.
- Note: body: `## Head` retains Round 1 commit `4d58bb5fb076122d3f2fafb2e7d468fc8cf83dbc` below `3858f6e476f8f7e72d29228cc6bc216fc549f092` and the verification summary lists 159 checks for `gate.py --self-test` (180 checks at HEAD).
