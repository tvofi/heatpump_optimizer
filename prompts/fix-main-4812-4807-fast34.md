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
HPO_SEAT_KEY: role=fixer group=fix-main-4812-4807-fast34 model=pro
- Role/Topic: `fixer` / `fix-main-4812-4807-fast34`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `c884bfadca8e1b407cf55bdf03f0211063fc3bfc`
- Expected return ref(s): `refs/heads/handoff/fix-main-4812-4807-fast34`, `refs/heads/handoff-body/fix-main-4812-4807-fast34`

---

# Hotfix: Cure `origin/main` `tests / fast (3.14, 3/4)` and `tests / fast (3.14, 4/4)` failures (`c884bfadca`)

## Exact Measured Failures on `origin/main` (`dab4530115` / `c884bfadca`)
1. **`tests / fast (3.14, 3/4)` (`tests/features.py`, job `157211468351`, `2 of 6501 FAILED`)**:
   - `FAIL R9-P3: every floor on a thermal parameter lives in one function with one constant, and nothing divides by that parameter raw [129 modules; internal_gains: floored in two functions (floored ['fabric_learning.fold_internal_gains', 'fabric_learning.fold_joint_heat_loss_and_gains'], raw [])]` (introduced by `#4812` `4072139c8c`).
     - **Fix**: Route the `internal_gains` floor inside `fabric_learning.fold_joint_heat_loss_and_gains` through `fabric_learning.fold_internal_gains` (or one shared helper with one constant) so `internal_gains` is floored in strictly one function with one constant.
   - `FAIL the envelope composes through caps_extra, never a second channel` (introduced by `#4807` `a68c4768dc`).
     - **Fix**: Inspect that exact check in `tests/features.py` and fix `#4807`'s `tighten_caps` / `mark_cap_reasons` / `caps_extra` composition so the envelope composes strictly through `caps_extra` with no second channel (never weaken the test!).
2. **`tests / fast (3.14, 4/4)` (`tests/deployment_shape.py`, job `157211468382`, `1 FAILED`)**:
   - `FAIL every worker call site resolved to an object [line 6004: fn does not resolve]` (on `origin/main` `c884bfadca`, `coordinator.py:5998` inside `room_record.async_note_and_refresh(...)` calls `lambda fn, *a: _await_off_loop(self.hass, fn, *a)`, introduced by `#4812` / `bd7e21777b`).
     - **Fix**: Replace that `lambda fn, *a: _await_off_loop(self.hass, fn, *a)` with a direct resolvable helper/method call (or named worker callable matching `coordinator.py` conventions) that `tests/deployment_shape.py` resolves cleanly without weakening `deployment_shape.py`.

## Scope Coordination
- `fix-main-4812-entities` (separate parallel job on `cloud-2`) owns `tests/entities.py` (`features.py` freeze + `R11 N-confounded-learner` barrier). Do NOT touch `tests/features.py` freeze span or `R11 N-confounded-learner` barrier map in this job to keep merge clean!

## Verification & Handoff
- Branch cleanly from `origin/main` (`c884bfadca` or newer).
- Run `PYTHONPATH=tests/hastub python3 tests/deployment_shape.py`, the two failing checks in `tests/features.py` (and `tests/structure.py`), verifying mutation proof and null control.
- Push `refs/heads/handoff/fix-main-4812-4807-fast34` + `refs/heads/handoff-body/fix-main-4812-4807-fast34` (`BODY.md` with all template headings).
- Do NOT touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`. Do NOT use host-absolute paths or attribution trailers.
