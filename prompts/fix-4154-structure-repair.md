## HPO Cloud Seat Dispatch (fixer / r11-d12-tank-ambient-entity-4154-budgets)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Target PR: `#4154` (`fix/r11-d12-tank-ambient-entity`, `R11-D12-tank-ambient-entity`, unblocks `R11-DOCS-SCREENSHOTS`)
- Target head SHA: `39c67e1e2a2b6efbd84f1c26483f8fdc543d2148`
- Expected return ref(s):
  - `refs/heads/handoff/r11-d12-tank-ambient-entity-4154-budgets`
  - `refs/heads/handoff-body/r11-d12-tank-ambient-entity-4154-budgets`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

---

# Repair Task: Clear `budget-raise-gate` on PR `#4154` (`39c67e1e2a2b6efbd84f1c26483f8fdc543d2148`)

## Problem Observed
At head `39c67e1e2a2b6efbd84f1c26483f8fdc543d2148`, `budget-raise-gate / budget-raise-gate` (`151675969846`) FAILED because `LEDGER-MERGE` / `ci: merge main` left `tests/structure_budgets.json` with stale values from `a4dd3e429c` (`class_excess_loc=16607`, `module_excess_loc=21594`) higher than `origin/main` (`41015b806c`, where `class_excess_loc=16606`, `module_excess_loc=21579`):
- `class_excess_loc`: `16607` vs `16606` on `origin/main`
- `max_class_loc`: `7507` vs `7512` on `origin/main`
- `module_excess_loc`: `21594` vs `21579` on `origin/main`

## Exact Git & Repair Steps
1. Fetch cleanly (`--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main 39c67e1e2a2b6efbd84f1c26483f8fdc543d2148
   ```
2. Create a detached worktree at `39c67e1e2a2b6efbd84f1c26483f8fdc543d2148` (verify `git merge-tree --write-tree origin/main HEAD` exits 0; if not, merge `origin/main` cleanly).
3. Run `python3 tests/structure.py`:
   - If the actual measured values are `<= origin/main` (`class_excess_loc <= 16606`, `module_excess_loc <= 21579`, and no other metric raised over `origin/main`), re-record down cleanly (`python3 tests/structure.py --record`) and commit with the exact reason in the commit message (`re-record structure budgets down to origin/main 41015b806c; cleared stale LEDGER-MERGE values`).
   - If any metric genuinely exceeds `origin/main` (`class_excess_loc > 16606` or `module_excess_loc > 21579`), **pay it down in code cleanly** (`dev/governance/roles/fixer.md` + `CLAUDE.md` rule 2 — refactor/trim/share without degrading `tools/audit/archscore/score.py --diff origin/main`), NEVER raise a budget above `origin/main`.
4. Verify:
   - `git diff origin/main...HEAD -- tests/structure_budgets.json` shows NO key raised above `origin/main`.
   - `python3 tests/structure.py` PASSES (`rc=0`).
   - `python3 tools/audit/archscore/score.py --diff origin/main` shows `dS >= 0` (not worse).
   - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` PASSES (`rc=0`).
   - `python3 tests/comment_ratchet.py` PASSES (`rc=0`).
   - If any production code changed, run `PYTHONPATH=tests/hastub python3 tests/entities.py`, targeted `tests/features*.py` covering `tank_ambient` / `coordinator`, and `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main` (`--scripts` excluding `tests/optimality.py`).
   - Run `tools/audit/seat/ref_privacy.py` on your diff and body (`0` hits).
5. Preserve and update PR `#4154` body cleanly:
   - Fetch current `#4154` body via `gh pr view 4154 --json body --jq .body`, update `## Head` with your new commit SHA & verification summary (and `## Verification` / `## Architecture score` if code changed), keeping every required `.github/PULL_REQUEST_TEMPLATE.md` heading intact and verified against `tools/policy/agreement.mjs` / `policy_lint.mjs --pr-body` if available.
   - Commit the body file (`body.md`) to an orphan branch pushed to `refs/heads/handoff-body/r11-d12-tank-ambient-entity-4154-budgets`, and push the code commit to `refs/heads/handoff/r11-d12-tank-ambient-entity-4154-budgets`.
