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
HPO_SEAT_KEY: role=fixer group=r12-pr4965-r2 model=pro
- Role/Topic: `fixer` / `r12-pr4965-r2`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4965`
- Target base/head SHA: `40e45671a7a3`
- Expected return ref(s): `refs/heads/handoff/r12-pr4965-r2`, `refs/heads/handoff-body/r12-pr4965-r2`

---

Fix the 3 class-open blockers flagged by origin/probe/rev-4965-07fabdfe:verdict.md on PR #4965 (Docs Batch 8, head 40e45671a7a3) in docs/configuration.md: (1) line 473 remove false "Priced the same way" for max_temperature (undershoot pays 10*u**2+L1, overshoot 5*o**2); (2) line 274 remove "20 or more" for comfort_weight (max is 20); (3) line 1406 change "0.17 for a 4-5 kW" to "0.16" (limit is 1/6=0.1667, 0.17 refused). Also verify doc_claims.py, entities.py, structure.py, and push handoff/r12-pr4965-r2 and handoff-body/r12-pr4965-r2.
