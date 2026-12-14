Fix review: merge a68445d5c0b7445e2e3205e443cea642aa8ec42b

bus-nonce: 03e4164862f5fd082894a75372b48895

## Scope

Round 16 (later round over reviewed merge verdict `fbb072e352af0fa013bda790479442d7f0c33a2f`, `origin/review/4154` commit `1081b3b40a1ad346a7e4d0f9d31192f7e6a7c095`), verifying both the delta since `fbb072e3` and the full `buffer_room_temp_entity` / `buffer_room_temp` change and budget paydown (`fix-review.md` steps 12 and 14) against merge base `41015b806c54db1669df30722ff1dbfefd7dd947` and `origin/main` `518e7d94ee78dc36bb6c9ffd598f2755d38f4cac`.

- `review_carry.py fbb072e352af0fa013bda790479442d7f0c33a2f a68445d5c0b7445e2e3205e443cea642aa8ec42b`: `FRESH-REVIEW` (7 branch-only commits over `fbb072e3`: `017574aa8`, `02000bacd` conflict-resolved merge onto `3d7b9f6f88` `v10.4.7`, `27b43c5cf`, `0c99c7607`, `39c67e1e2` bot merge onto `41015b806` `v10.4.8`, `7a5a92399` budget paydown, `a68445d5c` head merge).
- Roles currency: `git diff 41015b806c54db1669df30722ff1dbfefd7dd947...origin/main -- dev/governance/roles/` is empty.
- Live PR `#4154` (`gh pr view 4154`): `state=OPEN`, `mergeable=MERGEABLE`, `mergeStateStatus=CLEAN`, `headRefOid=a68445d5c0b7445e2e3205e443cea642aa8ec42b`.

## Evidence

- Scoped test suites verified locally at `a68445d5c0b7445e2e3205e443cea642aa8ec42b`:
  - `tests/config_flow_steps.py`: `ALL 911 checks PASSED` (`ev/config_flow_steps.txt`).
  - `tests/features_inputs.py`: `ALL 107 FEATURE CHECKS (inputs) PASSED` (`ev/features_inputs.txt`).
  - `tests/features_model.py`: `ALL 206 FEATURE CHECKS (MODEL SEAM) PASSED`, covering the 144-row D12 setup matrix and AST reader/follow census (`ev/features_model.txt`).
  - `tests/features_actuation.py`: `ALL 205 FEATURE CHECKS (ACTUATION SEAM) PASSED` (`ev/features_actuation.txt`).
  - `tests/features_surface.py`: `ALL 690 FEATURE CHECKS (surface) PASSED` (`ev/features_surface.txt`).
  - `tests/doc_claims.py`: `ALL 473 checks PASSED`, including the 40-word comment ratchet and `docs/setup.md`'s `supported_installs` / `enumerate.py --self-test --production` checks (`ev/doc_claims.txt`).
- Ratchets, goldens, drift, and closures verified at `a68445d5c0b7445e2e3205e443cea642aa8ec42b`:
  - `tests/structure.py`: `84 counting rules hold`, `STRUCTURE RATCHET PASSED` with `class_excess_loc=16592 <= 16592`, `max_class_loc=7503 <= 7503`, `module_excess_loc=21579 <= 21579` vs `origin/main` and merge-base recorded budgets `16606`, `7512`, `21579` (`ev/structure_head.txt`, `ev/structure_budgets_origin_main.json`, `ev/structure_budgets_merge_base.json`).
  - `tools/policy/budget_raise_gate.py --base 41015b806c54db1669df30722ff1dbfefd7dd947 --head a68445d5c0b7445e2e3205e443cea642aa8ec42b --pr 4154`: `RESULT budget_raises=0 count`, `PASS: no budget raise; no owner review is owed` (`ev/budget_raise_gate.txt`). Pre-paydown `39c67e1e2a2b` failed with `RESULT budget_raises=2 count` (`class_excess_loc: 16606 -> 16607`, `module_excess_loc: 21579 -> 21594`) (`ev/budget_raise_gate_pre_paydown.txt`).
  - `tools/audit/archscore/score.py`: vs `origin/main` (`518e7d94`) and merge base (`41015b806c54`): `Architecture score: dS +0.0023 IMPROVES` (`coord_footprint 2493 -> 2489  +0.0023`); paydown delta `39c67e1e2 -> 7a5a92399`: `Architecture score: dS +0.0012 IMPROVES` (`coord_footprint 2491 -> 2489  +0.0012`) (`ev/archscore_main.txt`, `ev/archscore_mb.txt`, `ev/archscore_paydown.txt`).
  - `tests/comment_ratchet.py`: `RESULT base=41015b806c54 files=229 long_units_base=2262 long_units_head=2262`, `comment_ratchet: OK` (`ev/comment_ratchet.txt`).
  - `tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok` (`ev/env_drift_claims.txt`).
  - `tests/golden.py --only config_flow`: `ok config_flow`, `ALL 1 GOLDEN SCENARIOS UNCHANGED` (`ev/golden_config_flow.txt`); null control placing `origin/main`'s `tests/golden/config_flow.json` at HEAD exits `1` (`1 of 1 GOLDEN SCENARIOS CHANGED`, `ev/golden_null_control.txt`).
  - `tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines` (`ev/closure_no_copies.txt`).
  - `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` untouched vs `41015b806c54` (`ev/version_check.txt`).
  - `git merge-tree --write-tree origin/main a68445d5c0b7445e2e3205e443cea642aa8ec42b`: exit `0` (`d7885ceba5e56b84eedac6cba223a319c9f1d034`; `MERGE-CLAIM: resolved tests/golden/claimed_drift.txt`, `LEDGER-MERGE: resolved tests/closures.json`, `ev/merge_tree.txt`).
- Independent & null-control verification (`ev/independent_probe.txt`, 41/41 passed; `ev/paydown_probe.txt`, 6/6 passed):
  - `tests/golden/config_flow.json` vs both `origin/main` and `41015b806c54`: exact 5 leaf diffs (`_seed.buffer_room_temp_entity`, plain and `_seeded` `building.plant_room.fields.buffer_room_temp_entity`, and `find_setting.setting.config.options`); `find_setting` option counts `217 -> 218` plain and `253 -> 254` seeded adding only `building/buffer_room_temp_entity` with 0 removed.
  - `EntryConfig` and `_live_sensor_fields`: absent entity yields `None` and `buffer_room_temp == tank_room_temp == 20.0`; live °C and °F readings convert accurately; stale (`> QUIET_STORE_MAX_AGE_MINUTES`), unavailable, unknown, non-numeric, missing entity, future timestamp, and out-of-range (`-75.0`, `85.0` outside `OUTDOOR_AIR_RANGE_C`) all yield `None`.
  - Null controls (`buffer_room_current=20.0` bitwise identical to `None`) and directional physics verified across 1-zone + throttling valve (`single_valve_rates`, `_simulate_step_single`, `simulate_trajectory_batch`, `valve_charge_demand`, `battery.build`), 2-zone + throttling valve, unthrottled 2-zone `_thermostat_demand`, unmodelled 1-zone no-valve (untouched), combi store (`dhw_store_of`, `dhw_coast_hours`, `simulate_dhw_step`), separate DHW and wood tanks (untouched at `tank_room_temp=20.0`), `_buffer_charge_ceiling` clamp under `60.0` °C air (`50.0` vs `< 50.0` at `20.0` °C), `fold_buffer_cooling`, and `sysid._held_state`.
  - Paydown audit (`7a5a92399`, `fix-review.md` step 14): genuine simplifications inside measured modules (`config_flow.py:3295` delegates duplicate warning block to `_warn_legionella_ceiling`; `coordinator.py:7147-7169` unifies timed/positional forecast tuple unpacking across all 5 channels; `optimizer.py:5698-5701` drops unused unpacking locals already carried by `WeatherSeries.from_horizon(h)`).
- Mutation pinning & vacuity probes:
  - `tests/mutation_table.py --pin-killed --base origin/main --scripts tests/config_flow_steps.py,tests/features_inputs.py,tests/features_model.py,tests/features_actuation.py,tests/features_surface.py,tests/structure.py,tests/env_drift.py,tests/validate.py`: `475 unpinned site(s) of 9472 candidate sites, 475 at the ratchet base 41015b806c54db1669df30722ff1dbfefd7dd947`, `PIN KILLED -- 0 new unpinned site(s)`, `PIN KILLED: nothing to pin` (`ev/mutation_table.txt`).
  - Targeted `mutant_run.py --probe --diff 41015b806c54db1669df30722ff1dbfefd7dd947...HEAD` checks (`ev/mutant_probes.txt`, `ev/mutant_probes_inputs.txt`):
    - Driven by `tests/features_model.py`: all 13 non-NameError `LINE_REVERT` sites (`battery.py:335`, `:364`, `:383`; `coordinator.py:5609`; `optimizer.py:1367`, `:3928`, `:6281`; `sysid.py:245`; `thermal_model.py:2164`, `:3851`, `:4543`; `valve_store.py:121`, `:282`) plus `thermal_model.py:814 RETURN_DEL` and `optimizer.py:6281 RETURN_DEL` (`15/15` `PROOF` killed, green on head and on inert edits; `coordinator.py:4355` and `thermal_model.py:2116` `LINE_REVERT`s are `NameError` reverts covered by `features_inputs.py` and `features_model.py` checks).
    - Driven by `tests/features_inputs.py`: `entry_config.py:137 STMT_DEL` and `config_flow.py:1656 STMT_DEL` (`2/2` `PROOF` killed, green on head and on inert edits).
    - Driven by `tests/config_flow_steps.py` over `39c67e1e2a2b...HEAD` (`config_flow.py` paydown): `0` survivors (`rc=0`, `config_flow.py:3295 CALL_DEL` killed).
- Routing & body checks:
  - `tools/audit/carry_audit.py pr 4154`: `18 finding item(s): 18 routed, 0 unrouted, 0 bad destination(s)` (`ev/carry_audit.txt`).
  - `tools/policy/policy_lint.mjs`: `0 error(s)` (`ev/policy_lint_body.txt`).

## Red checks

- `tools/audit/seat/merge_train.py classify a68445d5c0b7445e2e3205e443cea642aa8ec42b --repo tvofi/heatpump_optimizer --pr 4154 --stage verdict`: `GREEN a68445d5c0b7445e2e3205e443cea642aa8ec42b pending: none red: none stage: verdict ready cause: none reds: tests / nightly-status=introduced` (`ev/classify.txt`).
- Live CI runs (`49330653583` and `49330656854`, 56 check runs in `ev/check_runs.txt`): `gate` (`success`), `budget-raise-gate / budget-raise-gate` (`success`), `arch-score / arch-score` (`success`), `tests / mutation` (`success`), `tests / fast (3.14)` 1/4–4/4 (`success`), `tests / closures` (`success`), `tests / replay` (`success`), `tests / typing` (`success`), `tests / coverage` (`success`), `tests / coverage-ratchet` (`success`), `tests / lane-proofs` (`success`), `tests / graders-head-copy` (`success`), `governance/*`, `CodeQL/*`, `pr-contract`, `hassfest`, `validate-hacs` all `success`. Only `tests / nightly-status` (`151799679344`) is `failure`, outside `owed_reds.txt` (`ev/owed_reds.txt`) and untouched by this diff; zero owed reds.

## Findings

- Note: figure-stale: the PR body's `## Forward-carry` Carry 0 states `dev/audit/config/supported_installs.json` is not on main at this merge base; `supported_installs.json` and `docs/setup.md`'s generated installs table are present on both `41015b806c54` and `origin/main`, and `tests/doc_claims.py` verified all 473 checks including `enumerate.py --self-test --production`. Non-blocking body paperwork; Carry 0 and Carry 1 remain tracked in `R11-DOCS-SCREENSHOTS` on `origin/handoff/audit-r11-roster`. Carry: dismissed: body paperwork; Carry 0 and Carry 1 are tracked in R11-DOCS-SCREENSHOTS
