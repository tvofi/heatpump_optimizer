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
HPO_SEAT_KEY: role=fixer group=prepr-r12-instr-owed-lines-r2 model=flash_lite
- Role/Topic: `fixer` / `prepr-r12-instr-owed-lines-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/prepr-r12-instr-owed-lines-r2`, `refs/heads/handoff-body/prepr-r12-instr-owed-lines-r2`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=prepr-r12-instr-owed-lines-r2 model=flash_lite
- Role/Topic: `fixer` / `prepr-r12-instr-owed-lines-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/prepr-r12-instr-owed-lines-r2`, `refs/heads/handoff-body/prepr-r12-instr-owed-lines-r2`

---

# Cloud prepr receipt: `prepr-r12-instr-owed-lines-r2` (`39b8771e5e2cf98a2ccb25b08879fbed1db0f8be`)

Run `tools/pr/prepr.sh` synchronously on exact handoff commit `39b8771e5e2cf98a2ccb25b08879fbed1db0f8be` (`origin/refs/heads/handoff/r12-instr-owed-lines-r2`) with PR body `ae6e8426a2c6e823174663f678ecae8f3641dc01:BODY.md` (`origin/refs/heads/handoff-body/r12-instr-owed-lines-r2`), so `refs/prepr-receipts/39b8771e5e2cf98a2ccb25b08879fbed1db0f8be*` is pushed to `origin`.

## Steps
1. Fetch ONLY target refs (`--no-tags`):
   `git fetch origin --no-tags refs/heads/handoff/r12-instr-owed-lines-r2 refs/heads/handoff-body/r12-instr-owed-lines-r2`
2. Create a clean detached worktree at exact commit `39b8771e5e2cf98a2ccb25b08879fbed1db0f8be`.
3. Extract `ae6e8426a2c6e823174663f678ecae8f3641dc01:BODY.md` (or the sole markdown body file in `ae6e8426a2c6e823174663f678ecae8f3641dc01` if path differs) to a private scratch file outside the repo worktree.
4. Run synchronously: `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>`
5. Verify `git ls-remote origin "refs/prepr-receipts/39b8771e5e2cf98a2ccb25b08879fbed1db0f8be*"`. If written only locally, push the exact matched receipt ref to `origin`.
6. Commit `RECEIPT.md` (carrying exact `rc=`, PRE-PR summary line, receipt ref name, AND verbatim `REFUSE`/`FAIL` lines if `rc != 0`) to `refs/heads/handoff/prepr-r12-instr-owed-lines-r2` and `refs/heads/handoff-body/prepr-r12-instr-owed-lines-r2`.
