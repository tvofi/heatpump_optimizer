## HPO Cloud Seat Dispatch: CI-RUNNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Run the requested verification suite/legs cleanly at the pinned head SHA and push `CI-RECEIPT.md` + `logs/` to `refs/heads/probe/ci-<pr>-<head8>`.

--- SEAT ---
HPO_SEAT_KEY: role=ci-runner group=r12-seam-entity-metadata model=flash
- Role/Topic: `ci-runner` / `r12-seam-entity-metadata`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#0`
- Target base/head SHA: `e844b1fd9dd53ed88d13459d0836dfd19eb892ce`
- Expected return ref(s): `refs/heads/probe/ci-0-e844b1fd`

---

# Cloud prepr receipt: `r12-seam-entity-metadata` (`e844b1fd9d`)

Run `tools/pr/prepr.sh` on the handoff commit `e844b1fd9dd53ed88d13459d0836dfd19eb892ce` (`origin/handoff/r12-seam-entity-metadata`) with body `efa4e37d9c0c71d88e1f5657eda2cc3f6914a97b:BODY.md` (`origin/handoff-body/r12-seam-entity-metadata`).

## Steps
1. Create a clean detached worktree at `e844b1fd9dd53ed88d13459d0836dfd19eb892ce` (do NOT run against `origin/main`!).
2. Extract `BODY.md` from `origin/handoff-body/r12-seam-entity-metadata` (`efa4e37d9c0c71d88e1f5657eda2cc3f6914a97b:BODY.md`) to a private scratch path outside the repo worktree.
3. Run `bash tools/pr/prepr.sh <body-file>` with `PREPR_SKIP_CLOSURES=1` (or full if fast), ensuring any generated `refs/prepr-receipts/e844b1fd9dd53ed88d13459d0836dfd19eb892ce*` receipt ref is pushed to `origin` before cleaning up the worktree.
4. Report exact `PRE-PR:` summary line (`rc=...`), receipt ref pushed, and any failure lines verbatim.

Do NOT use any host-absolute paths in pushed refs or reports. Do NOT modify production code.
