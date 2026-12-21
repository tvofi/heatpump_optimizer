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
HPO_SEAT_KEY: role=fixer group=r12-seam-solver-publish-r4 model=pro
- Role/Topic: `fixer` / `r12-seam-solver-publish-r4`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4807`
- Target base/head SHA: `54b6a58aeb0d824fe3180659b9ea6c2f4df5e9d0`
- Expected return ref(s): `refs/heads/handoff/r12-seam-solver-publish-r4`, `refs/heads/handoff-body/r12-seam-solver-publish-r4`

---

You are a Round 12 fixer producing Round 4 (surgical 1-test update) for PR #4807 (`fix/r12-seam-solver-publish`) from `54b6a58aeb0d824fe3180659b9ea6c2f4df5e9d0`.

Round 3 verdict (`probe/rev-4807-54b6a58a` `f6fc50712093`) confirmed:
- The production fix at `optimizer.py:6406,6642` **COMPLETELY RESOLVED** the single-zone valved combi-store 2.0× double-count regression.
- There is **EXACTLY ONE** blocking finding:
  **`tests-red`: `tests/features.py:12210-12218`** (`R10-COMBI-TANK-STORE`), which still asserts the pre-fix single-zone DHW-term contract (`_ct_terms_st[1] == 34.7072` instead of `0.0`).

Task:
1. Check out a worktree at `54b6a58aeb0d824fe3180659b9ea6c2f4df5e9d0` (and read `tests/features.py:12210-12218`).
2. Update `tests/features.py:12210-12218` **in place** (keeping `tests/features.py` at or under `tests/features_frozen_budgets.json` `lines: 106226`; currently `106226`!) so it asserts:
   - `_ct_terms_st[0] == 0.0` (two-zone valved combi excluded from DHW term)
   - `_ct_terms_st[1] == 0.0` (single-zone valved combi excluded from DHW term)
   - `_ct_terms_st[2] > 0.0` and `_ct_terms_st[3] == _ct_terms_st[2]` (preserving separate-tank `GUARD_OFF` kill coverage).
3. Verify the updated check passes cleanly, `tests/features.py` is `<= 106226` lines, `tests/structure.py` passes, and run mutation check (dropping `not` or reverting `6642` fails).
4. Push to `refs/heads/handoff/r12-seam-solver-publish-r4` and updated `BODY.md` (keeping `governance / env-matrix` in `## Red checks`, updating `## Head`) to `refs/heads/handoff-body/r12-seam-solver-publish-r4`.
5. Never touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or include literal host home paths in anything pushed.
