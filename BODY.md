Early disjoint wave-26 comment and docstring cleanup for `R12-TEXT-comments-production` (part 1).

Scope comes from `origin/handoff/audit-r12-roster` (`dev/programme/rosters/wave-r12-groups.json`), restricted to the 8 package modules disjoint from open PRs (#4871, #4945, #4947, #4951, #4952, #4953) and `ONE-ENGINE` (`optimizer.py`, `coordinator.py`):

- `custom_components/heatpump_optimizer/device_prefill.py` (Part of #4381 / `D5-k3-16`: docstring updated to match current `_table_sources` behavior without changing code; 6 C5 units split)
- `custom_components/heatpump_optimizer/narrative.py` (Part of #4387 / `D5-k1-17`, `D5-s4-02`: `ZERO_ENERGY_REASONS` comment updated to ten codes in `payload.IDLE_REASONS`; 3 C5 units split)
- `custom_components/heatpump_optimizer/pump_signals.py` (Part of #4387 / `D5-k1-22`, `D5-s4-06`: last-good fallback exception in module docstring, all five `mode_source` values and coordinator uses, `space_heat` vs `space_blocked`, and `own_charge` in `observed_duty`; 9 C5 units split)
- `custom_components/heatpump_optimizer/room_history.py` (Part of #4387 / `D5-k1-27`, `D5-s4-08`: `_step_pairs` filters on `column` and `outdoor` only while `separability` checks calling share; 2 C5 units split)
- `custom_components/heatpump_optimizer/room_record.py` (`D5-s4-09`: `SAVE_EVERY_ROWS` counts closed periods rather than gap null rows, so 12 closes span 6 h at 30 min, 12 h at 60 min, and 24 h at 120 min; stop flush was already cured by `2939ee7238`)
- `custom_components/heatpump_optimizer/scenario_offer.py` (`D5-s4-10`: `async_maybe_offer_external_integration` creates the issue when no entry has opted in)
- `custom_components/heatpump_optimizer/services.py` (Part of #4387 / `D5-k1-11`, `D5-s4-11`: `simulate_plan` card behavior updated for `6f7ec1d16a`, `assign_entity` writer count updated to three services here plus `mixing_valve_target`, `restore_snapshot` schema note for `source`, `_canonical_quiet_spec` points below to `handle_apply_schedule`, `_ENGLISH_EXCEPTIONS` scope narrowed to its actual callers, and `_thermal_param_changes` / shared `dhw_schedule._segments` updated; `wood_furnace_efficiency`, `wood_price_sek_m3`, `set_thermal_parameters` comment and `_positive()` were already cured by `554e1989a4` and `666fadf66e`; 7 C5 units split)
- `custom_components/heatpump_optimizer/setup_slots.py` (`D5-s4-12`: tuple width updated to 5 fields, removed nonexistent `"elsewhere"` group claim, updated `FLAG_DOMAINS` comment to match `config_flow._flag_entity` callers; line 143 left untouched per verifier/judge ruling; 3 C5 units split)

The 15 remaining roster files (`__init__.py`, `config_flow.py`, `const.py`, `coordinator.py`, `defrost.py`, `dhw_learning.py`, `mixing_valve.py`, `off_restore.py`, `optimizer.py`, `payload.py`, `store.py`, `sysid.py`, `thermal_model.py`, `topology.py`, `valve_store.py`) overlap active open PRs or `ONE-ENGINE` and are deferred to later parts. No file under `docs/`, `README.md`, `heatpump-optimizer-card.js`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json` is touched.

## Head

e5d4bf2ac11ee0f94a73c254337ddfad4731f2af

## Mutation proof

n/a: comment and docstring-only change (`tests/comment_ratchet.py --text-only 5611498b4ebc778f4cd4d701c5237d5a0f93e474` reports `RESULT code_changed_files=0 line_shifted_hunks=32`; every edited module has identical AST with docstrings cleared). The comment ratchet self-test covers the planted 41-word failure and 40-word null control.

## Null control

At base `5611498b4ebc778f4cd4d701c5237d5a0f93e474`, `tests/comment_ratchet.py` counted 2216 long units across 261 scoped files (30 in the 8 edited modules). At head `e5d4bf2ac11ee0f94a73c254337ddfad4731f2af`, the total drops to 2186 (0 in the 8 edited modules), with `Architecture score: dS +0.0000 NULL` and zero code AST changes.

## Figures

- `python3 tests/comment_ratchet.py --text-only 5611498b4ebc778f4cd4d701c5237d5a0f93e474`: `RESULT code_changed_files=0 line_shifted_hunks=32`
- `python3 tests/comment_ratchet.py --base 5611498b4ebc778f4cd4d701c5237d5a0f93e474`: `RESULT base=5611498b4ebc files=261 long_units_base=2216 long_units_head=2186` (30 -> 0 in the 8 edited modules: `device_prefill.py` 6 -> 0, `narrative.py` 3 -> 0, `pump_signals.py` 9 -> 0, `room_history.py` 2 -> 0, `room_record.py` 0 -> 0, `scenario_offer.py` 0 -> 0, `services.py` 7 -> 0, `setup_slots.py` 3 -> 0)
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (all 25 budget metrics at or below `tests/structure_budgets.json`)
- `PYTHONPATH=tests/hastub python3 -I tools/audit/archscore/gate.py --base 5611498b4ebc778f4cd4d701c5237d5a0f93e474 --head e5d4bf2ac11ee0f94a73c254337ddfad4731f2af --body BODY.md`: `PASS: dS +0.0000 NULL, no gate metric rose`
- `python3 tests/doc_claims.py` subchecks (`check_ha_free_imports`, `check_comment_length`, `check_prefill_fault_hold`, `check_docs_strings_residue`): `ALL 75 checks PASSED`; `check_service_count_comments`: `ALL 4 checks PASSED`

## Red checks

Full `tests/doc_claims.py` and `tests/entities.py` hit the 600 s local command timeout under shared VM CPU load (load average 9.4-14.3); `tests/entities.py` printed 1591 `ok` lines and 0 `FAIL` lines through the `stamp` self-test before timeout, and targeted `tests/doc_claims.py` subchecks covering HA-free docstring claims, the comment ratchet, fault-hold claims, reader residue, and service-count comments all passed. CI runs the full scoped gate for these files.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
