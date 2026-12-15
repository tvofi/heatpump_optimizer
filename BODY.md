## Summary

Deliver Part 2 of the AI Setup Assistant design (PR #4271 follow-on):
- Registry suggestible marks (`_F.suggest`) in `config_flow.py` with invariant assertion (`assert_registry_marks`) rejecting `_ByHass`, `_Computed`, and un-gated `TWO_ZONE_FIELDS`, leaving comfort/DHW temperatures (R2), plant shape, nameplate, and cost rows unmarked.
- Pure HA-free core (`assistant.py`): runtime active catalog filtering using existing page/row gates, 5-tuple plant-shape guard (`changes-plant-shape`), allow-listed redacted tuning/setup briefs with strict 8 kB / 12 kB UTF-8 size caps, and `hpo-suggest/1` JSON parser/validator without clamping or rounding.
- Flow integration (`assistant_flow.py`, `config_flow.py`, `__init__.py`, `diagnostics.py`): `AssistantSetupMixin` (`finish_setup` -> `assistant_setup` -> `quick_setup` pre-fill) and `AssistantOptionsMixin` (Advanced menu `assistant` step, atomic multi-page prepare-before-write review via `_SAVES`, single-use 5-minute staging slot cleared on unload/expiry/pop).
- Read-only `SupportsResponse.ONLY` admin actions (`export_tuning_brief`, `suggest_settings` in `services.py`, `services.yaml`, `icons.json`, `strings.json`, 6 `translations/*.json`), consolidating `_entry_id_schema` to reduce literal schema clones (`archscore` dS +0.0253).
- Admin-only Lovelace Setup assistant panel (`heatpump-optimizer-card.js`) across all 6 card languages, disclaimers and capability guidance (`README.md`, `docs/setup.md`, `docs/configuration.md`, `docs/dashboard-card.md`, `docs/architecture.md`), `tests/assistant.py` (60 checks), updated `tests/config_flow_steps.py` / `tests/features_surface.py` / `tests/features.py` (`_HPO_SERVICE_MAP`, `_ET_KEYS`, `_GER_REQUIRED`) / `tests/card.mjs` / `tests/entities.py` / `tests/doc_claims.py` / `tests/nightly_ha.py`, golden drift & screenshot manifests, `D6` register, `tests/closures.json`, `tests/ci_budgets.json` (70 -> 72 / 82 -> 84 for `tests/assistant.py` added to `tests/run.sh`), and `tests/mutation_ledger/`.

Structure budget improvement recorded (`python3 tests/structure.py --record`):
- `class_excess_loc`: 16588 -> 16583 (-5)
- `module_excess_loc`: 21573 -> 21568 (-5)
Reason: extracting assistant flow and pure assistant logic into `assistant_flow.py` and `assistant.py` and using the shared `_entry_id_schema` helper reduced config_flow/service inline footprint below the `origin/main` baseline.


Code: aab7708278633d405ba8e5880994655b7344d0e6

## Verification

- Passed locally: features.py case_select, features_surface, finite_boundary, structure (STRUCTURE RATCHET PASSED), archscore --diff (dS >= 0), D6 claims, assistant, config_flow_steps, card.mjs, doc_claims, env_drift --claims-only origin/main.
- golden.py drift not runnable in the cloud seat (no interpreter with both scipy and homeassistant); config_flow and card drift are claimed in tests/golden/claimed_drift.txt and tests/golden/card_claimed_drift.txt and left to CI.

## Friction

- Cloud seat lacks a combined scipy + homeassistant venv, so golden drift could not be replayed locally. Carry: R11-AI-SETUP-ASSISTANT-P3
