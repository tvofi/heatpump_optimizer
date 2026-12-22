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
HPO_SEAT_KEY: role=fixer group=fix-main-4812-entities model=pro
- Role/Topic: `fixer` / `fix-main-4812-entities`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `dab453011540f69a8214ba14bd5273252dffb8fa`
- Expected return ref(s): `refs/heads/handoff/fix-main-4812-entities`, `refs/heads/handoff-body/fix-main-4812-entities`

---

# Hotfix: Cure `tests/entities.py` failures introduced on `origin/main` by `#4812` (`4072139c8c`)

## Measured failures on `#4801` `tests / fast (3.14, 1/4)` (job `157209464518`, inherited from `origin/main` `4072139c8c`)
`#4801` touches only `dev/audit/rounds/round12/evaluation/*`, `dev/audit/yardstick/*`, and `tests/closures.json`. Every failure below comes from `#4812` (`4072139c8c`, `R12-SEAM-learners-sysid`) or must be verified at `origin/main`:

1. **`tests/features.py` freeze violation** (`tests/features_frozen_budgets.json`):
   - `span: tests/features.py has span 'R12-SEAM-learners-sysid', which tests/features_frozen_budgets.json does not list`
   - `lines: tests/features.py has 106618 lines, above the 106226 tests/features_frozen_budgets.json records`
   - **Fix**: Move the `R12-SEAM-learners-sysid` span (`+406` lines added by `4072139c8c`) out of frozen `tests/features.py` into its owning seam test script (check `python3 dev/audit/harnesses/features_freeze.py --seam` / `tests/features_frozen_budgets.json` `seam_pins`). Verify `tests/features.py` is `<= 106226` lines and `features_freeze.py --check` exits 0. Also check if the `copy: tests/features_plan.py:7916 binds _t2_coord` line was real or from `#4807` (`a68c4768dc`) and fix only if real on `origin/main`.
2. **`R11 N-confounded-learner` barrier failure**:
   - `unlisted: fabric_learning.py::fold_house_heat_loss_step`
   - `unlisted: fabric_learning.py::fold_joint_heat_loss_and_gains`
   - **Fix**: Verify the guards inside both functions added by `#4812`, disposition both in the `R11 N-confounded-learner` barrier map with their exact deciding guard expressions, and verify ALL barrier controls (live, planted, gutted, sneak, reroute, seedless) pass cleanly!
3. **Check `a6:list`, `a6:loaded`, `a11:invalid`, `a12:migrates`, `a13:currency`**:
   - Note: those lines in `tests/entities.py` stdout may simply be printed by a self-test/control fixture (`a6:list raised=True applied=False` followed by `raised=False applied=True`!) — run `PYTHONPATH=tests/hastub python3 tests/case_select.py run tests/entities.py --sample` at `origin/main` first and fix ONLY real failures (`10 of 3240 ENTITY CHECKS FAILED`).

## Verification & Handoff
- Create a clean branch from `origin/main` (`dab4530115` or newer).
- Run `PYTHONPATH=tests/hastub python3 tests/case_select.py run tests/entities.py --sample`, `python3 dev/audit/harnesses/features_freeze.py --check`, `python3 tests/structure.py`, and the moved seam test script.
- Push `refs/heads/handoff/fix-main-4812-entities` + `refs/heads/handoff-body/fix-main-4812-entities` (`BODY.md` with all template headings, `## Mutation proof`, `## Null control`, `## Red checks`, `## Unpinned sites`).
- Do NOT touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`. Do NOT use host-absolute paths or attribution trailers.
