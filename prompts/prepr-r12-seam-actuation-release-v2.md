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
HPO_SEAT_KEY: role=fixer group=prepr-r12-seam-actuation-release-v2 model=flash_lite
- Role/Topic: `fixer` / `prepr-r12-seam-actuation-release-v2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/prepr-r12-seam-actuation-release-v2`, `refs/heads/handoff-body/prepr-r12-seam-actuation-release-v2`

---

# Cloud prepr receipt: `prepr-r12-seam-actuation-release-v2` (`5dc17b4524`)

Run `tools/pr/prepr.sh` synchronously on the exact handoff commit `5dc17b452496859193a7abd94a53919f4c7574ec` (`origin/handoff/r12-seam-actuation-release`) with PR body `cac7f9d01b9aaa00a3589d9e4e4c7942121c3884:BODY.md` (`origin/handoff-body/r12-seam-actuation-release`), so `refs/prepr-receipts/5dc17b452496859193a7abd94a53919f4c7574ec*` is pushed to `origin` for fast local PR opening/updating.

## Steps
1. Fetch ONLY the target refs (always `--no-tags`):
   `git fetch origin --no-tags refs/heads/handoff/r12-seam-actuation-release refs/heads/handoff-body/r12-seam-actuation-release`
2. Create a clean detached worktree at exact commit `5dc17b452496859193a7abd94a53919f4c7574ec` (NEVER run against `origin/main`!).
3. Extract `BODY.md` from `cac7f9d01b9aaa00a3589d9e4e4c7942121c3884:BODY.md` to a private scratch path outside the repo worktree.
4. Run synchronously (do NOT background or remove the worktree until it exits!):
   `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>`
5. Verify a receipt ref for `5dc17b452496859193a7abd94a53919f4c7574ec` exists on `origin`:
   `git ls-remote origin "refs/prepr-receipts/5dc17b452496859193a7abd94a53919f4c7574ec*"`
   If only written locally (`git for-each-ref refs/prepr-receipts/`), push it explicitly:
   `git push origin "refs/prepr-receipts/5dc17b452496859193a7abd94a53919f4c7574ec*:refs/prepr-receipts/5dc17b452496859193a7abd94a53919f4c7574ec*"` (using exact matched ref name, never wildcards if zsh).
6. Publish a concise `RECEIPT.md` (exact `PRE-PR:` summary line, `rc=...`, receipt ref name/SHA, and any failure lines verbatim; ZERO host paths) as an orphan commit on `refs/heads/handoff/prepr-r12-seam-actuation-release-v2`, and publish `BODY.md` (same short summary) to `refs/heads/handoff-body/prepr-r12-seam-actuation-release-v2`.
7. Remove the temporary detached worktree cleanly (`git worktree remove --force <wt>`) and confirm `WT_EXISTS=no`.

Do NOT modify production code. Do NOT emit host-absolute directory paths or user config paths anywhere.
