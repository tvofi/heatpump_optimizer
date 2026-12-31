# D10-s2: Gold rules, round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Scope: D10.M1 and D10.M2 over the 21 Gold rows. Counts only; no timing is claimed.

## Method

rule pages and tiers.json read from raw.githubusercontent.com/home-assistant/developers.home-assistant (the source of the blocked host), 21 of 21 pages HTTP 200. The host developers.home-assistant.io itself was not tried. Each rule got one executed check. Entities were registered through the real `async_setup_entry` of the six platforms, first with the merged golden scenarios (84), then with the options that add the eight conditional ones (92).

## Tier table

| Rule | Tier | Status | Evidence command | Result |
|---|---|---|---|---|
| devices | gold | done | `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/entity_census.py` | 92 of 92 entities carry device_info, 1 device id; entry_type service, manufacturer, model, sw_version, configuration_url set |
| diagnostics | gold | done | `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/diagnostics_drive.py` | 0 planted markers in the output for location (solar and home), token, name and presence ids, in data, options and both; 14 with redaction emptied |
| discovery | gold | exempt | `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/static_rules.py` | 0 discovery imports, 0 manifest discovery keys; reason holds |
| discovery-update-info | gold | exempt | `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/static_rules.py` | same basis; reason holds |
| docs-data-update | gold | done | `sed -n 47,75p docs/how-it-works.md` | interval stated (30 min, equal to DEFAULT_OPTIMIZATION_INTERVAL=30), sources and staleness limits listed |
| docs-examples | gold | done | `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/static_rules.py` | 5 blueprints, 0 unlinked, 0 dead links |
| docs-known-limitations | gold | done | `sed -n 258,307p README.md` | section present, 10 limitations |
| docs-supported-devices | gold | done | `sed -n 232,256p README.md` | control paths listed; unsupported cases stated (cooling, on/off compressor for frequency control) |
| docs-supported-functions | gold | done | `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/static_rules.py` | 84 default entities: 0 without a table row in the default set, 0 unit, 0 Diagnostic, 0 disabled-list mismatches; the conditional ones named in prose; 18 services, 0 undocumented |
| docs-troubleshooting | gold | done | `sed -n 936,1047p README.md` | section present: 7 symptoms and 59 repair notices |
| docs-use-cases | gold | done | `sed -n 198,230p README.md` | minimal setups and worked automations |
| dynamic-devices | gold | exempt | `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/static_rules.py` | 0 device-registry create/remove/update sites; reason holds |
| entity-category | gold | done | `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/entity_census.py` | 92 examined: 27 diagnostic, 2 config, 63 primary; the 84 default ones agree with their README rows |
| entity-device-class | gold | done | `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/entity_census.py` | 92 examined: every measured quantity without a device class (rolling kWh, rolling money, unit price, ratios) is a pair Home Assistant refuses or a dimensionless figure, reason in code |
| entity-disabled-by-default | gold | done | `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/entity_census.py` | 20 of 84 disabled on the default set, 21 of 92 with every conditional entity; equal to the README list |
| entity-translations | gold | done | `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/entity_census.py` | 0 of 92 without translation_key, 0 names missing in da, de, en, fi, nb, sv |
| exception-translations | gold | done | `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/static_rules.py` | 40 raise sites, 0 keyless, 0 literal keys missing, 0 catalogue gaps in 6 languages |
| icon-translations | gold | done | `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/entity_census.py` | 0 _attr_icon pins, 0 entities without icon and device class, 0 orphan rows once the conditional entities are registered |
| reconfiguration-flow | gold | done | `grep -n "async def async_step_reconfigure" custom_components/heatpump_optimizer/config_flow.py` | step present; known open D10-s2-01 (register) limits it and is not re-reported |
| repair-issues | gold | todo | `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/repairs_lifecycle.py` | 6 of 6 persistent notices outlive the deleted entry; 3 outlive the feature they describe (D10-s2-01, D10-s2-02 below) |
| stale-devices | gold | exempt | `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/static_rules.py` | 0 removal sites, one device per entry; reason holds |

No `todo` rule needs a newer Home Assistant API than the `hacs.json` floor, 2025.6.0. The draft register is `quality_scale.draft.yaml`: one row changes, repair-issues, from done to todo.

## Findings

### D10-s2-01 (medium, N-uncleared-issue): Persistent repair notices outlive the config entry they describe

After an entry is unloaded and removed, all 6 persistent repair notices it raised are still in the issue registry, and nothing is left that could clear them.

issues.release keeps persistent notices at unload because their fact is in a store or the configuration, and drops the holder; async_remove_entry deletes that store and configuration but clears only the set-up check repairs. The rule asks for repairs the user can act on; this one names an installation that is gone. Fails Q2 of D10-criteria.

- Command: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/repairs_lifecycle.py`
- Value: 6 (exact). Perturbed: 0. after async_remove_entry, clear each persistent notice through issues.clear_issue (in memory, printed as persistent_after_removal_perturbed).
- Metric: persistent (domain, issue_id) rows left in the issue registry after unload and async_remove_entry of the entry that raised them.
- Property: A repair notice an entry raised does not outlive that entry, while a notice another entry still holds stays.
- Seams: `grep -nE 'persistent=True' custom_components/heatpump_optimizer/*.py`
- Fix scope: async_remove_entry clears the entry's persistent notices; the holder must be known at removal, also after a restart restored the notice without one, and a notice another entry holds stays.

### D10-s2-02 (medium, N-uncleared-issue): Three persistent repairs stay up after the feature they describe is switched off

With disinfection turned off, or the power entity removed, the disinfection-unreachable, disinfection-unverified and efficiency-dropped notices are still up after a reload and 5 cycles.

The only clears are a tank reading at disinfection temperature and an efficiency sample. Turning the cycle off runs _close_disabled, which clears neither notice; the unverified notice is raised only where no tank sensor exists, so without one its clear cannot run at all. Without a power reading _observe_cop_health is not reached. _observe_frequency states and implements the opposite for freq_watchdog, the control here. Resembles D10-s2-01 of this report but the entry lives on. Fails Q2 of D10-criteria.

- Command: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/repairs_lifecycle.py`
- Value: 3 (exact). Perturbed: 1. legionella._close_disabled also calls clear_unverified_issue and clear_unreachable_issue (patched in memory); the efficiency notice remains.
- Metric: persistent notices of 5 tested still in the registry after their option is off, the entry reloaded and 5 input cycles run.
- Property: A persistent notice about a feature is withdrawn when the user turns that feature off or removes the entity it reads.
- Seams: `grep -nE 'persistent=True' custom_components/heatpump_optimizer/*.py`
- Fix scope: Clear the two disinfection notices where the cycle is inactive or hot water is off, and the efficiency notice where no power or heat reading is configured.

Limits: the registry is the test stub, so the survival of a persistent notice across a Home Assistant restart was not executed. In D10-s2-02 the frequency latch is carried over by hand where production restores it from its store; that affects only the control. The unreachable notice also clears if the tank happens to reach disinfection temperature with the cycle off.

## Non-findings

- devices holds (done): 92 of 92 entities carry device_info, 1 device id; entry_type service, manufacturer, model, sw_version, configuration_url set (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/entity_census.py`)
- diagnostics holds (done): 0 planted markers in the output for location (solar and home), token, name and presence ids, in data, options and both; 14 with redaction emptied (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/diagnostics_drive.py`)
- discovery holds (exempt): 0 discovery imports, 0 manifest discovery keys; reason holds (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/static_rules.py`)
- discovery-update-info holds (exempt): same basis; reason holds (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/static_rules.py`)
- docs-data-update holds (done): interval stated (30 min, equal to DEFAULT_OPTIMIZATION_INTERVAL=30), sources and staleness limits listed (`sed -n 47,75p docs/how-it-works.md`)
- docs-examples holds (done): 5 blueprints, 0 unlinked, 0 dead links (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/static_rules.py`)
- docs-known-limitations holds (done): section present, 10 limitations (`sed -n 258,307p README.md`)
- docs-supported-devices holds (done): control paths listed; unsupported cases stated (cooling, on/off compressor for frequency control) (`sed -n 232,256p README.md`)
- docs-supported-functions holds (done): 84 default entities: 0 without a table row in the default set, 0 unit, 0 Diagnostic, 0 disabled-list mismatches; the conditional ones named in prose; 18 services, 0 undocumented (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/static_rules.py`)
- docs-troubleshooting holds (done): section present: 7 symptoms and 59 repair notices (`sed -n 936,1047p README.md`)
- docs-use-cases holds (done): minimal setups and worked automations (`sed -n 198,230p README.md`)
- dynamic-devices holds (exempt): 0 device-registry create/remove/update sites; reason holds (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/static_rules.py`)
- entity-category holds (done): 92 examined: 27 diagnostic, 2 config, 63 primary; the 84 default ones agree with their README rows (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/entity_census.py`)
- entity-device-class holds (done): 92 examined: every measured quantity without a device class (rolling kWh, rolling money, unit price, ratios) is a pair Home Assistant refuses or a dimensionless figure, reason in code (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/entity_census.py`)
- entity-disabled-by-default holds (done): 20 of 84 disabled on the default set, 21 of 92 with every conditional entity; equal to the README list (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/entity_census.py`)
- entity-translations holds (done): 0 of 92 without translation_key, 0 names missing in da, de, en, fi, nb, sv (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/entity_census.py`)
- exception-translations holds (done): 40 raise sites, 0 keyless, 0 literal keys missing, 0 catalogue gaps in 6 languages (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/static_rules.py`)
- icon-translations holds (done): 0 _attr_icon pins, 0 entities without icon and device class, 0 orphan rows once the conditional entities are registered (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/entity_census.py`)
- reconfiguration-flow holds (done): step present; known open D10-s2-01 (register) limits it and is not re-reported (`grep -n "async def async_step_reconfigure" custom_components/heatpump_optimizer/config_flow.py`)
- stale-devices holds (exempt): 0 removal sites, one device per entry; reason holds (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/static_rules.py`)
- Every exception site, dynamic keys included, carries translation_domain and translation_key (tests/doc_claims.py in a clean copy of the baseline); the one failing check is the comment ratchet, refused because that copy has no git history to compare with: 492 of 493 ok (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 tests/doc_claims.py`)
- known open D10-s2-01 (register): not re-measured here; async_step_reconfigure exists: 1 definition (`grep -n "async def async_step_reconfigure" custom_components/heatpump_optimizer/config_flow.py`)
- Control: freq_watchdog and grid_fee_sign are withdrawn when their option is corrected: 0 of 2 left (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/repairs_lifecycle.py`)
- No gold rule lacks a row, no row lacks a rule, no row reads todo, every exempt row has a comment: 0, 0, 0, 0 (`PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s2/static_rules.py`)
- Lead closed: docs/how-it-works.md links ../dev/archive/backlog.md, absent only from the export; present in the baseline tree: 1 blob (`git ls-tree 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 dev/archive/backlog.md`)
- Lead closed: five ._*.py AppleDouble files are in the export only, not in git; they make tests/doc_claims.py fail to decode there: 0 (`git ls-tree -r --name-only 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 | grep -c "/\._"`)

## Leads

- unknown: README.md, conditional entities: README names Slab Temperature, Upper Floor; the entity is named Slab Temperature, Upper Floor (Estimated)

## Unfinished

Nothing.

## Exposure

README.md and docs/ were read for the docs-* rules
