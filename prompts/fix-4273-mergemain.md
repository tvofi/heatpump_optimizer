## HPO Cloud Seat Dispatch (fixer / r11-outside-hybrid-source-p3b-4273-mergemain4)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4273`
- Target base/head SHA: `365a3cbdab867d7895a170b83c1014579ae2b1ad`
- Expected return ref(s): `refs/heads/handoff/r11-outside-hybrid-source-p3b-4273-mergemain4`, `refs/heads/handoff-body/r11-outside-hybrid-source-p3b-4273-mergemain4`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

CLOUD FIXER seat for PR #4273 (`R11-OUTSIDE-HYBRID-SOURCE-P3B`, branch `fix/r11-outside-hybrid-source-p3b-mergemain3`, head `365a3cbdab867d7895a170b83c1014579ae2b1ad`). Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, PR body, or comment you produce.

Contract & Standing Rules:
- Read `CLAUDE.md`, `dev/governance/rules/claim-files.md`, and `dev/governance/roles/fixer.md` from `origin/main` (`94b29e25578a916950e934e108498efac0b157bb`, `v10.4.6`) first. Mandate `#6893738184` (`scope: all`) is in force.
- Isolated Cloud clone: NEVER push to `main`, NEVER push directly to `fix/r11-outside-hybrid-source-p3b-mergemain3`, NEVER open a second PR, NEVER touch approvals/comments. Pass `--no-tags` on git fetches.
- Push ONLY your assigned return refs: `refs/heads/handoff/r11-outside-hybrid-source-p3b-4273-mergemain4` and `refs/heads/handoff-body/r11-outside-hybrid-source-p3b-4273-mergemain4` (plus optional `refs/heads/handoff-wip/r11-outside-hybrid-source-p3b-4273-mergemain4` deleted at handoff).
- Never emit local host home paths in commits or PR bodies.

Your Task (merge `origin/main` `94b29e2557` / `v10.4.6` into `#4273` `365a3cbdab86` and resolve `DIRTY` conflict):
1. Fetch `origin/main` (`94b29e25578a916950e934e108498efac0b157bb`) and `origin/fix/r11-outside-hybrid-source-p3b-mergemain3` (`365a3cbdab867d7895a170b83c1014579ae2b1ad`). Read the live PR #4273 body (`gh pr view 4273 --repo tvofi/heatpump_optimizer --json body --jq .body`).
2. Merge `origin/main` (`94b29e2557`, `v10.4.6`) into `365a3cbdab867d7895a170b83c1014579ae2b1ad` (`bash tools/audit/seat/remerge_main.sh` or `git merge origin/main`). Never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md` headings.
3. Resolve `tests/golden/claimed_drift.txt` (`MERGE-CLAIM` conflict where `v10.4.6` cleared claims):
   - Set `# claims-for: 10.4.6` (matching `VERSION`).
   - Keep `origin/main`'s `# may-drift:` declarations intact.
   - Retain ONLY `#4273`'s own `config_flow` claim (deleting any older pre-`10.4.6` claims from other PRs, per `claim-files.md`).
   - Do not silently inflate `tests/structure_budgets.json`; preserve `#4273`'s exact fix and budget posture cleanly.
4. Run verification checks until green:
   - `python3 tools/ci/budget_raise_gate.py --check-body` (against the updated PR body carrying `#4273`'s `## Raise justification` verbatim!)
   - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only`
   - `GATE_SCOPE=auto GOLDEN_MODE=drift bash tests/run.sh`
   - `python3 tests/structure.py`
   - `GATE_SCOPE=auto bash tools/pr/prepr.sh` (if `closures` fails in Cloud container, rerun with `PREPR_SKIP_CLOSURES=1` and record that in `## Friction`).
5. Push your clean resolved code commit to `refs/heads/handoff/r11-outside-hybrid-source-p3b-4273-mergemain4` (commit message noting `PR: #4273`, `Base-Head: 365a3cbdab867d7895a170b83c1014579ae2b1ad`, `claims-for: 10.4.6`, and `origin/main` `94b29e2557` merge).
6. Update the PR body (preserving `#4273`'s `## Raise justification` and all required headings intact, updating `## Head` / `Code: <new_code_sha>`) and push it to `refs/heads/handoff-body/r11-outside-hybrid-source-p3b-4273-mergemain4` using `bash tools/audit/seat/body_push.sh r11-outside-hybrid-source-p3b-4273-mergemain4 <body.md>`.
