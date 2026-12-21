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
HPO_SEAT_KEY: role=fixer group=r11-hotfix-nightly-2survivors model=pro
- Role/Topic: `fixer` / `r11-hotfix-nightly-2survivors`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r11-hotfix-nightly-2survivors`, `refs/heads/handoff-body/r11-hotfix-nightly-2survivors`

---

# Surgical Fixer Task: Pin 2 `mutation-nightly` survivors on `origin/main`

You are a fixer seat (`dev/governance/roles/fixer.md`) on Antigravity Cloud (`cloud-1`).
Work in a fresh isolated worktree branched from `origin/main` (`7cb371d3e16b1708619134def3f7dd8a3f43db62`).

## Context
In the last `nightly.yml` `workflow_dispatch` (`50715060230`), `mutation-nightly` breached the 30.0% survival cap with 2 of 4 evaluated mutants surviving:
1. `custom_components/heatpump_optimizer/const.py:1630 CLAMP_DROP: capacity = max(float(volume_litres), 1e-6) * WATER_SPECIFIC_HEAT`
2. `custom_components/heatpump_optimizer/power_guard.py:50 CONST: MIN_EVENT_SPACING_S = 10.0`

## Goal
1. Inspect both sites at `origin/main` (`7cb371d3e16b` or newer):
   - First check if either site is already pinned in `tests/mutation_ledger/` or triaged in `tests/mutation_budgets.json`.
   - For each surviving site, add a minimal, targeted, honest test pinning the exact behaviour (NOT a re-implementation of the production formula; NOT weakening any guard or raising any budget!).
     - `const.py:1630 CLAMP_DROP`: test the `volume_litres <= 0` edge case so dropping `max(..., 1e-6)` fails (e.g. non-positive volume must yield positive capacity / not raise division-by-zero or produce negative thermal capacity, matching the enclosing helper contract).
     - `power_guard.py:50 CONST`: test the exact boundary around `MIN_EVENT_SPACING_S` (e.g. an event spaced just under 10.0 s vs just over 10.0 s) so mutating `10.0` fails.
   - Verify **if** either mutant is provably equivalent (cannot alter any reachable output), do NOT write a fake test — report the proof instead.
2. Verify both mutants are killed (`python3 tests/mutant_run.py` on those two sites or manual mutation+restore proof). Check `git status --porcelain` so no mutant edit is ever left behind.
3. Run fast targeted test scripts for the test files you edited, plus `python3 tests/closure.py no-copies`, `python3 tests/structure.py`, `python3 tests/env_drift.py --claims-only origin/main`, and `python3 tools/audit/archscore/score.py --diff origin/main`.
4. Do NOT touch `VERSION`, `manifest.json` version, `RELEASE_NOTES.md`, or `tests/structure_budgets.json`. Do NOT include agent attribution, `Co-Authored-By`, or local host paths.
5. Push your code branch to:
   `refs/heads/handoff/r11-hotfix-nightly-2survivors`
   and a valid PR body (following `.github/PULL_REQUEST_TEMPLATE.md`) to:
   `refs/heads/handoff-body/r11-hotfix-nightly-2survivors` (`BODY.md`).
