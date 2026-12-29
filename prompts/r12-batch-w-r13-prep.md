## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-batch-w-r13-prep model=pro
- Role/Topic: `fixer` / `r12-batch-w-r13-prep`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `d0157e7139a61443ca1d700a47fe9b1fa802a36e`
- Expected return ref(s): `refs/heads/handoff/r12-batch-w-r13-prep`, `refs/heads/handoff-body/r12-batch-w-r13-prep`

---

PRE-STAGE ROUND 13 FINDER READINESS IN BATCH W (refs/heads/handoff/r12-batch-w-prep-r2 @ d0157e7139a61443ca1d700a47fe9b1fa802a36e, dev/ ONLY):
1. Merge origin/main (2bed3f05c3189969a5dc44d1cb7c34f218f600a3, includes #5009 bundles.json INERT_EXCEPT fix) cleanly into d0157e7139a61443ca1d700a47fe9b1fa802a36e. Verify ONLY dev/ files are modified in git diff --name-only 2bed3f05c3189969a5dc44d1cb7c34f218f600a3...HEAD (NO production or tests/ edits!).
2. Update dev/audit/config/scopes.json for Round 13 full coverage:
   - Widen D0.universe to include new R12 solver/physics modules (only ones that exist or via globs compatible with check_scopes.py — verify with python3 -I tools/audit/check_scopes.py --repo .): optimizer.py, thermal_model.py, coordinator.py, zone_physics.py, zone_solver.py, zone_groups.py, dhw_charges.py, dhw_planner.py, emitters.py, emitter_learning.py, valve_store.py, work.py, fd_gradient.py, batchmath.py (use glob or check which exist on main vs note in comment if check_scopes refuses missing files; do NOT fail check_scopes.py!).
   - Widen D4.universe to include new R12 flow/setup/repair modules: assistant.py, assistant_flow.py, setup_check.py, setup_history.py, setup_page.py, zone_answers.py, zone_flow.py, repairs.py (only patterns accepted cleanly by check_scopes.py).
   - Check D5/D6 seat unit counts against max_units=4500 with check_scopes.py and rebalance if any seat is > 4350!
3. Update dev/audit/config/bundles.json: add 5 described synthetic house configs covering R12 new topologies (3-zone nzone, layered combi store, cold-house small/bent radiator + emitter learner, slow-device fallback, circulation tank-stop) following the exact schema of existing described entries in bundles.json.
4. Verify:
   - python3 -I tools/audit/check_scopes.py --repo . (if available)
   - node tools/policy/policy_lint.mjs
   - node tools/policy/brief_lint.mjs
   - python3 tests/closure.py selftest
   - python3 tests/entities.py
   - python3 tests/structure.py
5. Commit as tvofi <70032254+tvofi@users.noreply.github.com> and push to refs/heads/handoff/r12-batch-w-r13-prep. Report all check results.
