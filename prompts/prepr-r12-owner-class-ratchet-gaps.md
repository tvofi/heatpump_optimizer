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
HPO_SEAT_KEY: role=fixer group=prepr-r12-owner-class-ratchet-gaps model=flash_lite
- Role/Topic: `fixer` / `prepr-r12-owner-class-ratchet-gaps`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/prepr-r12-owner-class-ratchet-gaps`, `refs/heads/handoff-body/prepr-r12-owner-class-ratchet-gaps`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=prepr-r12-owner-class-ratchet-gaps model=flash_lite
- Role/Topic: `fixer` / `prepr-r12-owner-class-ratchet-gaps`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/prepr-r12-owner-class-ratchet-gaps`, `refs/heads/handoff-body/prepr-r12-owner-class-ratchet-gaps`

---

# Cloud prepr receipt: `prepr-r12-owner-class-ratchet-gaps` (`19eec901f69757f315f20889150bfdb6e1d94db9`)

Run `tools/pr/prepr.sh` synchronously on exact handoff commit `19eec901f69757f315f20889150bfdb6e1d94db9` (`origin/handoff/r12-owner-class-ratchet-gaps`) with PR body `cc6980f26a84a792e58853ec0bbca98b88a1ac89:BODY.md` (`origin/handoff-body/r12-owner-class-ratchet-gaps`), so `refs/prepr-receipts/19eec901f69757f315f20889150bfdb6e1d94db9*` is pushed to `origin` for fast local PR opening.

## Steps
1. Fetch ONLY the target refs (always `--no-tags`):
   `git fetch origin --no-tags refs/heads/handoff/r12-owner-class-ratchet-gaps refs/heads/handoff-body/r12-owner-class-ratchet-gaps`
2. Create a clean detached worktree at exact commit `19eec901f69757f315f20889150bfdb6e1d94db9` (NEVER run against `origin/main`!).
3. Extract `BODY.md` from `cc6980f26a84a792e58853ec0bbca98b88a1ac89:BODY.md` to a private scratch path outside the repo worktree.
4. Run synchronously (do NOT background or remove the worktree until it exits!):
   `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>`
5. Verify a receipt ref for `19eec901f69757f315f20889150bfdb6e1d94db9` exists on `origin`:
   `git ls-remote origin "refs/prepr-receipts/19eec901f69757f315f20889150bfdb6e1d94db9*"`
   If only written locally, push the exact matched ref name explicitly to `origin`.
6. Publish a concise `RECEIPT.md` (exact `PRE-PR:` summary line, `rc=...`, receipt ref name/SHA, and any failure lines verbatim; ZERO host paths) as an orphan commit on `refs/heads/handoff/prepr-r12-owner-class-ratchet-gaps`, and publish `BODY.md` (same short summary) to `refs/heads/handoff-body/prepr-r12-owner-class-ratchet-gaps`.
7. Remove the temporary detached worktree cleanly (`git worktree remove --force <wt>`) and confirm `WT_EXISTS=no`.
