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
HPO_SEAT_KEY: role=fixer group=r12-prop-p852-unit-scale-barrier model=pro
- Role/Topic: `fixer` / `r12-prop-p852-unit-scale-barrier`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-prop-p852-unit-scale-barrier`, `refs/heads/handoff-body/r12-prop-p852-unit-scale-barrier`

---

# Fixer Task: R12-PROP-UNIT-SCALE-BARRIER (P852 — Round-end ACCEPT proposal)

Base: `origin/main` (`5058e9d1086f`).
Read `refs/heads/handoff/r12-owner-proposal-triage:dev/programme/triage/r12-roundend.md` section `## P852`.
Task (size S, required class barrier for `N-missing-unit-scale`):
- Implement the table-driven dynamic normaliser barrier for `N-missing-unit-scale` in `tests/features_inputs.py` (verifying every declared unit-bearing sensor/input normaliser scales units consistently, with <1s runtime overhead).
- Register the barrier in `dev/audit/config/bugclasses.json` if required by `fold_ledger.py check`.
- Demonstrate failing-first on a planted missing-unit-scale defect and passing with null control.
- Run `tests/features_inputs.py`, `tests/structure.py`, `tools/audit/fold_ledger.py check`, and `ref_privacy.py --check`.
- Push to `refs/heads/handoff/r12-prop-p852-unit-scale-barrier` + body to `refs/heads/handoff-body/r12-prop-p852-unit-scale-barrier`.
