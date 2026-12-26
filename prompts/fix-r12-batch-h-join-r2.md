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
HPO_SEAT_KEY: role=fixer group=r12-batch-h-join-r2 model=pro
- Role/Topic: `fixer` / `r12-batch-h-join-r2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `1c21543da089367908a80481dff3c2f19186067a`
- Expected return ref(s): `refs/heads/handoff/r12-batch-h-join-r2`, `refs/heads/handoff-body/r12-batch-h-join-r2`

---

# Fix Batch H Join Blocking Findings (`fix-r12-batch-h-join-r2`)

Role: `fixer` (`dev/governance/roles/fixer.md`) — single clean repair commit on top of Batch H head `1c21543da089367908a80481dff3c2f19186067a`.
Target ref: `refs/heads/handoff-wip/r12-batch-h-v1131`
Pinned starting head SHA: `1c21543da089367908a80481dff3c2f19186067a`
Base (`origin/main`): `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`)
Prior blocking verdict: `refs/heads/probe/pre-batch-h-1c21543d-local` (`82642ae3`)
Return ref: `refs/heads/handoff-wip/r12-batch-h-v1131` (fast-forward on top of `1c21543da089367908a80481dff3c2f19186067a` — never force-push!)

Check out a FULL checkout (`--no-tags`, never shallow) at `1c21543da089367908a80481dff3c2f19186067a`.

## Fix all 4 blocking merge-join findings from `82642ae3` in one clean commit

1. **B1 (`custom_components/heatpump_optimizer/coordinator.py:1201`)**:
   - In `_async_learn_emitters`, change:
     `_store_admitted(coord, split, CONF_BUFFER_TANK_TEMP_ENTITY)`
     to:
     `_store_admitted(coord, split, None, CONF_BUFFER_TANK_TEMP_ENTITY)`
     (passes `since=None` as the 3rd arg and `CONF_BUFFER_TANK_TEMP_ENTITY` as `*keys`).
   - Verify with a reproducer that:
     - (a) a non-`None` frost-hold departure mark does NOT raise `AttributeError: 'str' object has no attribute 'tzinfo'`;
     - (b) an unavailable `buffer_tank_temp_entity` causes `_store_admitted(...)` to return `False` (mutating `None` back out or removing `CONF_BUFFER_TANK_TEMP_ENTITY` fails the test).
   - Add/extend a unit test in `tests/features_model.py` (or whichever test covers `_async_learn_emitters`) if not already pinned.

2. **B2 (`tests/mutation_ledger/killed_by/coordinator.py/`)**:
   - Delete the 3 stale `frozen(...)` pins:
     - `_fold_flow_lift.CMP_BOUND.40f3394c.json`
     - `_fold_flow_lift.GUARD_OFF.30013f91.json`
     - `_fold_flow_lift.GUARD_OFF.40f3394c.json`
   - Restore `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`)'s 3 `admitted(...)` pins:
     - `_fold_flow_lift.CMP_BOUND.534cc99e.json`
     - `_fold_flow_lift.GUARD_OFF.534cc99e.json`
     - `_fold_flow_lift.GUARD_OFF.e8527606.json`
   - Check whether B1's 1-line edit in `_async_learn_emitters` affects any `_async_learn_emitters` mutation-ledger pin (`mutation_table.py --base d8f38327b87267b91f14ac81d5583ce166e986e0 --max 0` must exit `0` cleanly!).

3. **B3 (`custom_components/heatpump_optimizer/strings.json`, `custom_components/heatpump_optimizer/translations/{en,sv,de,fi,nb,da}.json`, `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`)**:
   - Unify `options.step.building.sections.valve.data.valve_outlet_temp_entity` and `options.step.building.sections.wood.data.valve_outlet_temp_entity` to ONE label per language matching `health.input_valve_outlet_temp_entity` (optional marker stripped) in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`.
   - **Rule**: prefer the broader mixing-valve label from line 1120 (`"Temperature after the mixing valve (optional)"` and its existing 5 non-English translations at line 1120) for BOTH `sections.valve` and `sections.wood`, and update the 6 `health.input_valve_outlet_temp_entity` strings in `heatpump-optimizer-card.js` to match (optional marker stripped) **IF** `node tests/card_drift.mjs origin/main` still exits `0` with zero new drift beyond the existing 49 claimed states. If changing `heatpump-optimizer-card.js` introduces any new `card_drift.mjs` failure, instead keep `heatpump-optimizer-card.js` and `sections.wood` unchanged and unify `sections.valve.data.valve_outlet_temp_entity` to line 1179 (`sections.wood.data.valve_outlet_temp_entity`) across `strings.json` + all 6 translations.
   - Confirm `node tests/card.mjs` exits `0` with 0 failures!

4. **B4 (`tests/entities.py:4644-4658`)**:
   - Add `"pump_arbiter.py::_adopt"` to `supply_switch_reading`'s `dispositions` with the same rationale as `_settled`.

## Mandatory full verification on Linux (do NOT push until EVERY check exits `0`)

- `python3 tests/structure.py` (no budget leaf raised vs `origin/main` `d8f38327b872`; re-record any downward movement cleanly in the commit if needed)
- `python3 tests/mutation_table.py --base d8f38327b87267b91f14ac81d5583ce166e986e0 --max 0`
- `node tests/card.mjs`
- `node tests/card_drift.mjs origin/main`
- `PYTHONPATH=tests/hastub python3 tests/entities.py`
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`
- `python3 -I tools/audit/seat/batch_build.py check --base origin/main --head HEAD`
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref HEAD --commits HEAD --over origin/main`
- Zero diff vs `origin/main` on `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`.

## Output & push

- Push the new commit fast-forward onto `refs/heads/handoff-wip/r12-batch-h-v1131`.
- Update `status/fix-r12-batch-h-join-r2.json` to `done` with the new head SHA and exact check summary (including which B3 label branch was chosen and the B1 reproducer/mutant result).
