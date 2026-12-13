## HPO Cloud Seat Dispatch (fixer / r11-ai-setup-assistant-4271-mergemain)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4271`
- Target base/head SHA: `9bc4d7a47ae4f806b8024c32a7dc934a53977d38`
- Expected return ref(s): `refs/heads/handoff/r11-ai-setup-assistant-4271-mergemain`, `refs/heads/handoff-body/r11-ai-setup-assistant-4271-mergemain`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

You are the Cloud Fixer for R11-AI-SETUP-ASSISTANT (PR #4271, head 9bc4d7a47ae4f806b8024c32a7dc934a53977d38 on fix/r11-ai-setup-assistant).
PR #4271 became DIRTY (merge conflict against main) after #4276 merged into main, and #4271 is on the critical path unblocking R11-OWNER-SCENARIO-SAVINGS and R11-OUTSIDE-SOLAR-FORECAST-SENSOR.

Your job (cloud isolated clone, push-only to return branch — never open a second PR, never push main):
1. Fetch `origin/main` and `origin/fix/r11-ai-setup-assistant` (`9bc4d7a47ae4f806b8024c32a7dc934a53977d38`).
2. Check out a branch at `9bc4d7a47ae4f806b8024c32a7dc934a53977d38` and merge `origin/main` cleanly into it.
3. Resolve every merge conflict carefully (expected in `custom_components/heatpump_optimizer/config_flow.py`, `tests/config_flow_steps.py`, and `tests/structure_budgets.json`, plus any claimnotes/delivery overlap), preserving BOTH #4276's clamped-floor behavior and #4271's AI setup assistant behavior intact.
   - Check `python3 tests/structure.py` after resolving; do NOT silently inflate `tests/structure_budgets.json` (prefer keeping metrics within budget; if a raise existed on #4271 prior to merge, keep the exact merged arithmetic without widening baseline, per `tools/git/claimnotes` / `structure.py`).
4. Run `GATE_SCOPE=auto bash tools/pr/prepr.sh` plus `python3 tests/config_flow_steps.py` and `python3 tests/structure.py` until green.
5. Push the clean resolved commit to your job return ref `refs/heads/handoff/r11-ai-setup-assistant-4271-mergemain` (commit message should summarize the conflict resolution and include `PR: #4271` and `Base-Head: 9bc4d7a47ae4f806b8024c32a7dc934a53977d38`).
