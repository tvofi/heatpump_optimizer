## HPO Cloud Seat Dispatch (fixer / r11-ci-flake-hardening-repair)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4291`
- Target base/head SHA: `7aad44c4fe75bfc1b60e37ac43c37a581920301e`
- Expected return ref(s): `refs/heads/handoff/r11-ci-flake-hardening-repair`, `refs/heads/handoff-body/r11-ci-flake-hardening-repair`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Repair Fixer: PR `#4291` (`R11-CI-FLAKE-HARDENING`) `rev-4291` Harness Block

PR `#4291` (`fix/r11-ci-flake-hardening`, head `7aad44c4fe75bfc1b60e37ac43c37a581920301e`) was blocked by Round-1 review (`origin/verdict/4291` `fdfef39434`, `origin/review/4291` `1adc7df94df759a11095667e9cc8a581fe1168d1`, `origin/probe/rev-4291-361d0547` `365fb4c10b72`).

## Exact Git & Environment Setup
1. Fetch cleanly (`--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main \
     7aad44c4fe75bfc1b60e37ac43c37a581920301e \
     refs/pull/4291/head:refs/remotes/origin/pr-4291 \
     refs/heads/review/4291:refs/remotes/origin/review/4291 \
     refs/heads/probe/rev-4291-361d0547:refs/remotes/origin/probe/rev-4291-361d0547
   ```
2. Check out a detached worktree at `7aad44c4fe75bfc1b60e37ac43c37a581920301e` (or latest `origin/pr-4291`) and merge latest `origin/main` cleanly (including `v10.4.8` if already stamped, leaving `VERSION`/`manifest.json`/`RELEASE_NOTES.md`/claim files byte-identical to `origin/main`).
3. Ensure setup if needed (`bash tools/audit/seat/cloud-setup.sh --kernels`).
4. Read in full:
   - `dev/governance/roles/fixer.md`
   - `origin/review/4291:VERDICT.md` (or `origin/probe/rev-4291-361d0547:verdict.md`) and its `ev/` logs.

## All 3 Blocking Findings to Fix
1. **`tools/ci/gate.py:383-396` (`_stale_budget_raise_jobs`)**:
   - Currently `_stale_budget_raise_jobs` only exempts non-required jobs (`j["name"] not in req and j["name"] != "prelude" and not shards.is_fast(...)`) when `conclusion == "skipped"`, NOT when failing (`conclusion == "failure"`). As a result, non-required `tests / nightly-status` failure blocks auto-rerun on real `CI code` runs!
   - Fix `_stale_budget_raise_jobs` so non-required jobs (like `tests / nightly-status`) are ignored cleanly regardless of whether they conclude `"skipped"` or `"failure"`, and test against real payload shapes including `tests / nightly-status` failing alongside `budget-raise-gate` + `gate`.
2. **`tools/ci/gate.py:392, 418, 477-479` (`GUARD_OFF` mutant & fail-open empty `review_state`)**:
   - Add `--self-test` cases covering `in_progress` and `cancelled` `budget-raise-gate` job conclusions so `tools/ci/gate.py:392 GUARD_OFF` and `:393 RETURN_DEL` are killed.
   - Fail CLOSED when `review_state` is missing (`None`) or empty (`""`) on `pull_request_review` events (`gate.main(["--refresh"], ...)` must NOT post `rerun-failed-jobs` unless `review_state == "approved"`), and add `--self-test` assertions for missing/empty/`changes_requested` `review_state`.
3. **`tests/replay.py:3394, 3408, 3416-3418` (4 surviving mutants in `replay.controls()`)**:
   - Pin `bool(offenders)` in `cpu_spike_only` (`replay.controls()` must assert that a clean passing fixture with `offenders == []` makes `calls == 0`, catching deletion of `bool(offenders) and`).
   - Pin `COST_ARMS_SKIPPED` (`if name in COST_ARMS_SKIPPED: return False`), `short_doubling`, and `cycles > 0 and entities > 0` in `replay.controls()` (e.g., passing non-empty `hots` for skipped arms, testing short-doubling and zero-cycle/zero-entity cases) so all 4 mutants (`M1`, `M5`, `M7`, `M9`) are killed!

## Scoped Verification (`fixer.md` steps 2–8; 2-vCPU VM — NEVER run full `tests/run.sh` or full `tests/replay.py`!)
1. Failing tests first, then exact mutation proof:
   - `python3 -I tools/ci/gate.py --self-test`
   - `python3 -I tests/replay.py --controls` (or exact controls runner in `tests/replay.py` — NOT full fixture replay!)
   - `tools/audit/seat/mutant_run.py --diff origin/main...HEAD ...` covering `tools/ci/gate.py` & `tests/replay.py` changes, plus `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main` (zero unpinned survivors!).
   - `python3 tests/structure.py`, `python3 tests/doc_claims.py`, `node tools/policy/policy_lint.mjs`, `python3 tools/audit/machinery_ratchet.py`, `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`.
2. Refresh PR `#4291` body (`/tmp/body-4291-repair.md`, updating `## Head`, `## Verification`, `## Mutation proof`, `## Figures`, preserving `exemptions` / machinery justification if present, zero local host paths), and verify:
   ```bash
   PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-4291-repair.md
   ```

## Push Return Refs
1. `git push origin HEAD:refs/heads/handoff/r11-ci-flake-hardening-repair`
2. `bash tools/pr/body_push.sh r11-ci-flake-hardening-repair /tmp/body-4291-repair.md` (`refs/heads/handoff-body/r11-ci-flake-hardening-repair`).
