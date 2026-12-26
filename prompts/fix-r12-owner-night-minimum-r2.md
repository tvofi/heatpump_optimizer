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
HPO_SEAT_KEY: role=fixer group=fix-r12-owner-night-minimum-r2 model=pro
- Role/Topic: `fixer` / `fix-r12-owner-night-minimum-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/fix-r12-owner-night-minimum-r2`, `refs/heads/handoff-body/fix-r12-owner-night-minimum-r2`

---

## Antigravity Cloud Migration Header
- Push code to `refs/heads/handoff/r12-owner-night-minimum` and updated `BODY.md` to `refs/heads/handoff-wip/r12-owner-night-minimum-body`.

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | python3 -I tools/audit/seat/ref_privacy.py`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-owner-night-minimum-r2

Decision: repair the three blocking findings from review `64417304` (`origin/probe/pre-owner-night-minimum-df12bb7e-local:verdict.md`) on `R12-OWNER-NIGHT-MINIMUM`.

You are the fixer of `tvofi/heatpump_optimizer` under `dev/governance/roles/fixer.md`; read it, `CLAUDE.md`, and `dev/governance/rules/`. Call the owner `tvofi`. Post your comms INIT line first.

Start from **`df12bb7e673355569dce3f13c76e9da867dd0519`** (`refs/heads/handoff/r12-owner-night-minimum`; base `1a1ffae66528975692628821187f5be7e50d9f2c`). First fetch and read in full:
`git fetch -q origin refs/heads/probe/pre-owner-night-minimum-df12bb7e-local:refs/remotes/origin/probe/pre-owner-night-minimum-df12bb7e-local && git show origin/probe/pre-owner-night-minimum-df12bb7e-local:verdict.md`
Also read the existing `BODY.md` on `refs/heads/handoff-wip/r12-owner-night-minimum-body`.

Fix ALL THREE blocking findings (and address any notes that affect correctness):

1. **Finding 1 (`test-regression`): `tests/features_plan.py:11342-11350` fails on head and passes on base `1a1ffae6`, and default `night_min_offset=0.5` is not byte-identical for `null_zoned_inband` and `zone_own_min_house_night_18.5`.**
   - In `zone_solver.py:115-127`, keep `bottom` unchanged when `zone.min_c is None` (and ensure default `night_min_offset=0.5` preserves byte-identical `HeatPumpOptimizer.optimize` output against `1a1ffae6` across `null_zoned_inband` and `zone_own_min_house_night_18.5` as well as all null scenarios listed in the verdict).
   - Verify `tests/features_plan.py:11342-11350` (`_nz_bounded`) passes cleanly without weakening the test.

2. **Finding 2 (`mutation-vacuous`): `comfort_band.py:210` selector-max boundary mutant survives.**
   - Add a test passing `night < night_limit == COMFORT_TEMP_NIGHT_SELECTOR_MAX` (for example `min_temperature=24.5, night_min_offset=0.5, comfort_temp_night=23.5`).
   - Prove via `tools/audit/seat/mutant_run.py` that mutating `<= COMFORT_TEMP_NIGHT_SELECTOR_MAX` to `< COMFORT_TEMP_NIGHT_SELECTOR_MAX` is KILLED. Also verify `zone_solver.py:127` mutant is killed.

3. **Finding 3 (`class-open`): D12 combination matrix and one-number independent-plant before/after comparison are missing.**
   - Enumerate the full D12 axes (`tools/audit/check_scopes.py --repo . --population`, `enumerate.py d12-cells --pairs`, `tests/generality_matrix.py`) instead of collapsing into one `"unchanged"` row.
   - Run the one-number independent-plant comparison (bill plus product-weighted comfort terms, end heat priced by replacement cost) before (`1a1ffae6`) vs after at default `night_min_offset=0.5` (null control, byte-identical) and non-default `night_min_offset` (`0.0`, `3.0`). Record the results in `BODY.md`.

Do not touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `tests/structure_budgets.json` (raise). Run `python3 -I tools/audit/seat/ref_privacy.py` on your diff before pushing. Run scoped checks (`tests/features_plan.py`, `tests/features_model.py`, `tests/config_flow_steps.py`, `tests/structure.py`).

Push the repaired commit to `refs/heads/handoff/r12-owner-night-minimum` and updated `BODY.md` (with `## Head` matching the pushed commit SHA, `## Mutation proof`, `## Null control`, `## Figures`, and full D12 matrix) to `refs/heads/handoff-wip/r12-owner-night-minimum-body`.

LAST STEP (binding): after your return refs are pushed and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.

Comms topic `fix-r12-owner-night-minimum-r2`
