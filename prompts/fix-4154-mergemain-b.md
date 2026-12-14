## HPO Cloud Seat Dispatch (fixer / r11-d12-tank-ambient-entity-4154-mergemain-b)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4154`
- Target base/head SHA: `fbb072e352af0fa013bda790479442d7f0c33a2f`
- Expected return ref(s): `refs/heads/handoff/r11-d12-tank-ambient-entity-4154-mergemain-b`, `refs/heads/handoff-body/r11-d12-tank-ambient-entity-4154-mergemain-b`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Task: fix-4154-mergemain-b (`R11-D12-tank-ambient-entity`, PR #4154)

Supersedes stalled `fix-4154-mergemain` (>122m). Merge `origin/main` (`v10.4.6`) into PR `#4154` cleanly and return fast-verified code + body refs.

## Exact Git Setup
1. Fetch `origin/main` and PR head commit cleanly (ALWAYS `--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main fbb072e352af0fa013bda790479442d7f0c33a2f
   ```
   Verify `origin/main` is at or descendant of `94b29e25578a916950e934e108498efac0b157bb` (`v10.4.6`).
2. Check out a detached worktree / branch at `fbb072e352af0fa013bda790479442d7f0c33a2f` (`fix/r11-d12-tank-ambient-entity`).
3. Merge `origin/main` into `fbb072e352af0fa013bda790479442d7f0c33a2f` (`git merge --no-edit origin/main`).

## Conflict & Policy Resolution
1. Resolve `tests/golden/claimed_drift.txt` and any merge conflicts cleanly without widening budgets:
   - Check three-dot diff vs `origin/main` (`git diff $(git merge-base origin/main HEAD)...HEAD -- tests/golden/claimed_drift.txt`).
   - If `#4154` has its own golden drift claims, set `# claims-for: 10.4.6` and retain ONLY `#4154`'s own claims; if `#4154` claims none, leave `tests/golden/claimed_drift.txt` byte-identical to `origin/main` (`git checkout origin/main -- tests/golden/claimed_drift.txt`).
2. Fetch existing PR `#4154` body (`gh pr view 4154 --repo tvofi/heatpump_optimizer --json body -q .body > /tmp/body-4154.md`), preserve `## Raise justification` intact, and verify:
   ```bash
   python3 tools/policy/budget_raise_gate.py --check-body /tmp/body-4154.md
   ```
   (check `budget_raise_gate.py --help` if flag syntax differs, and ensure it passes against the updated body).

## IMPORTANT FOR SPEED — FAST CHECKS ONLY
Run ONLY these fast checks:
```bash
python3 tests/structure.py
PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only
PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-4154.md
```
**EXPLICITLY FORBIDDEN**: Do NOT run full `tests/run.sh` or unscoped `prepr.sh` (without `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`)!

## Push Return Refs
1. Push the merged code commit to:
   `git push origin HEAD:refs/heads/handoff/r11-d12-tank-ambient-entity-4154-mergemain-b`
2. Push the updated PR body via `body_push.sh`:
   `bash tools/pr/body_push.sh r11-d12-tank-ambient-entity-4154-mergemain-b /tmp/body-4154.md`
   (which lands on `refs/heads/handoff-body/r11-d12-tank-ambient-entity-4154-mergemain-b`).
