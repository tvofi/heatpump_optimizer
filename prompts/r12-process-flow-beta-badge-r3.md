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
HPO_SEAT_KEY: role=fixer group=r12-process-flow-beta-badge-r3 model=flash
- Role/Topic: `fixer` / `r12-process-flow-beta-badge-r3`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4799`
- Target base/head SHA: `95c609277fc6`
- Expected return ref(s): `refs/heads/handoff/r12-process-flow-beta-badge-r3`, `refs/heads/handoff-body/r12-process-flow-beta-badge-r3`

---

Repair PR #4799 (branch fix/r12-process-flow-beta-badge, head 95c609277fc6) per origin/probe/rev-4799-95c60927:VERDICT.md.
Check out origin/fix/r12-process-flow-beta-badge, read `git show origin/probe/rev-4799-95c60927:VERDICT.md`, and claim the 49 drifted card_drift states in `tests/golden/card_claimed_drift.txt` (with `claims-for:` equal to `VERSION` per claim-files.md) so `node tests/card_drift.mjs` and `node tests/card.mjs` both pass cleanly.
Push updated branch to refs/heads/handoff/r12-process-flow-beta-badge-r3 and body (answering tests/fast 4/4 and tests/nightly-status in ## Red checks) to refs/heads/handoff-body/r12-process-flow-beta-badge-r3.
