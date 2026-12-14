## HPO Cloud Seat Dispatch (fixer / r11-d12-twozone-learner-p2-docclaims)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4290`
- Target base/head SHA: `41e44d60e654829bef472cbf2252087ddb184269`
- Expected return ref(s): `refs/heads/handoff/r11-d12-twozone-learner-p2-docclaims`, `refs/heads/handoff-body/r11-d12-twozone-learner-p2-docclaims`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Task: fix-4290-doc-claims (`R11-D12-TWOZONE-LEARNER-P2`, PR #4290)

Repair `tests/doc_claims.py` failure (`long units 0 -> 3`) on PR `#4290` (`fix/r11-d12-twozone-learner-p2-r2`) at `41e44d60e654829bef472cbf2252087ddb184269` (`mutation-autofix` `ci: pin killed mutants`).

## Exact Git Setup
1. Fetch `origin/main` and PR `#4290` head commit cleanly (`--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main 41e44d60e654829bef472cbf2252087ddb184269
   ```
2. Check out a detached worktree at `41e44d60e654829bef472cbf2252087ddb184269` (do NOT merge `origin/main` unless needed; `a4dd3e429c` is already merged).

## Fixes & Fast Verification
1. Run `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` to locate the 3 flagged comment sentences > 40 words in `tests/features_model.py`:
   - `"Replayed from it, the carry took..."`
   - `"And with the slab the tree's own estimate..."`
   - `"R11-D12-TWOZONE-LEARNER-P2, the same matrix..."`
2. Shorten/split each of those 3 sentences in `tests/features_model.py` so every unit is `<= 40` words while preserving exact meaning.
3. Run ONLY fast targeted checks (EXPLICITLY FORBIDDEN: full `tests/run.sh`, `tests/stress.py`, unscoped `prepr.sh`):
   ```bash
   PYTHONPATH=tests/hastub python3 tests/doc_claims.py
   python3 tests/structure.py
   PYTHONPATH=tests/hastub python3 tests/mutation_table.py --check
   node tools/policy/brief_lint.mjs
   ```
   (Confirm `tests/doc_claims.py` reports `0` failures and `tests/structure.py` & `tests/mutation_table.py --check` pass.)

## PR Body & `prepr.sh`
1. Fetch existing PR `#4290` body (`gh pr view 4290 --repo tvofi/heatpump_optimizer --json body -q .body > /tmp/body-4290.md`).
2. Update `/tmp/body-4290.md`:
   - Update `## Head` with the new commit SHA.
   - Keep `## Raise justification` for `class_excess_loc 16755 -> 16767` intact.
   - Under `## Red checks`, answer BOTH prior reds explicitly:
     - `tests / fast (3.14, 4/4)` (`tests/doc_claims.py` comment ratchet `long units 0 -> 3` in `tests/features_model.py`; fixed by shortening those 3 sentences `<= 40` words).
     - `tests / mutation` (8 unpinned sites at `a3a668d643e4`; resolved and pinned by `mutation-autofix` at `41e44d60e654`).
3. Verify body & scoped gates:
   ```bash
   PYTHONPATH=tests/hastub:tests:custom_components PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-4290.md
   ```

## Push Return Refs
1. Push the repaired commit to:
   `git push origin HEAD:refs/heads/handoff/r11-d12-twozone-learner-p2-docclaims`
2. Push the updated PR body via `body_push.sh`:
   `bash tools/pr/body_push.sh r11-d12-twozone-learner-p2-docclaims /tmp/body-4290.md`
   (which lands on `refs/heads/handoff-body/r11-d12-twozone-learner-p2-docclaims`).
