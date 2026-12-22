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
HPO_SEAT_KEY: role=fixer group=r12-owner-class-ratchet-packet-r3 model=flash_lite
- Role/Topic: `fixer` / `r12-owner-class-ratchet-packet-r3`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-class-ratchet-packet-r3`, `refs/heads/handoff-body/r12-owner-class-ratchet-packet-r3`

---

# Fixer Repair (R3): `r12-owner-class-ratchet-packet-r3` (Option B #2)

Repair `r12-owner-class-ratchet-packet` starting cleanly from:
- Code commit: `58336d48e50bbcee237e31bbe6cb0a37fd9217bc` (`refs/heads/handoff/r12-owner-class-ratchet-packet`)
- Original clean body commit: `61634c3d31b5270247cbc9751d77d311dad921d7:BODY.md` (`refs/heads/handoff-body/r12-owner-class-ratchet-packet`)
- **DO NOT** use malformed `r2` body commit `32b35c85c9` (it pushed the whole repo tree).

## Why R3 is needed
1. Previous `prepr` check on `58336d48e50bbcee237e31bbe6cb0a37fd9217bc` returned `rc=1` without capturing verbatim `REFUSE`/`FAIL` lines.
2. Previous `r2` pushed the entire repo tree into `handoff-body` instead of using `tools/audit/seat/body_push.sh`.

## Required Steps
1. `git fetch origin --no-tags main refs/heads/handoff/r12-owner-class-ratchet-packet refs/heads/handoff-body/r12-owner-class-ratchet-packet`
2. Branch cleanly from `58336d48e50bbcee237e31bbe6cb0a37fd9217bc` (rebase or merge `origin/main` cleanly if needed). Extract `61634c3d31b5270247cbc9751d77d311dad921d7:BODY.md` to a scratch file `$BODY` outside the repo worktree.
3. Diagnose why `prepr.sh` fails:
   `PREPR_SKIP_CLOSURES=1 PREPR_VERBOSE=1 bash tools/pr/prepr.sh "$BODY" > "$SCRATCH/prepr.log" 2>&1; rc=$?`
   Capture verbatim `REFUSE`/`FAIL` lines and repair code and/or `BODY.md` cleanly.
   - Watch for the base-grader trap (`#2366`): never fix `agreement` `UNREGISTERED` by registering a grammar only in head copy of `tools/policy/agreement.mjs`; eliminate duplicate literals in the new code instead.
   - Run targeted self-tests for modified files and keep `archscore` non-degrading.
4. Confirm `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh "$BODY"` exits `0` on the final committed `HEAD`.
5. Compute `TREE=$(git rev-parse HEAD^{tree})`.
6. Push code to `refs/heads/handoff/r12-owner-class-ratchet-packet-r3`.
7. Push `BODY.md` cleanly using `tools/audit/seat/body_push.sh` (verify `git ls-tree --name-only <body-sha>` contains **ONLY** `BODY.md`!) to `refs/heads/handoff-body/r12-owner-class-ratchet-packet-r3`.
8. Push the **tree-keyed** 3-part receipt ref:
   `SPEC=$(python3 -I tools/pr/prepr_receipt.py publish)` (fallback: `git for-each-ref --format="%(refname):%(refname)" "refs/prepr-receipts/${TREE}-*" | head -n 1`), `git push origin "$SPEC"`, and **VERIFY** `git ls-remote origin "refs/prepr-receipts/${TREE}-*"` is **non-empty**!
9. Never run `gh`, never emit workstation paths, never add `Co-Authored-By`.
