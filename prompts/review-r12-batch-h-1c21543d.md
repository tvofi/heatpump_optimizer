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
HPO_SEAT_KEY: role=fixer group=review-r12-batch-h-1c21543d model=pro
- Role/Topic: `fixer` / `review-r12-batch-h-1c21543d`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `1c21543da089367908a80481dff3c2f19186067a`
- Expected return ref(s): `refs/heads/handoff/review-r12-batch-h-1c21543d`, `refs/heads/handoff-body/review-r12-batch-h-1c21543d`

---

# Delta Review: Batch H (`1c21543da089367908a80481dff3c2f19186067a`)

Role: adversarial `fix-review` (`dev/governance/roles/fix-review.md`).
Target ref: `refs/heads/handoff-wip/r12-batch-h-v1131`
Head SHA: `1c21543da089367908a80481dff3c2f19186067a`
Base (`origin/main`): `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`)
Verdict return ref: `refs/heads/probe/pre-batch-h-1c21543d-local` (push an orphan commit containing `verdict.md`).

Check out a detached FULL checkout (`--no-tags`, never shallow) at exact head SHA `1c21543da089367908a80481dff3c2f19186067a`.

All 9 underlying members already carry merge verdicts (`r12-simplify-p05` `bee65f63`, `r12-simplify-p12` `6a2c63ed`, `r12-simplify-p16` `8d5cf276`, `r12-simplify-p17` `b65df290`, `r12-class-close-product-p4` `db4ead97`, `r12-learned-edits-p1` `05f751bb`, `r12-simplify-p03` `fe7e676c`, `r12-simplify-p04` `90ed9826`, `r12-owner-emitter-conductance-p1` `66f336f9`).

Confirm `b87e6089`/`a0da6e41`/`b65df290` sit under reviewed `r12-simplify-p17` (`probe/pre-simplify-p17-b65df290-local` `aa4a70ac36`), and `464f8e09`..`90ed9826` sit under reviewed `r12-simplify-p04` (`probe/pre-simplify-p04-90ed9826-local` `fff0da0e2d`).

Review the 11 unreviewed join/repair commits reported by `batch_build.py check`:
1. `c2027047e7e5`, `f651ce0a97d8`, `01e57203462c`: `tests/golden/card_claimed_drift.txt` (`claims-for: 11.3.1`, `# R12-OUTSIDE-REPORT-LEARN-WHY`, 49 active `R12-SIMPLIFY-P17` claims).
2. `982f06e64c5a`, `9a1060c710e9`, `0ebac0e0c03f`: `strings.json`, 6 `translations/*.json`, `tests/features_frozen_budgets.json`, `tests/features_model.py`.
3. `288372e6d031`, `471498b2c0c0`, `1c21543da089`: `custom_components/heatpump_optimizer/duty_switch.py` (including `_fallback_charge` extraction), `tests/features_actuation.py`, `tests/structure_budgets.json` (verify zero budget raises vs `origin/main` and run an independent mutant kill on `_fallback_charge`).
4. `f28f8717cbcd`: `custom_components/heatpump_optimizer/coordinator.py` (kept `_store_admitted`), `tests/features_frozen_budgets.json`, `tests/seam_map.json`.
5. `7d62c0450f08`: `custom_components/heatpump_optimizer/coordinator.py` (line 976 `admitted(...)` conflict resolution + outside-conflict edit), `tests/entities.py`.

Required verification on Linux:
- `git merge-tree --write-tree origin/main HEAD` (must be clean)
- `python3 tests/structure.py`
- `python3 tests/mutation_table.py --base d8f38327b87267b91f14ac81d5583ce166e986e0 --max 0`
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`
- `PYTHONPATH=tests/hastub python3 tests/entities.py`
- `node tests/card.mjs` and `node tests/card_drift.mjs` (verify the 49 `card_claimed_drift.txt` claims match Linux card output)
- Confirm zero diff vs `origin/main` on `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/claimed_drift.txt`.

Output requirements:
- Line 1 of `verdict.md` must be exact:
  `Fix review: merge 1c21543da089367908a80481dff3c2f19186067a`
  or:
  `Fix review: blocked 1c21543da089367908a80481dff3c2f19186067a <reason>`
- Never emit any absolute home directory path or local username in `verdict.md` or commit messages.
- Run `ref_privacy.py` before pushing to `refs/heads/probe/pre-batch-h-1c21543d-local`.
