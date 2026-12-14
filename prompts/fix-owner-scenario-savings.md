## HPO Cloud Seat Dispatch (fixer / r11-owner-scenario-savings)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Target base/head SHA: `6c144025f8a133b7da92805306946a22d2fdd83a`
- Expected return ref(s): `refs/heads/handoff/r11-owner-scenario-savings`, `refs/heads/handoff-body/r11-owner-scenario-savings`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Fixer Dispatch: `R11-OWNER-SCENARIO-SAVINGS` (`r11-owner-scenario-savings`)

**SIZE L (Design Approved).** Predecessor `R11-AI-SETUP-ASSISTANT` (`#4271`) has merged on `origin/main` (`6c144025f8a133b7da92805306946a22d2fdd83a`).

## Exact Git & Environment Setup
1. Fetch cleanly (`--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main \
     refs/heads/handoff/audit-r11-roster:refs/remotes/origin/handoff/audit-r11-roster \
     refs/heads/design/r11-owner-scenario-savings:refs/remotes/origin/design/r11-owner-scenario-savings \
     refs/heads/design-verdict/r11-owner-scenario-savings:refs/remotes/origin/design-verdict/r11-owner-scenario-savings
   ```
2. Check out a detached worktree at `origin/main` (`6c144025f8a133b7da92805306946a22d2fdd83a` or latest `origin/main`).
3. Ensure kernels/dependencies (`bash tools/audit/seat/cloud-setup.sh --kernels`).
4. Read in full:
   - `dev/governance/roles/fixer.md`
   - `origin/design/r11-owner-scenario-savings:design.md` (`5823e8b7472f7679bda4811ed6c82b8a9ded0d74`)
   - `origin/design-verdict/r11-owner-scenario-savings:verdict.md` (`1bd8643ade`)
   - Roster entry `R11-OWNER-SCENARIO-SAVINGS` in `origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json`.

## Scope, Owner Rulings & Carries
- Re-validate `config_flow.py` `_SAVES` / `_OPTION_PAGES` anchors against merged `#4271` on `origin/main` (`6c144025f8a1`).
- Implement approved Round-4 design `5823e8b747` in full:
  - Owner rulings (`2026-12-13T23:59Z`): `D1 = backfill` (analytical `flat`/`scaled` + bounded single-flight hourly HA LTS `recorder.statistics.statistics_during_period` backfill via `scenario_offer.py` + double-count guard `scenario_live_start` / `scenario_backfill_basis` in numeric `ledger/months/*/meta/*`), and `D2 = extrapolated` (`0.5 <= scenario_coverage < 1.0` -> `1.0 / scenario_coverage` with `scenario_estimated = True`; `< 0.5` -> monetary figures `None`, `scenario_estimated = False`).
  - Folded carries `N10`–`N16` (including `"scenario_offer"` in `store.DOMAINS` + `tests/finite_boundary.py` across Arms 2, 4, 5, 6; `try ... except Exception` around `async_get_integration(hass, "nuclear_whatif")`; HA `2025.6.0` `tests/ha_contract.py` / `tests/hastub/`).
  - Neutrality (binding): `ha-nuclear-whatif` / `nuclear_whatif` only in approved places (`manifest.json` `after_dependencies`, detection/filtering, URLs, neutral example-source prose); zero `"what-if"`/`"whatif"`/`"simulate"` in keys/symbols/CSS/localStorage.
  - All 6 shipped languages (`strings.json`, `translations/{en,sv,fi,de,da,nb}.json`) + `www/heatpump-optimizer-card.js` `STRINGS` + docs updates & census parity.
  - Null control: with `scenario_savings_enabled` off, tab, store, diagnostics, and goldens are byte-identical (`golden.py`, `claimed_drift.txt` / `card_claimed_drift.txt` untouched if claiming nothing).

## Verification & PR Body (`fixer.md` steps 2–8)
1. Failing test first + synthetic fixture under `dev/audit/harnesses/`, D12 matrix coverage, byte-identical null control, and mutation proof (`tools/audit/seat/mutant_run.py --diff origin/main...HEAD ...`).
2. Run ONLY targeted checks (NEVER run unscoped `tests/run.sh`, `tests/stress.py`, or unscoped `prepr.sh`):
   - `python3 tests/structure.py` (classify any new module in `tests/entities.py` / `tests/closures.json` if needed — note Darwin/Linux closure rule in `gate-scoping.md`), `tools/audit/archscore/` before & after, `python3 tests/doc_claims.py`, `PYTHONPATH=tests/hastub python3 tests/ha_contract.py`, `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`, `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`, `PYTHONPATH=tests/hastub python3 tests/features.py` (or targeted feature files), `node tests/card.mjs`, `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`, and `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main`.
3. Write PR body `/tmp/body-owner-scenario-savings.md` conforming to `.github/PULL_REQUEST_TEMPLATE.md` (no local host paths), and verify:
   ```bash
   PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-owner-scenario-savings.md
   ```

## Push Return Refs
1. `git push origin HEAD:refs/heads/handoff/r11-owner-scenario-savings`
2. `bash tools/pr/body_push.sh r11-owner-scenario-savings /tmp/body-owner-scenario-savings.md` (`refs/heads/handoff-body/r11-owner-scenario-savings`).
