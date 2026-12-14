## HPO Cloud Seat Dispatch (fixer / r11-hotfix-cold-rank-wood-coil)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Target base/head SHA: `a4dd3e429c2ba41c8ae7ddbedee0f5fda6f4f7c9`
- Expected return ref(s): `refs/heads/handoff/r11-hotfix-cold-rank-wood-coil`, `refs/heads/handoff-body/r11-hotfix-cold-rank-wood-coil`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Task: fix-main-cold-rank-features-model (`r11-hotfix-cold-rank-wood-coil`)

**HIGH-PRIORITY HOTFIX (`main` red on Linux `tests/features_model.py`)**.
`origin/main` commit `cd24b20638` (`#4276`, `fix/r11-d12-clamped-floor`, editing `dhw_charges.py` / `dhw_planner.py` / `optimizer.py`) broke `tests/features_model.py` section `"The DHW planner prices the coil at the published plan's wood (R11-NIGHTLY-COLD-RANK P1)"` on Linux (`max |priced - published coil read| 1.1728 K over 96 steps; max |credited - applied| 0.009930 kW over 96 steps (96 coil calls); P=_co_optimize B=_co_optimize Q=_co_optimize (4 builds, 10 walks)`), while macOS still passes `ALL 185 FEATURE CHECKS`. Subsequent light PRs (`#4284`, `#4285`) masked it from `inherited_red.py`.

## Exact Git Setup
1. Fetch `origin/main` (`a4dd3e429c2ba41c8ae7ddbedee0f5fda6f4f7c9`) and `cd24b20638` cleanly (`--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main cd24b20638
   ```
2. Work from a detached worktree at `origin/main` (`a4dd3e429c2ba41c8ae7ddbedee0f5fda6f4f7c9` or latest `origin/main`).

## Investigation & Minimal Production Fix
1. Reproduce on Linux:
   ```bash
   PYTHONPATH=tests/hastub python3 tests/features_model.py
   ```
   Confirm the exact `R11-NIGHTLY-COLD-RANK P1` coil-wood mismatch (`1.1728 K` / `0.009930 kW`).
2. Compare/bisect `cd24b20638^1` (`5d7d53fc11`) vs `cd24b20638` (`#4276`) — inspect `git show cd24b20638 -- custom_components/` — to pinpoint what in `dhw_charges.run_levels` / `dhw_planner.py` / `optimizer.py` (or Linux BLAS tie-break) broke the pairing between the DHW planner's priced coil wood and the published plan's coil read.
3. Implement the minimal, architecturally sound production fix (following `dev/governance/roles/fixer.md`):
   - Include a failing test / regression check first, mutation proof (`tools/audit/seat/mutant_run.py --diff origin/main...HEAD`), and a null control.
   - Avoid raising `tests/structure_budgets.json` budgets if possible (if `module_excess_loc` / `class_excess_loc` can stay flat or drop, do so).
   - If `#4276` cannot be fixed forward cleanly within scope, stop and clearly document the evidence and recommendation to revert `#4276` first on `refs/heads/handoff-body/r11-hotfix-cold-rank-wood-coil`.

## Targeted Fast Verification ONLY
Run ONLY targeted fast checks (EXPLICITLY FORBIDDEN: full `tests/run.sh`, `tests/stress.py`, unscoped `prepr.sh`):
```bash
PYTHONPATH=tests/hastub python3 tests/features_model.py
PYTHONPATH=tests/hastub python3 tests/features_plan.py
GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py
python3 tests/structure.py
python3 tools/audit/seat/mutant_run.py --diff origin/main...HEAD --cmd "PYTHONPATH=tests/hastub python3 tests/features_model.py"
```
(If `golden.py` shows genuine scenario drift on Linux, leave `tests/golden/claimed_drift.txt` byte-identical to `origin/main` unless a claim is genuinely needed under `# claims-for: 10.4.6`.)

Write PR body `/tmp/body-cold-rank-wood-coil.md` conforming to `.github/PULL_REQUEST_TEMPLATE.md` (`## Head`, `## Mutation proof`, `## Null control`, `## Figures`, `## Red checks`, `## Forward-carry`, `## Friction`, `## Contribution licence`, plus root-cause notes per `dev/governance/rules/defect-root-cause.md`), and verify:
```bash
PYTHONPATH=tests/hastub:tests:custom_components PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-cold-rank-wood-coil.md
```

## Push Return Refs
1. Push the fixed commit to:
   `git push origin HEAD:refs/heads/handoff/r11-hotfix-cold-rank-wood-coil`
2. Push the PR body via `body_push.sh`:
   `bash tools/pr/body_push.sh r11-hotfix-cold-rank-wood-coil /tmp/body-cold-rank-wood-coil.md`
   (which lands on `refs/heads/handoff-body/r11-hotfix-cold-rank-wood-coil`).
