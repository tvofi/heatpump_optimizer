# Fixer Assignment: PR #4298 (`R11-OWNER-SCENARIO-SAVINGS`) Repair

Branch: `fix/r11-owner-scenario-savings` (PR `#4298`, currently at `2cd1d7868d14daa2092847b1e0ebcaaf4226c976`, `CONFLICTING`/`DIRTY`).
Role contract: Read `dev/governance/roles/fixer.md` and `CLAUDE.md` before editing. You are in the **cloud** — NEVER run unscoped `tests/run.sh`, full `tests/replay.py`, or `tests/optimality.py`; NEVER push directly to a PR, only push `handoff/r11-owner-scenario-savings` via `bus.sh` and report exact head SHA and test results.

## Failures to Repair on PR #4298
1. **Merge `origin/main` cleanly**: PR `#4298` is `DIRTY`/`CONFLICTING` behind `origin/main` (now past `v10.4.10` / `#4303`). Merge `origin/main` into `fix/r11-owner-scenario-savings` (`claimnotes` driver + resolve conflicts cleanly preserving both parents' tests/budgets/clauses, never taking a side over real clauses). Notice many `tests / fast (1/4)` entity failures at `18:00Z` (`lines: tests/features.py ...`, `span`, `_PaCoord`, `_DsArb`) were against stale `main` and/or moved spans — ensure all new spans live in seam scripts (e.g. `tests/features_plan.py` / `features_model.py` / `features_cycle.py`), never adding lines to frozen `tests/features.py`!
2. **Fix `a16:debug_inline` and `a16:debug_capped` failures (`fast 3/4`)**:
   - Observed in CI job `151865843127`:
     - `FAIL a16:debug_inline [the download 13327B against the 100B cap; 1 row(s) inline]`
     - `FAIL a16:debug_capped [bundle 269020B against the 100B cap; the download 1294B]`
     - `FAIL a16:debug_capped [bundle 269020B against the 40000B cap; the download 1271B]`
   - Inspect why savings backfill / counterfactual bundle diagnostics (`diagnostics.py` / ledger download) exceeded the diagnostics inline/cap byte caps added in this PR and fix cleanly without breaking bundle cap guarantees.
3. **Repair closures (`--single` / `--apply-inert`) & mutation survivors**:
   - Check `python3 tools/pr/ci_predict.py --base origin/main` for any `UNDER-SCOPED` or `unpinned` sites (including the sites flagged by `mutation-autofix` at `21:56Z`), fix/pin any new killable mutants via `python3 tests/mutation_table.py --pin-killed --ref $(git merge-base origin/main HEAD)` or genuine tests.
4. **Scoped Gate Verification**:
   - Run targeted tests first (`tests/case_select.py` / `tests/features_cycle.py` / `tests/diagnostics` / `tests/entities.py` / `tests/structure.py` / `tests/coverage_ratchet.py`), then `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`, plus `tools/audit/prepr.sh` scoped.
   - Push to `refs/heads/handoff/r11-owner-scenario-savings` and report the new head SHA, resolved conflicts, fixed `a16` tests, and pinned mutants.
