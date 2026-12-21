## HPO Cloud Seat Dispatch: DESIGN-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/design-review.md` (adversarial review at pinned `design/<group>` head; push orphan commit containing lowercase `verdict.md` to `refs/heads/design-verdict/<group>`).

--- SEAT ---
HPO_SEAT_KEY: role=design-reviewer group=R12-SEAM-solver-objective model=pro
- Role/Topic: `design-reviewer` / `R12-SEAM-solver-objective`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/design-verdict/R12-SEAM-solver-objective`

---

Independent design-review of R12-SEAM-solver-objective at origin/design/r12-seam-solver-objective (f8b185a6cd).
Follow dev/governance/roles/design-review.md and the group brief on origin/handoff/audit-r12-roster.
Push your verdict (verdict.md) to refs/heads/design-verdict/R12-SEAM-solver-objective.
