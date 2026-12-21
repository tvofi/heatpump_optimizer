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
HPO_SEAT_KEY: role=fixer group=fix/r12-seam-inputs-guards model=pro
- Role/Topic: `fixer` / `fix/r12-seam-inputs-guards`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/fix/r12-seam-inputs-guards`, `refs/heads/handoff-body/fix/r12-seam-inputs-guards`

---

Round 2 fixer repair of PR #4811 (`fix/r12-seam-inputs-guards`, prior head `221809091e1037ea0ab4f58f7a372d3a6dd6fa21`).
Independent review (`refs/heads/probe/rev-4811-22180909:VERDICT.md`) found ONE single blocking finding (`mutation-vacuous`):

- In `tests/features.py:61620` (`"kw_overflow"`), the current input (`price = 1200.0`, `liters = 1e308`, 2h window) overflows `wood_sek` while keeping `kw` finite, so deleting `or not all(math.isfinite(v) for v in kw)` from `custom_components/heatpump_optimizer/wood_fuel.py:477` survived (`4503_sim_kw_half_dropped`).
- Fix: change `"kw_overflow"` to use a finite `wood_sek` and overflowing `kw` (e.g., `price = 1.0`, `liters = 1e307`, 1-second slot `stamps[1]` to `stamps[1] + 1s`) so dropping `or not all(math.isfinite(v) for v in kw)` fails `tests/features.py`.
- Re-verify the mutant is killed (plus keep `tests/features.py` within frozen budgets and note `governance / env-matrix` is unrelated `origin/main` `#4797` in `## Red checks`).
- Push updated branch to `refs/heads/handoff/r12-seam-inputs-guards-r2` and PR body to `refs/heads/handoff-body/r12-seam-inputs-guards-r2`.
