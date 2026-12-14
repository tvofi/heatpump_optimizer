Fix review: blocked 7aad44c4fe75bfc1b60e37ac43c37a581920301e harness: gate._stale_budget_raise_jobs rejects runs when non-required jobs fail, plus mutation and fail-open gaps

bus-nonce: 361d05474c72e9dd66979908e7bd11ba

RESULT verdict=blocked
RESULT head=7aad44c4fe75bfc1b60e37ac43c37a581920301e
RESULT class=harness

## Summary

Adversarial fix-review of PR #4291 (`fix/r11-ci-flake-hardening`, head `7aad44c4fe75bfc1b60e37ac43c37a581920301e`, authored code `4d58bb5fb076122d3f2fafb2e7d468fc8cf83dbc`, merge base `e44d291e342383d22105b3c292b3e2a1c6b4b490`).
The `tests/replay.py` 1x CPU/loop spike confirmation logic behaves cleanly on all tested functional and cost failure scenarios, and live CI (`49241485787` attempt 1) demonstrated `synthetic-dhw-only.json` triggering 1x confirmation and still failing cleanly when elevated latency persisted. However, PR #4291 is blocked by a real-CI defect in `tools/ci/gate.py` `_stale_budget_raise_jobs` alongside mutation-coverage and fail-open defects in both `tools/ci/gate.py` and `tests/replay.py`.

## Blocking Findings

1. **`tools/ci/gate.py:383-396` (`_stale_budget_raise_jobs`): Non-required failing jobs (notably `tests / nightly-status`) block stale `budget-raise-gate` auto-reruns on real `CI code` runs.**
   - `_stale_budget_raise_jobs` exempts non-required jobs (`j["name"] not in req and j["name"] != "prelude" and not shards.is_fast(...)`) only when `conclusion == "skipped"` (lines 388-391), NOT when a non-required job concludes `"failure"`.
   - `tests / nightly-status` is not in `gate_required()`, runs on every `CI code` `pull_request` run, and concludes `"failure"` whenever `main`'s latest `nightly.yml` schedule failed (`49188968197`, failing on all recent Dec 14 `CI code` runs `#4271`, `#4287`, `#4291`, `#4290`, `#4282` and historically `#3940`, `#3909`, `#4033`, `#4174`). While `gate.judge()` passes with `tests / nightly-status` failing (as on PR #4291's own `49241485787` attempt 2), `_stale_budget_raise_jobs` includes `tests / nightly-status` in `bad` and returns `False` at `names <= {_BRG_JOB, "gate"}`.
   - Verified on real GitHub Actions job payloads: `_stale_budget_raise_jobs` returns `False` on PR #3940 (`46135118033` attempt 1: `budget-raise-gate`, `tests / nightly-status`, `gate` failed; removing `tests / nightly-status` as in `CI edit` `46135120214` returns `True`) and on PR #4290 (`49229151933` attempt 2: returns `False` with `tests / nightly-status`, `True` without it). (When a PR body does not pre-answer `budget-raise-gate` under `## Red checks`, `pr-contract / pr-contract` also cascades red on attempt 1, as in `#4033` `46985485980` and `#3909` `45804968378`.)

2. **`tools/ci/gate.py:392,418,477-479`: Surviving mutant on `GUARD_OFF` and fail-open empty `review_state`.**
   - `tools/audit/seat/mutant_run.py` against `python3 -I tools/ci/gate.py --self-test` leaves `tools/ci/gate.py:392 GUARD_OFF` (`if not bad or not all(j.get("conclusion") == "failure" for j in bad): return False` -> `if False:`) and `:393 RETURN_DEL` surviving because `--self-test` has no `in_progress` or `cancelled` `budget-raise-gate` job case.
   - `refresh` checks `ctx.get("review_state", "") in ("", "approved")` (`gate.py:418`), and `main` omits `review_state` when `review.state` is empty/missing (`gate.py:477-479`). Verified with `gate.main(["--refresh"], ...)`: a `pull_request_review` event with missing (`None`) or empty (`""`) `review.state` posts `rerun-failed-jobs` instead of failing closed.

3. **`tests/replay.py:3394,3408,3416-3418`: Surviving mutants in `replay.controls()` including `cpu_spike_only` clean-pass regression.**
   - Deleting `bool(offenders) and` in `cpu_spike_only` (`M1`) survives `replay.controls()` (`0/45` failed), yet causes `should_confirm_cpu_spike` and `grade_ran` to trigger confirmation re-measures on clean passing fixtures (`offenders == []` -> `all(...) == True`, verified `calls=1` vs baseline `calls=0` on `synthetic-dhw-only.json` with passing cost metrics).
   - Deleting `if name in COST_ARMS_SKIPPED: return False` (`M7`), `short_doubling` (`M5`), or `cycles > 0 and entities > 0` (`M9`) also survives `replay.controls()` (`0/45` failed), because `control:cycle_cost:cpu_spike_confirmation` passes `hots={}` for the `COST_ARMS_SKIPPED` arm (`arms_detected` already returns `False`).

## Context

`@tvofi` CODEOWNERS approval on `tools/ci/gate.py` is required at merge (`merge_train.py`), not at `fix-review` stage (`merge_train.py classify ... --stage review` is `GREEN`). Three-dot `env_drift.py --claims-only` against merge base `e44d291e342383d22105b3c292b3e2a1c6b4b490` passes (`claims hygiene: e44d291e342383d22105b3c292b3e2a1c6b4b490 ok`); two-dot `env_drift.py --claims-only origin/main` flags `RECORD PR CLAIMS` solely because `origin/main` advanced ahead of the branch's merge base.
