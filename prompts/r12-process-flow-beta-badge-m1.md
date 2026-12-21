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
HPO_SEAT_KEY: role=fixer group=fix/r12-process-flow-beta-badge model=pro
- Role/Topic: `fixer` / `fix/r12-process-flow-beta-badge`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/fix/r12-process-flow-beta-badge`, `refs/heads/handoff-body/fix/r12-process-flow-beta-badge`

---

Resolve merge conflict with `origin/main` (`954510d617df987f472eaa025d18f43b611bc9a9`, after PR #4806 merged) on PR #4799 (`fix/r12-process-flow-beta-badge`, head `791146bd7b0adbb04f240f85c8180b16cb113061`).

Exact conflicts reported by `git merge-tree --write-tree origin/main origin/fix/r12-process-flow-beta-badge`:
- `tests/card_drift.mjs` (content conflict; both sides raised `maxBuffer` — keep clean unified form)
- `tests/golden/card_claimed_drift.txt` (`claimnotes` conflict: both `#4806` and `#4799` rewrote the same 49 scenario claim lines; per `claim-files.md`, keep the claims that describe THIS branch's diff relative to `origin/main` so `node tests/card_drift.mjs origin/main` reports every moved state claimed and zero stale claims!).

Tasks:
- Start from `origin/fix/r12-process-flow-beta-badge` (`791146bd7b0adbb04f240f85c8180b16cb113061`).
- `git merge origin/main` (never rebase!), resolve `tests/card_drift.mjs` and `tests/golden/card_claimed_drift.txt`, verify `node tests/card.mjs` and `node tests/card_drift.mjs origin/main` exit 0.
- Push updated branch to `refs/heads/handoff/r12-process-flow-beta-badge-m1` and updated `BODY.md` (with new `## Head`) to `refs/heads/handoff-body/r12-process-flow-beta-badge-m1`.
