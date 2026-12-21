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
HPO_SEAT_KEY: role=fixer group=fix/r12-seam-card-data model=pro
- Role/Topic: `fixer` / `fix/r12-seam-card-data`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/fix/r12-seam-card-data`, `refs/heads/handoff-body/fix/r12-seam-card-data`

---

Resolve merge conflict with `origin/main` (`954510d617df987f472eaa025d18f43b611bc9a9`, after PR #4806 merged) on PR #4805 (`fix/r12-seam-card-data`, head `c665e02aafdf2dd536d6f431110dd89b40d3f809`).

Exact conflict reported by `git merge-tree --write-tree origin/main origin/fix/r12-seam-card-data`:
- `tests/card.mjs` (content conflict only; `heatpump-optimizer-card.js` and `tests/card_drift.mjs` auto-merged cleanly!)

Tasks:
- Start from `origin/fix/r12-seam-card-data` (`c665e02aafdf2dd536d6f431110dd89b40d3f809`).
- `git merge origin/main` (never rebase!), union both sides' changes in `tests/card.mjs`, verify `node tests/card.mjs` passes (and verify `node tests/card_drift.mjs origin/main` if any claims moved), and verify no regressions against `#4805`'s findings.
- Push updated branch to `refs/heads/handoff/r12-seam-card-data-m1` and updated `BODY.md` (with new `## Head`) to `refs/heads/handoff-body/r12-seam-card-data-m1`.
