## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-seam-dead-state-r3 model=pro
- Role/Topic: `fixer` / `r12-seam-dead-state-r3`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4810`
- Target base/head SHA: `4c7418a5b6ef654ce57844de85cb0af535814604`
- Expected return ref(s): `refs/heads/handoff/r12-seam-dead-state-r3`, `refs/heads/handoff-body/r12-seam-dead-state-r3`

---

You are a Round 12 fixer producing Round 3 (surgical 1-line harness fix + merge main) for PR #4810 (`fix/r12-seam-dead-state`) from `4c7418a5b6ef654ce57844de85cb0af535814604`.

Round 2 verdict (`probe/rev-4810-4c7418a5`) verified ALL Round 2 `tests/features.py` fixes and left **EXACTLY ONE** blocker:
- **`harness`**: `dev/audit/rounds/round4/D6/claims.py:623` still reads deleted `OPTIONS._MENU_LABELS`, crashing `tests/harness_headers.py` (12 of 112 checks failed in `tests / fast (3.14, 4/4)`):
  `for _step in OPTIONS._MENU_LABELS:` -> `AttributeError: type object 'HeatPumpOptimizerOptionsFlow' has no attribute '_MENU_LABELS'`

Task:
1. Check out a worktree at `4c7418a5b6ef654ce57844de85cb0af535814604` and merge `origin/main` cleanly (so `tests/card_drift.mjs`'s `maxBuffer` fix from `#4806` is included and `env-matrix` is cured).
2. Update `dev/audit/rounds/round4/D6/claims.py:623` to read the owning production structure instead of the deleted `OPTIONS._MENU_LABELS`.
3. Run `python3 tests/harness_headers.py` (or the `dev/audit/rounds/round4/D6/claims.py` check directly) and confirm it exits `0`; also verify `python3 tests/structure.py` and `python3 dev/audit/harnesses/features_freeze.py --check` (`<= 106226` lines) pass.
4. Push to `refs/heads/handoff/r12-seam-dead-state-r3` and updated `BODY.md` (adding `tests / fast (3.14, 4/4)` to `## Red checks` and updating `## Head`) to `refs/heads/handoff-body/r12-seam-dead-state-r3`.
5. Never touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or include literal host home paths in anything pushed.
