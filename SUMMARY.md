STATUS: FINAL

# R12 pre-intake D10 verifier, lens 1 (V1 reproduce)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, a detached worktree per sub-seat. Input: r12pre/find/D10-k1 (11 findings), -k2 (9), -k3 (2) = 22.
Lens 1 means verifier.md steps 1 and 3 plus the perturbation. For each finding: re-run the harness as its header states; apply the stated perturbation as a real production edit (in place of, or alongside, the harness flag), re-run, revert and re-read the baseline; run the null control; attack the method against the code and the quality-scale rule page.

## Result: 22 confirm, 0 refute, 0 void. Security/privacy findings dropped: 0.

Every baseline reading matched the finder's to the count. Every metric is a count, so contention cannot move it. load1 ranged 0.33-1.41, and thread_factor was 1.000 wherever a harness prints it.

| id | verdict | baseline -> perturbed (reverted) |
|---|---|---|
| D10-k1-1 | confirm | log_and_raise 2 -> 1 (2) |
| D10-k1-2 | confirm | shape_violations 2 -> 1 (2) |
| D10-k1-3 | confirm | entry_keyed_hass_data_buckets 3 -> 2 (3) |
| D10-k1-4 | confirm | coordinators_alive 4 -> 0; KiB/reload ~130 -> 3; null 0 |
| D10-k1-5 | confirm | dup_saved 2 -> 0 (2); stated edit also needs an `AbortFlow` import |
| D10-k1-6 | confirm | untested_accepted 3 -> 0 (3); stated edit also needs an import of `prices_from_entity_state` |
| D10-k1-7 | confirm | warn_logs_per_not_ready_retry 1.00 -> 0.00; null 0 |
| D10-k1-8 | confirm | required_in_options 3 -> 0 |
| D10-k1-9 | confirm | name_or_poll_fields 3 -> 2; flow_fields_setting_update_interval 1 -> 0 |
| D10-k1-10 | confirm | source_sites_unavailable_without_log 4 -> 0; nulls hold |
| D10-k1-11 | confirm | unique_id_redundant_domain_or_platform 10 -> 5 |
| D10-k2-1 | confirm | distinct_device_names 1 -> 2; null at the default name 84/84 |
| D10-k2-2 | confirm | switch_lost_standing 1 -> 0; null 0 |
| D10-k2-3 | confirm | no_action_keys_raised 1 -> 0 |
| D10-k2-4 | confirm | nonfinite_cells 6 -> 0 |
| D10-k2-5 | confirm | temp_unit_without_temp_class 1 -> 0 |
| D10-k2-6 | confirm | closed_set_undeclared_states 5 -> 0 |
| D10-k2-7 | confirm | learner_maintenance 3 -> 0 |
| D10-k2-8 | confirm | stateful_dc_frozen 4 -> 0 |
| D10-k2-9 | confirm | undocumented_entities 3 -> 2 (one README row) |
| D10-k3-1 | confirm | entry_any 16 -> 15 (16); null (doc_claims census) 0 |
| D10-k3-2 | confirm | untyped_requirements 2 -> 1 (2); numpy null never counted |

## Notes for the V2/V3 lenses and the judge (method, not verdicts)
- k1-10: the behaviour reproduces, but whether the rule fits is open. log-when-unavailable speaks of the device or service the integration connects to, not of another HA entity.
- k1-2, k2-1, k2-8: confirmed against the rule page's example or its consequence rather than a stated requirement. Severity stays low.
- k1-5: the options seam stretches unique-config-entry, which is written for the setup flow. The reauth seam fits reauthentication-flow's wrong_account check better.
- k1-6: severity is borderline between medium and low. The flow offers only existing entities, so the absent-entity case is hard to reach, and an entity that is unavailable while the flow runs may be so only briefly.
- k1-7: the perturbation leaves the unexpected-exception path and the recovery double log in place.
- k2-3, k2-9: each metric keys partly on text (wording or display name), so a fix could game it. Each defect still holds on the delivered key.
- k2-6: a fix also needs translations and snake_case state keys. The untranslated count (35) is separate.
- k3-2: the PyPI stub package for scipy is named `scipy-stubs`, not `types-scipy`.
- Rule pages: developers.home-assistant.io/docs/core/integration-quality-scale/rules/* now redirects (301) to contributors.home-assistant.io/core/quality-scale/<rule>/.
