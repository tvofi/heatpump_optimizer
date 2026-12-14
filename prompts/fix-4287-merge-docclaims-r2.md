## HPO Cloud Seat Dispatch (fixer / r11-fixture-placeholders-repair)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4287`
- Target base/head SHA: `dd8ba16e34065ccde72f4ab54a6461a3ba84aa97`
- Expected return ref(s): `refs/heads/handoff/r11-fixture-placeholders-repair`, `refs/heads/handoff-body/r11-fixture-placeholders-repair`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Task: fix-4287-merge-docclaims-r2 (`r11-fixture-placeholders-repair`, PR #4287)

**Owner ASAP.** Re-enqueue of `fix-4287-merge-docclaims` (>45m with no return push). Resolve `DIRTY` merge conflicts with `origin/main` and fix the 2 `tests/doc_claims.py` >40-word sentence violations on PR `#4287` (`origin/fix/r11-fixture-placeholders` @ `dd8ba16e34065ccde72f4ab54a6461a3ba84aa97`).

## Exact Git Setup
1. Fetch `origin/main` and PR `#4287` head cleanly (`--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main dd8ba16e34065ccde72f4ab54a6461a3ba84aa97
   ```
2. Check out a detached worktree at `dd8ba16e34065ccde72f4ab54a6461a3ba84aa97`.
3. Merge `origin/main` (`f1c05f9114` or latest `origin/main`), cleanly union-resolving the two conflicts in:
   - `dev/programme/rosters/wave-r10-groups.json`
   - `dev/programme/rosters/wave-r11-groups.json`
   Preserve `origin/main`'s newer `resume` stages/SHAs while keeping `#4287`'s placeholder renames intact, and verify `node tools/policy/brief_lint.mjs` (`0` errors). Never emit local host paths in commits, bodies, or outputs.

## Doc-Claims Fixes & Fast Verification
1. Run `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` and shorten the 2 flagged comment/docstring sentences > 40 words (`long units 2262 -> 2264`):
   - `custom_components/heatpump_optimizer/open_meteo.py`: `"This was verified against sunrise and sunset rather than assumed: the first ..."` (`long units 3 -> 4`)
   - `tests/replay.py`: `"What ties a committed fixture to one household: a date in its ..."` (`long units 21 -> 22`)
   Keep each sentence `<= 40` words while preserving technical meaning and existing comments/docstrings.
2. Run ONLY fast targeted checks (EXPLICITLY FORBID full `tests/run.sh`, `tests/stress.py`, unscoped `prepr.sh`):
   ```bash
   PYTHONPATH=tests/hastub python3 tests/doc_claims.py
   python3 tests/structure.py
   python3 tests/comment_ratchet.py
   node tools/policy/brief_lint.mjs
   ```
   Confirm `0` failures and no silent budget raises in `tests/structure_budgets.json`.

## PR Body & `prepr.sh`
1. Fetch existing PR `#4287` body (`gh pr view 4287 --repo tvofi/heatpump_optimizer --json body -q .body > /tmp/body-4287.md`).
2. Update `/tmp/body-4287.md`:
   - Update `## Head` with the new commit SHA and resolution summary.
   - Keep the policy wording note for `dev/governance/decisions/0012-process-diet-and-round-cadence.md`.
   - Under `## Red checks`, answer `tests / fast (3.14, 3/4)` (`tests/doc_claims.py` comment ratchet `long units 2262 -> 2264`, now shortened `<= 40` words in `open_meteo.py` & `tests/replay.py`) and the resolved `DIRTY` merge with `origin/main`.
3. Verify with scoped `prepr.sh`:
   ```bash
   PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-4287.md
   ```

## Race-Guard & Push Return Refs
Right before pushing, verify the original job did NOT push late:
```bash
CUR=$(git ls-remote --heads origin refs/heads/handoff/r11-fixture-placeholders-repair | awk '{print $1}')
if [ -n "$CUR" ]; then
  echo "ABORT: handoff/r11-fixture-placeholders-repair already pushed at $CUR; refusing overwrite"
  exit 0
fi
```
If still absent:
1. `git push origin HEAD:refs/heads/handoff/r11-fixture-placeholders-repair`
2. `bash tools/pr/body_push.sh r11-fixture-placeholders-repair /tmp/body-4287.md` (`refs/heads/handoff-body/r11-fixture-placeholders-repair`).
