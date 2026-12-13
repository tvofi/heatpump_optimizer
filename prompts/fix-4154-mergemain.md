## HPO Cloud Seat Dispatch (fixer / r11-d12-tank-ambient-entity-4154-mergemain)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4154`
- Target base/head SHA: `fbb072e352af0fa013bda790479442d7f0c33a2f`
- Expected return ref(s): `refs/heads/handoff/r11-d12-tank-ambient-entity-4154-mergemain`, `refs/heads/handoff-body/r11-d12-tank-ambient-entity-4154-mergemain`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

You are the Cloud Fixer for R11-D12-tank-ambient-entity (PR #4154, live head fbb072e352af0fa013bda790479442d7f0c33a2f on fix/r11-d12-tank-ambient-entity).
PR #4154 became DIRTY (merge conflict against main) after recent main merges (#4276 / #4281). Note `refs/heads/handoff/r11-d12-tank-ambient-entity-4154-remerge4` or `cab589ea` may also exist as an earlier remerge attempt on origin — check git log on `fbb072e3` and `origin/main` first.

Your job (cloud isolated clone, push-only to return branch — never open a second PR, never push main):
1. Fetch `origin/main` and `origin/fix/r11-d12-tank-ambient-entity` (`fbb072e352af0fa013bda790479442d7f0c33a2f`). Also check if `cab589ea` or `refs/heads/handoff/r11-d12-tank-ambient-entity*` has helpful conflict resolution context, while starting from `fbb072e352af0fa013bda790479442d7f0c33a2f` merged with `origin/main`.
2. Merge `origin/main` cleanly into the `4154` branch, preserving all tank ambient entity fixes, tests, and claims cleanly.
3. Run `GATE_SCOPE=auto bash tools/pr/prepr.sh` and `python3 tests/structure.py` until green (never raise structural budgets quietly; pay if needed).
4. Push the clean resolved commit to your job return ref `refs/heads/handoff/r11-d12-tank-ambient-entity-4154-mergemain` (commit message noting conflict resolution, `PR: #4154`, `Base-Head: fbb072e352af0fa013bda790479442d7f0c33a2f`).
