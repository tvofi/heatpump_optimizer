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
HPO_SEAT_KEY: role=fixer group=r12-prop-p849-oversized-closure-hint model=pro
- Role/Topic: `fixer` / `r12-prop-p849-oversized-closure-hint`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-prop-p849-oversized-closure-hint`, `refs/heads/handoff-body/r12-prop-p849-oversized-closure-hint`

---

# Fixer Task: R12-PROP-OVERSIZED-CLOSURE-HINT (P849 — Round-end ACCEPT proposal)

Base: `origin/main` (`5058e9d1086f`).
Read `refs/heads/handoff/r12-owner-proposal-triage:dev/programme/triage/r12-roundend.md` section `## P849`.
Task (size S):
- When a closure-refusal / `ci_predict` / `prepr.sh` message advises running `tests/derive_closures.sh --single <script>`, check whether the script recorded duration in `tests/closures.json` (or `gate_lock.py` recorded timings) exceeds `gate_lock.LEASE_SECONDS` (`1800s`, e.g., `tests/entities.py` at `4064.8s`).
- If it exceeds `LEASE_SECONDS`, direct the seat to wait for CI `closures-autofix` instead of running `--single` locally (eliminating wasted 30m lease-timeout runs).
- Add failing-first self-test + null control (a fast script `< LEASE_SECONDS` still gets the `--single` hint).
- Run the touched `--self-test`, `tests/structure.py`, `tools/audit/seat/ref_privacy.py --check`, and `tests/mutation_table.py --scope changed --max 0`.
- Push to `refs/heads/handoff/r12-prop-p849-oversized-closure-hint` + body to `refs/heads/handoff-body/r12-prop-p849-oversized-closure-hint`.
