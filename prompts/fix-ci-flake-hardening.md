## HPO Cloud Seat Dispatch (fixer / r11-ci-flake-hardening)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Target base/head SHA: `f1c05f911444d9e4cd5a466d23ede937b2b6baa2`
- Expected return ref(s): `refs/heads/handoff/r11-ci-flake-hardening`, `refs/heads/handoff-body/r11-ci-flake-hardening`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Fixer Dispatch: `fix-ci-flake-hardening` (`r11-ci-flake-hardening`)

Owner-requested CI-tooling fly-in (exempt from instrument freeze per owner order + 2026-12-06 CI-tooling ruling). Start from `origin/main` (`f1c05f9114` or latest `origin/main` at fetch).

## Exact Git Setup
1. Fetch `origin/main` cleanly (`--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main
   ```
2. Check out a detached worktree at `origin/main` and read `dev/governance/roles/fixer.md`, `tests/replay.py`, `tools/ci/gate.py`, `.github/workflows/ci.yml`, and `tools/audit/machinery_ratchet.py` completely.

## Strict Non-Weakening Rules & Scope Guardrail
- NEVER widen `COST_BUDGETS` or `COST_CLASS_BUDGETS`.
- NEVER mask functional/invariant or `peak_kib` failures.
- Keep ALL three `cycle_cost` doubling perturbation arms (`cpu`, `memory`, `loop_cpu`) strictly red on regression.
- Do NOT mask `tests/features_model.py` / `S0` wood-coil in CI — its production root fix is already in `R11-ZERO-POWER-BUILDS-T3`.
- Keep `tests/structure.py` budgets flat/downward (`machinery_ratchet.py` & `tests/doc_claims.py` `<= 40` word comment/doc sentences passing) and do NOT emit local host home paths anywhere.

## Required Implementations & Unit/Perturbation Tests
1. **Fix 1 (`tests/replay.py` — 1x noisy-neighbor confirmation re-measure strictly for `cycle_cost`)**:
   - When a fixture's clean `cycle_cost` check fails **ONLY** on `cpu_ratio` or `loop_cpu_ratio` (NOT functional invariants, NOT `peak_kib` memory, NOT any of the 3 doubled perturbation arms), automatically run ONE confirmation re-measure of that single fixture's clean timed pass + fresh `job_rulers`.
   - Pass ONLY if the confirmation pass lands cleanly inside `(budget / 2, budget]`, printing an explicit `[flake-recovered]` line with both draws and `ref_ms`; if the confirmation pass also breaches, FAIL as before.
   - Add a deterministic unit test + perturbation control in `tests/replay.py` (or its unit test file) proving: (a) a simulated single-pass transient spike recovers on the clean confirmation pass, and (b) a persistent 2x regression fails BOTH passes and stays red.
2. **Fix 2 (`tools/ci/gate.py` `--refresh` — auto-rerun stale `budget-raise-gate` on `pull_request_review`)**:
   - In `tools/ci/gate.py` `refresh(ctx, get, post)` (invoked by `cancel-superseded` in `.github/workflows/ci.yml` on `pull_request_review` events): in addition to re-running completed `gate` jobs at the same head SHA, detect any completed `pull_request` run at `ctx["head"]` whose failed jobs are restricted to `budget-raise-gate / budget-raise-gate` (and optionally `gate`), respect `ATTEMPT_CAP`, and POST `repos/{repo}/actions/runs/{r['id']}/rerun-failed-jobs` so `@tvofi` review approval automatically clears stale pre-approval `budget-raise-gate` failures (the `#4273`/`#4240` stall).
   - Add unit tests in `tools/ci/gate.py`'s `self_test()` covering both the matching case (triggers `rerun-failed-jobs`) and null control (does NOT rerun a run that failed `tests / fast` or is at an older SHA).

## Verification & PR Body (`fixer.md` steps 2–8)
Run ONLY fast targeted checks (EXPLICITLY FORBID unscoped full `tests/run.sh`, `tests/stress.py`, or unscoped `prepr.sh`):
```bash
python3 tools/ci/gate.py --self-test
PYTHONPATH=tests/hastub python3 tests/replay.py
python3 tests/structure.py
PYTHONPATH=tests/hastub python3 tests/doc_claims.py
python3 tools/audit/machinery_ratchet.py --check || python3 tools/audit/machinery_ratchet.py
```
(Also verify any new/changed `tools/ci/gate.py` & `tests/replay.py` mutation pins / self-tests / closures registration if applicable, e.g. `python3 tests/closure.py check`!)

Write PR body `/tmp/body-ci-flake-hardening.md` conforming to `.github/PULL_REQUEST_TEMPLATE.md` (`## Head`, `## Mutation proof`, `## Null control`, `## Figures`, `## Red checks`, `## Forward-carry`, `## Friction`, `## Contribution licence`), and verify:
```bash
PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-ci-flake-hardening.md
```

## Push Return Refs
1. Push the verified commit to:
   `git push origin HEAD:refs/heads/handoff/r11-ci-flake-hardening`
2. Push the PR body via `body_push.sh`:
   `bash tools/pr/body_push.sh r11-ci-flake-hardening /tmp/body-ci-flake-hardening.md`
   (which lands on `refs/heads/handoff-body/r11-ci-flake-hardening`).
