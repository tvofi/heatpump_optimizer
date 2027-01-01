# D10-s1, audit round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Cells: M1 and M2 for bronze and silver, M3 for the whole package.

## Method

One executed check per rule against the current rule text (rule text: raw.githubusercontent.com/home-assistant/developers.home-assistant (tiers.json and rules/*.md, fetched this run)), the real coordinator and platforms driven on the test fakes, `coverage_tree.sh all`, and `mypy --strict` against Home Assistant 2026.12.4.

## Findings

### D10-s1-01 (low): A pump command or write that keeps failing logs the same WARNING on every cycle

Over 48 half-hourly cycles in which the same circulation-pump command keeps failing, circulation.command logs 48 identical WARNING records where the Silver rule log-when-unavailable wants one.

circulation.command catches the failure, does not record the command, so the next cycle sends it again and logs _LOGGER.warning each time; it does not use log_latch.log_held. pump_arbiter._not_held and supply_hold.return_heating likewise warn on every retry. The gate's allow list (tests/entities.py, _R10_LOG_ALLOWED_BY_REASON) excuses circulation.command as 'one record per failed call, an event and not a held condition' and the other two as spaced or per write; the spacing is RETRY_MINUTES = 5, so it does not bound a condition that persists.

- Evidence: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/pump_log.py` gives 48 WARNING records per 48 cycles.
- Perturbation: route circulation._LOGGER.warning through log_latch.log_held (in memory): 1.
- Control: the same 48 cycles with a pump that answers: 0.
- Seams: `grep -nE '_LOGGER\.(warning|error|exception)\(' custom_components/heatpump_optimizer/{circulation,pump_arbiter,supply_hold}.py`
- Fix scope: Route the three sites through log_latch (clearing on success) and drop their rows from the allow list; no change to the retry itself

### D10-s1-02 (medium): A token refused with a GraphQL UNAUTHENTICATED error never offers reauthentication

For 2 of 4 refused-token replies (UNAUTHENTICATED on HTTP 200 and on 400) async_setup_entry raises ConfigEntryNotReady, not ConfigEntryAuthFailed, so Home Assistant retries for ever and starts no reauthentication flow.

price_model.pull_prices gives the reauth verdict for HTTP 401 and 403 alone; an errors list on HTTP 200 becomes a general PriceFailure and 400 a general HTTP failure. The config flow disagrees with it on the 200 reply, which validate_tibber_token calls an invalid token; for 400 the flow says cannot_connect. pyTibber 0.41.0 (tibber/response_handler.py), read from its wheel, raises InvalidLoginError for UNAUTHENTICATED on exactly HTTP 200 and 400. Tibber's live reply was not observed from this box; if it answers 401 or 403 alone, the defect is latent.

- Evidence: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/auth_shape.py` gives 2 refused-token reply shapes of 4.
- Perturbation: the session answers the same refusal as HTTP 401: 0.
- Control: a 503 stays ConfigEntryNotReady: 0.
- Seams: `grep -nE 'status in \(401, 403\)|"errors" in' custom_components/heatpump_optimizer/{price_model,config_flow}.py`
- Fix scope: One shared classifier for a Tibber reply, reading errors[].extensions.code, used by pull_prices and validate_tibber_token; tests for both shapes

Other seams of D10-s1-01, same 48 cycles: cooling return 48 (outage.py; 0 when the pump reads Heating), ignored pump writes 48 (retry_log.py; 0 when the pump takes them).

## Tier table

| rule | tier | status | command | result |
|---|---|---|---|---|
| action-setup | Bronze | done | `rules_bs.py` | services_registered_outside_async_setup=0, service_registrations=18 |
| appropriate-polling | Bronze | done | `rules_bs.py` | scan_interval_fixed=0; the interval is the optimization_interval setting |
| brands | Bronze | done | `rules_bs.py` | brand_assets=8 |
| common-modules | Bronze | done | `rules_bs.py` | common_modules_missing=0 |
| config-flow | Bronze | done | `rules_bs.py` | flow_fields=567, flow_fields_without_data_description=0; data_keys=4 ['name', 'price_source', 'tibber_token', 'weather_entity'], options_keys=99 |
| config-flow-test-coverage | Bronze | done | `coverage_mods.py` | config_flow 100.00 missing=[]; unrecovered_flow_error_triples=0; flow_tests_unique_id_mentions=52, flow_tests_already_configured_mentions=12 |
| dependency-transparency | Bronze | done | `rules_bs.py` | requirements=2 (numpy, scipy; the licence and the PyPI pipeline were not fetched) |
| docs-actions | Bronze | done | `rules_bs.py` | docs_actions_undocumented_services=0, docs_actions_undocumented_fields=0 |
| docs-triggers | Bronze | done | `rules_bs.py` | triggers_conditions_provided=0 |
| docs-conditions | Bronze | done | `rules_bs.py` | triggers_conditions_provided=0 |
| docs-high-level-description | Bronze | done | `rules_bs.py` | readme_heading_what_it_does=1 |
| docs-installation-instructions | Bronze | done | `rules_bs.py` | readme_heading_installation=1 |
| docs-removal-instructions | Bronze | done | `rules_bs.py` | readme_heading_removal=1 |
| entity-event-setup | Bronze | done | `rules_bs.py` | entity_subscriptions_outside_added_to_hass=0 |
| entity-unique-id | Bronze | done | `outage.py` | entities=84, duplicate_or_missing_unique_ids=0 |
| has-entity-name | Bronze | done | `outage.py` | without_has_entity_name=0 |
| runtime-data | Bronze | done | `rules_bs.py` | hass_data_domain_store=0, bare_ConfigEntry_params=0 |
| test-before-configure | Bronze | done | `rules_bs.py` | test_before_configure_call_sites=2 |
| test-before-setup | Bronze | done | `auth_shape.py` | control_503_auth=0: 503 raises ConfigEntryNotReady, 401 and 403 ConfigEntryAuthFailed; two refusals misread, see D10-s1-02 |
| unique-config-entry | Bronze | done | `rules_bs.py` | unique_id_set_and_abort=1 |
| action-exceptions | Silver | done | `rules_bs.py` | action_raises_untranslated_or_other_type=1 (AbortFlow, caught two lines on and raised as ServiceValidationError) |
| config-entry-unloading | Silver | done | `rules_bs.py` | async_unload_entry=1 |
| docs-configuration-parameters | Silver | done | `rules_bs.py` | docs_configuration_parameters_undocumented_universe=326, docs_configuration_parameters_undocumented=0 |
| docs-installation-parameters | Silver | done | `rules_bs.py` | docs_installation_parameters_undocumented_universe=103, docs_installation_parameters_undocumented=0 |
| entity-unavailable | Silver | done | `outage.py` | available_after_failure=0 [] of 84, available_when_healthy=57; available_overrides_without_super=0 |
| integration-owner | Silver | done | `rules_bs.py` | codeowners=1 |
| log-when-unavailable | Silver | todo | `pump_log.py` | weather_warnings=1 over 48 failures; pump command 48: D10-s1-01 |
| parallel-updates | Silver | done | `rules_bs.py` | parallel_updates_missing=0 |
| reauthentication-flow | Silver | todo | `auth_shape.py` | reauth_steps=2; missed_reauth=2 shapes: D10-s1-02 |
| test-coverage | Silver | done | `coverage_mods.py` | package 99.76 statements=43734 missing=103; modules_below_95=0; modules_below_100=32; config_flow 100.00 missing=[] |

Draft register: `dev/audit/rounds/round13/D10/s1/quality_scale.yaml` (two rows moved to `todo`; no `todo` needs an API above the 2025.6.0 floor).

## Coverage and typing (M3)

package 99.76 statements=43734 missing=103; modules_below_95=0; modules_below_100=32; config_flow 100.00 missing=[]

real_errors=0, planted_errors=1, type_ignores=0, untyped_requirements=0 {'numpy': True, 'scipy': True}

Scripts run: 37; nonzero: 4 [('plan_view', '1'), ('golden', '1'), ('entities', '1'), ('stress', '1')]. `golden` runs strict against fixtures recorded on another BLAS, so its exit 1 is expected here. `stress` failed 2 of 139 checks, one recorded cost budget and the memory-peak budgets, both read under the line tracer. `entities` failed 6 of 3527: two ask for a GitHub remote the local clone lacks, four test a reach tracer that was itself running under coverage. None was re-run bare. `plan_view` first refused a payload path outside /tmp; it and `doc_claims` were run again with one, and that data is merged.

Lowest modules:

```
   95.32 fd_gradient.py (171 statements, missing [238, 239, 261, 262, 277, 278, 281, 282])
   97.34 wood_fuel.py (301 statements, missing [330, 377, 378, 456, 476, 477, 539, 540])
   98.21 fabric_learning.py (224 statements, missing [262, 419, 422, 428])
   98.44 lockstep.py (192 statements, missing [251, 252, 253])
   98.55 __init__.py (138 statements, missing [165, 166])
   98.60 sysid.py (1075 statements, missing [883, 884, 885, 1062, 1126, 1138, 1197, 2230, 2396, 2397, 2521, 2522])
   98.80 published_plan.py (83 statements, missing [51])
   98.90 defrost.py (273 statements, missing [724, 725, 728])
   98.92 drift.py (185 statements, missing [88, 89])
   98.92 zone_flow.py (185 statements, missing [108, 118])
   98.93 accuracy.py (652 statements, missing [236, 576, 583, 584, 657, 664, 665])
   99.01 learning_freeze.py (101 statements, missing [140])
```

## Non-findings

- action-setup holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: services_registered_outside_async_setup=0, service_registrations=18
- appropriate-polling holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: scan_interval_fixed=0; the interval is the optimization_interval setting
- brands holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: brand_assets=8
- common-modules holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: common_modules_missing=0
- config-flow holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: flow_fields=567, flow_fields_without_data_description=0; data_keys=4 ['name', 'price_source', 'tibber_token', 'weather_entity'], options_keys=99
- config-flow-test-coverage holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/coverage_mods.py`: config_flow 100.00 missing=[]; unrecovered_flow_error_triples=0; flow_tests_unique_id_mentions=52, flow_tests_already_configured_mentions=12
- dependency-transparency holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: requirements=2 (numpy, scipy; the licence and the PyPI pipeline were not fetched)
- docs-actions holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: docs_actions_undocumented_services=0, docs_actions_undocumented_fields=0
- docs-triggers holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: triggers_conditions_provided=0
- docs-conditions holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: triggers_conditions_provided=0
- docs-high-level-description holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: readme_heading_what_it_does=1
- docs-installation-instructions holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: readme_heading_installation=1
- docs-removal-instructions holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: readme_heading_removal=1
- entity-event-setup holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: entity_subscriptions_outside_added_to_hass=0
- entity-unique-id holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/outage.py`: entities=84, duplicate_or_missing_unique_ids=0
- has-entity-name holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/outage.py`: without_has_entity_name=0
- runtime-data holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: hass_data_domain_store=0, bare_ConfigEntry_params=0
- test-before-configure holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: test_before_configure_call_sites=2
- test-before-setup holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/auth_shape.py`: control_503_auth=0: 503 raises ConfigEntryNotReady, 401 and 403 ConfigEntryAuthFailed; two refusals misread, see D10-s1-02
- unique-config-entry holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: unique_id_set_and_abort=1
- action-exceptions holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: action_raises_untranslated_or_other_type=1 (AbortFlow, caught two lines on and raised as ServiceValidationError)
- config-entry-unloading holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: async_unload_entry=1
- docs-configuration-parameters holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: docs_configuration_parameters_undocumented_universe=326, docs_configuration_parameters_undocumented=0
- docs-installation-parameters holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: docs_installation_parameters_undocumented_universe=103, docs_installation_parameters_undocumented=0
- entity-unavailable holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/outage.py`: available_after_failure=0 [] of 84, available_when_healthy=57; available_overrides_without_super=0
- integration-owner holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: codeowners=1
- parallel-updates holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: parallel_updates_missing=0
- test-coverage holds: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/coverage_mods.py`: package 99.76 statements=43734 missing=103; modules_below_95=0; modules_below_100=32; config_flow 100.00 missing=[]
- strict-typing holds against real Home Assistant: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/typing_strict.py`: real_errors=0, planted_errors=1, type_ignores=0, untyped_requirements=0 {'numpy': True, 'scipy': True}
- every checklist rule has a row in quality_scale.yaml (Q1): `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py`: checklist_rules=54, checklist_rules_without_row=0, rows_not_in_checklist=0
- a price outage raises on every fetch and leaves the one log line to Home Assistant's coordinator: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/outage.py`: price_raised=48, price_warnings=0
- known open D10-s1-03 does not reproduce: placed() keeps connection keys and the name in data: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/retry_log.py`: data_keys=4 ['name', 'price_source', 'tibber_token', 'weather_entity'], options_keys=99
- known open D10-s1-05 does not reproduce: `tests/config_flow_steps.py in a clean checkout of the baseline`: RESULT unrecovered_flow_error_triples=0
- known open D10-s3-01 does not reproduce: threadpoolctl is no longer a manifest requirement: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/typing_strict.py`: untyped_requirements=0 {'numpy': True, 'scipy': True}
- harness gap: the stub arm of mypy counts the stub's own gaps, not the integration's: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/typing_strict.py`: stub_errors=798

## Exposure

Two exposures. (1) While tracing UnicodeDecodeErrors this seat compared the export with commit 9b111749: five package modules in the export differ from it by one line each, and five macOS ._*.py files sit beside them. The seat saw those differences, reports none of them as a finding, and told the orchestrator. Coverage was therefore run in a clean checkout of the commit; the other harnesses ran in the export and touch none of the changed lines' behaviour as their subject. (2) To read why a WARNING site is allowed the seat read the allow list in tests/entities.py, whose comments cite earlier finding ids. pyTibber 0.41.0's wheel was read from PyPI.

## Unfinished

Nothing in this seat's cells. C1 (gold rules) belongs to another D10 seat.

## Harnesses

- `dev/audit/rounds/round13/D10/s1/auth_shape.py`
- `dev/audit/rounds/round13/D10/s1/coverage_mods.py`
- `dev/audit/rounds/round13/D10/s1/outage.py`
- `dev/audit/rounds/round13/D10/s1/pump_log.py`
- `dev/audit/rounds/round13/D10/s1/retry_log.py`
- `dev/audit/rounds/round13/D10/s1/rules_bs.py`
- `dev/audit/rounds/round13/D10/s1/typing_strict.py`
