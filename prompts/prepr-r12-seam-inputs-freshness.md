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
HPO_SEAT_KEY: role=fixer group=prepr-r12-seam-inputs-freshness model=flash
- Role/Topic: `fixer` / `prepr-r12-seam-inputs-freshness`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `691d0a8b3f907440b990d7d393ad0e6e7390b73d`
- Expected return ref(s): `refs/heads/handoff/prepr-r12-seam-inputs-freshness`, `refs/heads/handoff-body/prepr-r12-seam-inputs-freshness`

---

# Cloud prepr receipt: `r12-seam-inputs-freshness` (`691d0a8b3f`)

Run `tools/pr/prepr.sh` on the handoff commit `691d0a8b3f907440b990d7d393ad0e6e7390b73d` (`origin/handoff/r12-seam-inputs-freshness`) with body `28f6369964408bdb9b69d4ada203f512f2946dfe:BODY.md` (`origin/handoff-body/r12-seam-inputs-freshness`).

## Steps
1. Create a clean detached worktree at `691d0a8b3f907440b990d7d393ad0e6e7390b73d` (do NOT run against `origin/main`!).
2. Extract `BODY.md` from `origin/handoff-body/r12-seam-inputs-freshness` (`28f6369964408bdb9b69d4ada203f512f2946dfe:BODY.md`) to a private scratch path outside the repo worktree.
3. Run `bash tools/pr/prepr.sh <body-file>` with `PREPR_SKIP_CLOSURES=1` (or full if fast), ensuring any generated `refs/prepr-receipts/691d0a8b3f907440b990d7d393ad0e6e7390b73d*` receipt ref is pushed to `origin` before cleaning up the worktree.
4. Report exact `PRE-PR:` summary line (`rc=...`), receipt ref pushed, and any failure lines verbatim.

Do NOT use any host-absolute paths in pushed refs or reports. Do NOT modify production code.
