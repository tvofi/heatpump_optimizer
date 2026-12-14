## HPO Cloud Seat Dispatch (fixer / r11-outside-cop-source-card-4282-repair-b)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4282`
- Target base/head SHA: `274c1e11d855904dd967f0f374c84718f06f205a`
- Expected return ref(s): `refs/heads/handoff/r11-outside-cop-source-card-4282-repair-b`, `refs/heads/handoff-body/r11-outside-cop-source-card-4282-repair-b`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Task: fix-4282-repair-b (`R11-OUTSIDE-COP-SOURCE-CARD`, PR #4282)

Supersedes stalled `fix-4282-repair` (>90m with no return push). Merge `origin/main` (`v10.4.6`) into PR `#4282`, repair the 4 owed CI failures cleanly, and return fast-verified code + body refs.

## Exact Git Setup
1. Fetch `origin/main` and `#4282` live head commit cleanly (ALWAYS `--no-tags`, NEVER `--depth=1`):
   ```bash
   HEAD_4282=$(gh pr view 4282 --repo tvofi/heatpump_optimizer --json headRefOid -q .headRefOid)
   git fetch origin --no-tags main "$HEAD_4282"
   ```
   Verify `origin/main` is at or descendant of `94b29e25578a916950e934e108498efac0b157bb` (`v10.4.6`).
2. Check out a detached worktree / branch at `$HEAD_4282`.
3. Merge `origin/main` into `$HEAD_4282` (`git merge --no-edit origin/main`), resolving `tests/golden/claimed_drift.txt` (`# claims-for: 10.4.6` retaining only `#4282`'s own claims or byte-identical to `origin/main` if none).

## The 4 Owed Repairs (from CI run `49178360000`)
Inspect `gh run view 49178360000 --repo tvofi/heatpump_optimizer --log-failed` if needed, and fix cleanly without silently widening budgets:
1. `sensor.py:1783` `GUARD_OFF` (restore/fix required guard invariant).
2. `tests/entities.py` `STRAY [('sensor.py', 'extra_state_attributes', 'CONF_COP_SCALE')]` (classify/register or fix attribute declaration cleanly).
3. `tests/doc_claims.py` 40-word comment ratchet on `tests/card.mjs` & `tests/features_surface.py`.
4. `tests/structure.py` `module_excess_loc 21591` ratchet (keep `module_excess_loc` within budget via sound code cleanup / paying down excess LOC — never silently raise budget).

## IMPORTANT FOR SPEED — FAST CHECKS ONLY
Run ONLY targeted fast checks:
```bash
python3 tests/structure.py
PYTHONPATH=tests/hastub python3 tests/doc_claims.py
PYTHONPATH=tests/hastub python3 tests/entities.py
```
Plus targeted sensor/card checks and `mutant_run.py --diff` ONLY on changed `sensor.py` lines, then:
```bash
gh pr view 4282 --repo tvofi/heatpump_optimizer --json body -q .body > /tmp/body-4282.md
# Update /tmp/body-4282.md if needed while keeping all checkPrBody headings intact
PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-4282.md
```
**EXPLICITLY FORBIDDEN**: Do NOT run full `tests/run.sh`, `tests/stress.py`, or unscoped `prepr.sh` (without `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`)!

## Push Return Refs
1. Push the repaired commit to:
   `git push origin HEAD:refs/heads/handoff/r11-outside-cop-source-card-4282-repair-b`
2. Push the updated PR body via `body_push.sh`:
   `bash tools/pr/body_push.sh r11-outside-cop-source-card-4282-repair-b /tmp/body-4282.md`
   (which lands on `refs/heads/handoff-body/r11-outside-cop-source-card-4282-repair-b`).
