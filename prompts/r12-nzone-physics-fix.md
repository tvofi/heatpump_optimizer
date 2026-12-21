## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-nzone-physics model=pro
- Role/Topic: `fixer` / `r12-nzone-physics`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-nzone-physics`, `refs/heads/handoff-body/r12-nzone-physics`

---

Implement `R12-NZONE-PHYSICS` (Stage A critical path) per approved design on `refs/heads/design/r12-nzone-physics` (`bec77df6cb44`).
Design verdict: `Design review: approve bec77df6cb44` on `refs/heads/design-verdict/R12-NZONE-PHYSICS` (`f1b5c90205`).

Follow `dev/governance/roles/fixer.md` and the approved `design.md` exactly:
- Start from `origin/main`.
- Failing test first, mutation proof (`mutant_run.py`), null controls, `archscore` non-degradation, `tests/structure.py`, `ref_privacy.py`.
- Do NOT touch `VERSION`, `manifest.json`, or `RELEASE_NOTES.md`.
- Push code to `refs/heads/handoff/r12-nzone-physics` and PR body to `refs/heads/handoff-body/r12-nzone-physics`.
