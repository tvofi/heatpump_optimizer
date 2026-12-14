## HPO Cloud Seat Dispatch (fixer / r11-ai-setup-assistant-4271-mergemain-b)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4271`
- Target base/head SHA: `9bc4d7a47ae4f806b8024c32a7dc934a53977d38`
- Expected return ref(s): `refs/heads/handoff/r11-ai-setup-assistant-4271-mergemain-b`, `refs/heads/handoff-body/r11-ai-setup-assistant-4271-mergemain-b`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Task: fix-4271-mergemain-b (`R11-AI-SETUP-ASSISTANT`, PR #4271)

Supersedes stalled `fix-4271-mergemain` (>122m). Merge `origin/main` (`v10.4.6`) into PR `#4271` cleanly and return fast-verified code + body refs.

## Exact Git Setup
1. Fetch `origin/main` and PR head commit cleanly (ALWAYS `--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main 9bc4d7a47ae4f806b8024c32a7dc934a53977d38
   ```
   Verify `origin/main` is at or descendant of `94b29e25578a916950e934e108498efac0b157bb` (`v10.4.6`).
2. Check out a detached worktree / branch at `9bc4d7a47ae4f806b8024c32a7dc934a53977d38` (`fix/r11-ai-setup-assistant`).
3. Merge `origin/main` into `9bc4d7a47ae4f806b8024c32a7dc934a53977d38` (`git merge --no-edit origin/main`).

## Conflict & Policy Resolution
1. Resolve conflicts cleanly in:
   - `config_flow.py` (preserve both `#4276` clamped-floor behavior from `origin/main` AND `#4271` AI setup assistant behavior).
   - `tests/config_flow_steps.py` (preserve both `#4276` tests and `#4271` tests).
   - `tests/structure_budgets.json` (do NOT silently widen budgets; keep metrics compliant with `tests/structure.py`).
   - `tests/golden/claimed_drift.txt`:
     - Check three-dot diff vs `origin/main` (`git diff $(git merge-base origin/main HEAD)...HEAD -- tests/golden/claimed_drift.txt`).
     - If `#4271` itself actually claims golden drift, update `# claims-for: 10.4.6` retaining only `#4271`'s own claims; if `#4271` claims none, leave `tests/golden/claimed_drift.txt` byte-identical to `origin/main` (`git checkout origin/main -- tests/golden/claimed_drift.txt`).
2. Fetch existing PR `#4271` body (`gh pr view 4271 --repo tvofi/heatpump_optimizer --json body -q .body > /tmp/body-4271.md`), update any commit/check metadata if needed while preserving required headings (`checkPrBody`), and pass it to `prepr.sh`.

## IMPORTANT FOR SPEED — FAST CHECKS ONLY
Run ONLY these fast checks:
```bash
python3 tests/structure.py
PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only
PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py
PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-4271.md
```
**EXPLICITLY FORBIDDEN**: Do NOT run full `tests/run.sh`, `tests/stress.py`, or unscoped `prepr.sh` (without `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`)!

## Push Return Refs
1. Push the merged code commit to:
   `git push origin HEAD:refs/heads/handoff/r11-ai-setup-assistant-4271-mergemain-b`
2. Push the updated PR body via `body_push.sh`:
   `bash tools/pr/body_push.sh r11-ai-setup-assistant-4271-mergemain-b /tmp/body-4271.md`
   (which lands on `refs/heads/handoff-body/r11-ai-setup-assistant-4271-mergemain-b`).
