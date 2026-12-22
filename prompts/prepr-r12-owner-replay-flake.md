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
HPO_SEAT_KEY: role=fixer group=prepr-r12-owner-replay-flake model=flash_lite
- Role/Topic: `fixer` / `prepr-r12-owner-replay-flake`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/prepr-r12-owner-replay-flake`, `refs/heads/handoff-body/prepr-r12-owner-replay-flake`

---

# Cloud prepr receipt: `prepr-r12-owner-replay-flake`

Run `tools/pr/prepr.sh` synchronously on exact handoff commit `c387adb5223721607763dd5d67d5fae6dd0834f1` (`refs/heads/handoff/r12-owner-replay-flake`) with PR body `97a64b1454d78552623462a982674c94d33a9ac9:BODY.md` (`refs/heads/handoff-body/r12-owner-replay-flake`), and push the **tree-keyed** 3-part receipt ref `refs/prepr-receipts/<TREE_40>-code-<R_40>` to `origin`.

## Steps
1. `git fetch origin --no-tags main refs/heads/handoff/r12-owner-replay-flake refs/heads/handoff-body/r12-owner-replay-flake`
2. Create a clean detached worktree at exact commit `c387adb5223721607763dd5d67d5fae6dd0834f1` and compute `TREE=$(git rev-parse HEAD^{tree})` (expected prefix `7abea80d2c84`).
3. Extract `97a64b1454d78552623462a982674c94d33a9ac9:BODY.md` to a scratch file `$BODY` outside the repo worktree.
4. Run synchronously:
   `PREPR_SKIP_CLOSURES=1 PREPR_VERBOSE=1 bash tools/pr/prepr.sh "$BODY" > "$SCRATCH/prepr.log" 2>&1; rc=$?`
5. If `rc=0`:
   - Compute `SPEC=$(python3 -I tools/pr/prepr_receipt.py publish)`
   - If `$SPEC` is empty, fallback: `SPEC=$(git for-each-ref --format="%(refname):%(refname)" "refs/prepr-receipts/${TREE}-code-*" | head -n 1)`
   - Push it: `git push origin "$SPEC"`
   - **VERIFY** `git ls-remote origin "refs/prepr-receipts/${TREE}-code-*"` is **non-empty** (record the exact 3-part ref name).
6. Push an orphan single-file commit containing `RECEIPT.md` (recording `rc=`, `commit=c387adb5223721607763dd5d67d5fae6dd0834f1`, `tree=$TREE`, `receipt_ref=<exact 3-part ref or none>`, PRE-PR summary line, and verbatim `REFUSE`/`FAIL` lines if `rc != 0`) to BOTH `refs/heads/handoff/prepr-r12-owner-replay-flake` and `refs/heads/handoff-body/prepr-r12-owner-replay-flake`.
7. Never run `gh`, never emit workstation paths, never add `Co-Authored-By`.
