## HPO Cloud Seat Dispatch (fixer / r11-fixture-placeholders-repair2)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4287`
- Target base/head SHA: `665b2d5497699a4496d45e28fb4247b54212b17b`
- Expected return ref(s): `refs/heads/handoff/r11-fixture-placeholders-repair2`, `refs/heads/handoff-body/r11-fixture-placeholders-repair2`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Owner-ASAP Repair Fixer: PR `#4287` (`R11-FIXTURE-PLACEHOLDERS`) Merge Conflict in `tests/replay.py`

PR `#4287` (`fix/r11-fixture-placeholders`, head `665b2d5497699a4496d45e28fb4247b54212b17b`) became `DIRTY`/`CONFLICTING` when `#4240` (`3d7b9f6f88b39f038ec22b5887984ea524913536`) merged to `origin/main` (`tests/replay.py` 1-file conflict).

## Exact Git & Environment Setup
1. Fetch cleanly (`--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main \
     665b2d5497699a4496d45e28fb4247b54212b17b \
     refs/pull/4287/head:refs/remotes/origin/pr-4287 \
     refs/heads/handoff/audit-r11-roster:refs/remotes/origin/handoff/audit-r11-roster
   ```
2. Check out a detached worktree at `665b2d5497699a4496d45e28fb4247b54212b17b` (verify it matches PR #4287 live head, else use latest `origin/pr-4287`).
3. Ensure setup if needed (`bash tools/audit/seat/cloud-setup.sh --kernels`).
4. Install the `claimnotes` merge driver if configured (`tools/audit/seat/remerge_main.sh` pattern / `git config merge.claimnotes.driver`) and merge `origin/main` (`3d7b9f6f88b39f038ec22b5887984ea524913536` or latest `origin/main`).

## Conflict Resolution & Read-Back Verification (`orchestrator.md` section 6)
1. Resolve the conflict in `tests/replay.py` by **unioning** both sides cleanly:
   - Preserve `#4287` placeholder fixture renames (`owner-2026-10-30-away.json` -> `install-away.json` and any related placeholder references).
   - Preserve `#4240` (`3d7b9f6f88b3`) changes in `tests/replay.py`.
   - Reconstruct both parents and read back the merged `tests/replay.py` around the conflict hunk to verify neither side lost any clause.
2. Leave `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` byte-identical to `origin/main` if PR #4287 claims nothing (`env_drift.py --claims-only origin/main`).
3. Verify `tests/structure.py` passes with zero silent budget widens.

## Fast Scoped Verification (2-vCPU VM — NEVER run full `tests/run.sh` or full `tests/replay.py`!)
Run ONLY fast targeted checks:
1. `python3 tests/structure.py`
2. `python3 tests/doc_claims.py`
3. `python3 tests/comment_ratchet.py`
4. `node tools/policy/brief_lint.mjs`
5. `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`
6. Targeted `tests/replay.py` syntax/control or single fast fixture check if needed (NOT full replay sweep).
7. Refresh the existing PR `#4287` body (fetch via `gh pr view 4287 --json body --jq .body > /tmp/body-4287.md` first, update `## Head` / `## Merge resolution` / `## Verification` / `## Figures`, NEVER emit local host paths), and verify:
   ```bash
   PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-4287.md
   ```

## Push Return Refs
1. `git push origin HEAD:refs/heads/handoff/r11-fixture-placeholders-repair2`
2. `bash tools/pr/body_push.sh r11-fixture-placeholders-repair2 /tmp/body-4287.md` (`refs/heads/handoff-body/r11-fixture-placeholders-repair2`).
