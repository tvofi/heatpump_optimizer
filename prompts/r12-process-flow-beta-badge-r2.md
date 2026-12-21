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
HPO_SEAT_KEY: role=fixer group=r12-process-flow-beta-badge-r2 model=flash
- Role/Topic: `fixer` / `r12-process-flow-beta-badge-r2`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4799`
- Target base/head SHA: `34bc45271145`
- Expected return ref(s): `refs/heads/handoff/r12-process-flow-beta-badge-r2`, `refs/heads/handoff-body/r12-process-flow-beta-badge-r2`

---

Repair PR #4799 (branch fix/r12-process-flow-beta-badge, head 34bc45271145).
CI failed on tests/card.mjs:
  FAIL process view control (4): the view CSS paints only --hpo tokens, its type, strokes, dashes and motion are the card's

Check out origin/fix/r12-process-flow-beta-badge, inspect the BETA badge CSS added to the card, and replace any non---hpo color/font/stroke/motion values with existing --hpo-* tokens so `node tests/card.mjs` passes completely.
Run `node tests/card.mjs` and verify 0 failures.
Push your fix to your return ref (refs/heads/handoff/r12-process-flow-beta-badge-r2).
