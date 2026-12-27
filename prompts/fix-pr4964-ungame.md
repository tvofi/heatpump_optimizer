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
HPO_SEAT_KEY: role=fixer group=r12-pr4964-r2 model=pro
- Role/Topic: `fixer` / `r12-pr4964-r2`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4964`
- Target base/head SHA: `d0eadbba678e`
- Expected return ref(s): `refs/heads/handoff/r12-pr4964-r2`, `refs/heads/handoff-body/r12-pr4964-r2`

---

Fix the metric-gamed blocker flagged by origin/probe/rev-4964-d3d65d48:verdict.md on PR #4964 (Batch L, head d0eadbba678e): undo the AST-identical import packing / newline folding from commit 65915c84f67f across config_flow.py, const.py, entry_config.py, optimizer.py, pay the genuine +4 module_excess_loc cleanly through real code simplification (never formatting/packing), keep all 659/659 guard_pins and structure.py passing with zero budget raises, and push handoff/r12-pr4964-r2 and handoff-body/r12-pr4964-r2.
