## HPO Cloud Seat Dispatch (fixer / r11-d0-solver-basins-p2-mergemain-b)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4240`
- Target base/head SHA: `44f79669cc3bbd249d9bc9fe16e2f132a434f25a`
- Expected return ref(s): `refs/heads/handoff/r11-d0-solver-basins-p2-mergemain-b`, `refs/heads/handoff-body/r11-d0-solver-basins-p2-mergemain-b`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Task: fix-4240-mergemain-b (`R11-D0-SOLVER-BASINS-P2`, PR #4240)

Supersedes stalled `fix-4240-mergemain` (>90m with no return push). Merge `origin/main` (`v10.4.6`) into PR `#4240` cleanly and return fast-verified code + body refs.

## Exact Git Setup
1. Fetch `origin/main` and PR head commit cleanly (ALWAYS `--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main 44f79669cc3bbd249d9bc9fe16e2f132a434f25a
   ```
   Verify `origin/main` is at or descendant of `94b29e25578a916950e934e108498efac0b157bb` (`v10.4.6`).
2. Check out a detached worktree / branch at `44f79669cc3bbd249d9bc9fe16e2f132a434f25a`.
3. Merge `origin/main` into `44f79669cc3bbd249d9bc9fe16e2f132a434f25a` (`git merge --no-edit origin/main`).

## Conflict & Policy Resolution
1. Resolve `tests/golden/claimed_drift.txt`:
   - Check three-dot diff vs `origin/main` (`git diff $(git merge-base origin/main HEAD)...HEAD -- tests/golden/claimed_drift.txt`).
   - Update header to `# claims-for: 10.4.6`, retaining `origin/main`'s `# may-drift:` entries and ONLY `#4240`'s `start_below_band` claim (or byte-identical to `origin/main` if none remain).
   - Do NOT widen any structural or ratchet budgets.
2. Fetch existing PR `#4240` body (`gh pr view 4240 --repo tvofi/heatpump_optimizer --json body -q .body > /tmp/body-4240.md`), preserve `## Raise justification` intact, and verify:
   ```bash
   python3 tools/policy/budget_raise_gate.py --check-body /tmp/body-4240.md
   ```
   (check `budget_raise_gate.py --help` if flag syntax differs, and ensure it passes against `/tmp/body-4240.md`).

## IMPORTANT FOR SPEED — FAST CHECKS ONLY
Run ONLY these fast checks:
```bash
PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only
python3 tests/structure.py
PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-4240.md
```
**EXPLICITLY FORBIDDEN**: Do NOT run full `tests/run.sh`, `tests/stress.py`, or unscoped `prepr.sh` (without `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`)!

## Push Return Refs
1. Push the merged code commit to:
   `git push origin HEAD:refs/heads/handoff/r11-d0-solver-basins-p2-mergemain-b`
2. Push the updated PR body via `body_push.sh`:
   `bash tools/pr/body_push.sh r11-d0-solver-basins-p2-mergemain-b /tmp/body-4240.md`
   (which lands on `refs/heads/handoff-body/r11-d0-solver-basins-p2-mergemain-b`).
