## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r11-owner-scenario-savings-4298-repair model=pro
- Role/Topic: `fixer` / `r11-owner-scenario-savings-4298-repair`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r11-owner-scenario-savings-4298-repair`, `refs/heads/handoff-body/r11-owner-scenario-savings-4298-repair`

---

Repair **PR #4298 (`R11-OWNER-SCENARIO-SAVINGS`, head `2cd1d7868d`)** on `tvofi/heatpump_optimizer`.

## Context & Constraints
- Work in an isolated clone/worktree on the Cloud VM. Respect all DX0 owner-only isolation boundaries and never push directly to `main`.
- **DO NOT** run full `tests/run.sh`, full `tests/replay.py`, or full `tests/optimality.py`. Use targeted checks and `GATE_SCOPE=auto` / scoped `prepr.sh` only (`cloud-2` is 2 vCPU / 8 GB RAM).
- Read `dev/governance/roles/fixer.md` and `CLAUDE.md` policy constraints (especially `gate-scoping.md`, `claim-files.md`, `ratchet-budgets.md`, and `tests/README.md`).

## Known State on `2cd1d7868d`
1. PR #4298 is `CONFLICTING` against `origin/main` (which now includes `#4154`, `#4291`, `#4293`).
2. Run `49347567360` had failures on:
   - `tests / fast (3.14, 1/4)` (`job 151865843307`)
   - `tests / fast (3.14, 3/4)` (`job 151865843127`)
   - `tests / nightly-ha (floor)` (`job 151865843016`) and `tests / nightly-ha (stable)` (`job 151865843171`)
   - `tests / closures` (`job 151865843188`) and `tests / closures-autofix` (`job 151906338537`)
   - `tests / coverage-ratchet` (`job 151928487150`)
   - `tests / mutation` (`job 151861982361`) and `tests / mutation-pins` still running/finishing (check `gh run view 49347567360 --repo tvofi/heatpump_optimizer --json status,jobs` once finished or read completed job logs).
3. Files touched include `scenario_offer.py`, `scenario_savings.py`, `config_flow.py`, `coordinator.py`, `const.py`, `entry_config.py`, `ledger.py`, `manifest.json`, `payload.py`, `repairs.py`, `sensor.py`, `store.py`, `strings.json`, `translations/*.json`, `www/heatpump-optimizer-card.js`, `dev/audit/harnesses/r11_owner_scenario_savings.py`, `docs/*.md`, `tests/card.mjs`, `tests/closures.json`, `tests/config_flow_steps.py`, `tests/entities.py`, `tests/features.py`, `tests/finite_boundary.py`, `tests/golden/claimed_drift.txt`, `tests/golden/config_flow.json`, `tests/ha_contract.py`, `tests/ha_floor_names.json`, `tests/hastub/**`, `tests/mutation_ledger/killed_by/**`, and `tests/structure_budgets.json`.

## Step-by-Step Instructions
1. Inspect completed failing logs of run `49347567360` (`gh run view 49347567360 --repo tvofi/heatpump_optimizer --job <id> --log-failed`) for `151865843307` (`fast 1/4`), `151865843127` (`fast 3/4`), `151865843016` (`nightly-ha floor`), `151865843171` (`nightly-ha stable`), `151861982361` (`mutation`), `151865843188` (`closures`), `151928487150` (`coverage-ratchet`). Also read `gh pr view 4298 --repo tvofi/heatpump_optimizer --json body --jq .body`.
2. Fetch `origin/main` and `origin refs/pull/4298/head`, check out `2cd1d7868d`, and run `git merge origin/main`. Resolve all merge conflicts cleanly (preserving both `origin/main` additions from `#4154`/`#4293` and `#4298`'s scenario savings changes; check `tests/golden/claimed_drift.txt` carefully per `claim-files.md` — never place a fixture in both claimed and may-drift).
3. Fix every failing check:
   - Fix all `fast (1/4)` & `fast (3/4)` test/grader failures (e.g. `tests/entities.py`, `tests/features.py`, `tests/doc_claims.py`, `tests/config_flow_steps.py`, `tests/ha_contract.py`, `tests/ha_floor_names.json`, `tests/finite_boundary.py`, `tests/golden/config_flow.json`, `tests/structure.py`).
   - Check why `nightly-ha (floor)` & `nightly-ha (stable)` failed (usually `tests/ha_floor_names.json` or `tests/ha_contract.py` or `tests/hastub/` mismatch with real HA) and fix it.
   - Check `tests/closures.py` & `tests/coverage_ratchet.py` & `tests/mutation_table.py` over the changed files (`python3 tools/audit/archscore/...` diff check, `tests/structure.py`, `tests/doc_claims.py` as needed).
   - Ensure neutrality constraint from the `R11-OWNER-SCENARIO-SAVINGS` brief is preserved (`ha-nuclear-whatif` is treated strictly neutrally).
4. Run scoped verification (`GATE_SCOPE=auto bash tools/pr/prepr.sh ...` — check exact flags in `tools/pr/prepr.sh --help`) after your final edit and verify all scoped checks pass cleanly without regressions or unapproved budget raises.
5. Commit your fixes and push:
   - Code branch -> `origin refs/heads/handoff/r11-owner-scenario-savings-4298-repair`
   - Updated PR body (preserving all required template headings `## Summary`, `## Head`, `## Architecture score`, `## Mutation proof`, `## Null control`, `## Figures`, `## Unpinned sites`, `## Red checks`, `## Forward-carry`, `## Friction`, `## Contribution licence`, updating `## Head` to your pushed commit SHA and recording every red/verified check accurately) -> `origin refs/heads/handoff-body/r11-owner-scenario-savings-4298-repair`.
6. Report back via queue status `done` with pushed commit SHAs and exact observed check results.
