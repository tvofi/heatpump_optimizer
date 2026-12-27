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
HPO_SEAT_KEY: role=fixer group=r12-seam-actuation-feedback-p2 model=pro
- Role/Topic: `fixer` / `r12-seam-actuation-feedback-p2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-actuation-feedback-p2`, `refs/heads/handoff-body/r12-seam-actuation-feedback-p2`

---

# Cloud Adversarial Fix Reviewer: R12-SEAM-actuation-feedback-P2

You are an independent adversarial fix reviewer under `dev/governance/roles/fix-review.md` and `CLAUDE.md`.

## Target
- Handoff ref: `refs/heads/handoff/r12-seam-actuation-feedback-p2` (`1397b4ebcb`)
- Body ref: `refs/heads/handoff-body/r12-seam-actuation-feedback-p2`
- Design / verdict ref: `origin/design/r12-seam-actuation-feedback-p2` (check design review approval)

## Review Steps
1. Checkout detached at `1397b4ebcb` (verify full 40-hex SHA).
2. Read the diff vs its merge-base, verify every requirement of `R12-SEAM-actuation-feedback-P2`, check for forbidden files (`VERSION`, `manifest.json`, `RELEASE_NOTES.md`, unapproved `*_budgets.json` raises), and verify `pump_arbiter.py` / actuation feedback invariants & null controls.
3. Run mutation probes (`mutant_run.py` on changed production lines) and targeted test suites (`tests/features_cycle.py`, `tests/features_surface.py`, `tests/features_model.py`, `tests/structure.py`, `tests/features_freeze.py --check`, `ref_privacy.py`, `tmp_paths.py`).
4. Push your verdict (`Fix review: merge <sha40>` or `Fix review: revise <sha40>` with exact blockers) to `refs/heads/probe/pre-actuation-p2-1397b4eb-cloud` using `ref_privacy.py` first. Plain English only.
