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
HPO_SEAT_KEY: role=fixer group=r12-scopes-resplit-r2 model=flash
- Role/Topic: `fixer` / `r12-scopes-resplit-r2`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4803`
- Target base/head SHA: `8c3f66df9c18`
- Expected return ref(s): `refs/heads/handoff/r12-scopes-resplit-r2`, `refs/heads/handoff-body/r12-scopes-resplit-r2`

---

Repair PR #4803 (branch fix/r12-scopes-resplit, head 8c3f66df9c18) per origin/probe/rev-4803-7d7a98fb:VERDICT.md.
Check out origin/fix/r12-scopes-resplit, merge origin/main (8178ae9f363ace2c6a66a59ee2322d0c08012cb7), read `git show origin/probe/rev-4803-7d7a98fb:VERDICT.md`, and re-split D5-s9 (currently 4602 units > max_units 4500 on 8178ae9f363a) so every scope shard is <= max_units.
Push updated branch to refs/heads/handoff/r12-scopes-resplit-r2 and body to refs/heads/handoff-body/r12-scopes-resplit-r2.
