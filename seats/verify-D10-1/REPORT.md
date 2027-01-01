# verify-D10-1: audit round 13, dimension D10, ten findings

Every finder number and perturbation was re-run on this box and reproduced. Home Assistant's live rule pages could not be read here (network policy), so 71, 72, 75, 76 and 77 rest on the finder's wording of the rule; 74 does in part.

No two of the ten are the same fault. 02 and 74 both touch reauthentication, at different ends.

| id | vote | severity | value |
|---|---|---|---|
| D10-s1-01 | verify | low | 48 |
| D10-s1-02 | verify | medium | 2 |
| D10-s1-71 | weaken | low | 2 |
| D10-s1-72 | verify | low | 1 |
| D10-s1-73 | refute | low | 0 |
| D10-s1-74 | weaken | low | 1 |
| D10-s1-75 | weaken | low | 2 |
| D10-s1-76 | verify | low | 2 |
| D10-s1-77 | verify | low | 2 |
| D10-s1-78 | verify | low | 1 |

## D10-s1-01: verify, low

- **value**: 48
- **metric_definition**: WARNING+ records over 48 coordinator pump steps (_async_drive_pumps) while the pump's switch call raises and its state stays readable
- **method**: h01_pump_flood.py drives the coordinator's own step, not circulation.command. load1 0.75-2.8, thread_factor 1.00; a count, so contention does not move it.
- **reproduced**: 48 (dhw), 48 (space); perturbed 1 and 1; control 0; the stated direction holds
- **independent_value**: 48 (47 above the one record the condition earns)
- **attacks**: N=1/12/48 gives 1/12/48 records of one identical text: linear, no spacing. Null controls: an answering pump 0; an UNAVAILABLE pump 0 (delivers_to skips the call), so the flood needs a device whose state is readable while its service call fails. That narrows the claim: the plain outage the rule is named for is silent, not flooded. The house does nothing wrong, the retry is wanted; a reader of the log gets up to 48 equal lines a day at the default interval. The sister sites reproduce too: return_heating 48 of 48 (outage.py), _not_held 48 over 4 texts (retry_log.py), and RETRY_MINUTES=5 never spaces a 30-minute cycle. The allow list in tests/entities.py excuses command as an event, which the measurement contradicts.
- **reachable**: yes: coordinator step tail, every cycle; async_call raising HomeAssistantError is ordinary in real HA
- **class**: N-log-flood
- **seam_rule_enumerates**: yes for its three files: 4 hits, the 3 claimed sites plus supply_hold.py:243; the barrier in tests/entities.py is what covers the rest of the package

## D10-s1-02: verify, medium

- **value**: 2
- **metric_definition**: of the 2 reply shapes pyTibber 0.41.0 itself maps to InvalidLoginError (UNAUTHENTICATED on HTTP 200 and on 400), those that start no reauthentication over 11 fetch cycles
- **method**: h02_auth.py counts entry.async_start_reauth calls over 11 _fetch_tibber_prices cycles; pyTibber's response_handler.py read from its PyPI wheel. load1 0.75-2.8, thread_factor 1.00; a count, so contention does not move it.
- **reproduced**: 2 of 4; perturbed (401) 0; control 503 0; flow_disagrees 1
- **independent_value**: 2 of 2
- **attacks**: 200 and 400: 0 reauth starts, UpdateFailed 11 of 11; 401 and 403: 1 start each; null controls 429 and 503: 0. The pyTibber claim holds: InvalidLoginError is raised for UNAUTHENTICATED on exactly 200 and 400, and 401/403 are not codes it knows (they fall to 'Unexpected HTTP status'). That is evidence, not proof, that the live API refuses with the two shapes this integration misses; Tibber's live reply was not observed, as the finder says. What the house meets: a revoked or expired token first runs on the last published prices with the stale-price repair shown, then the update fails every cycle and the optimizer stops planning, and nothing names the token. What stops it today: nothing but the user guessing; for 400 the flow also answers cannot_connect, so even a retyped bad token is misdescribed. Medium, not high: rare, visible as a failure, and it heals once a good token is given.
- **reachable**: yes: first refresh and every steady refresh; ConfigEntryAuthFailed and async_start_reauth are FAITHFUL or contracted in tests/ha_contract.py
- **class**: new
- **seam_rule_enumerates**: no: 4 hits, but it misses config_flow.py:444 ('"errors" not in data'), the flow's own classifier, and the bare 'status != 200' branches (price_model.py:1064, 1079) through which the 400 shape falls

## D10-s1-71: weaken, low

- **value**: 2
- **metric_definition**: flow screens that let the user set optimization_interval, with Tibber POSTs per day at both ends of its range
- **method**: h7x_rules.py section 71 counts POSTs over 6 real _async_update_data calls at 10, 30 and 120 minutes. load1 0.75-2.8, thread_factor 1.00; a count, so contention does not move it.
- **reproduced**: 2; perturbed 0; update_interval follows the option 1
- **independent_value**: 2 screens; 144 / 48 / 12 posts per day at 10 / 30 / 120 min
- **attacks**: The live rule page could not be read from this box (contributors.home-assistant.io is refused by its network policy): the wording is the finder's, unchecked here. The mechanism holds: one POST per cycle, so the option does set a cloud polling rate. Its reach is small: 144 posts/day at the 10-minute minimum, 48 at the default, 12 at 120, and the selector admits nothing outside 10-120. (Failing fetches were used; pull_prices has no cache in front of it, so a successful cycle posts at least once as well.) The same number is the planning and actuation cadence, a working documented feature, so removing it from the flows takes function away. The house does nothing wrong. What is left is a register row reading a bare done: low, hygiene. The better fix is to fetch prices on a fixed cadence of its own, or to record the deviation in quality_scale.yaml.
- **reachable**: yes: both flows in real HA
- **class**: I5
- **seam_rule_enumerates**: no: it is the harness itself with the two screens written in. My sweep of _OPTION_FIELDS for interval-like keys finds this one as the only option that sets update_interval

## D10-s1-72: verify, low

- **value**: 1
- **metric_definition**: whether the schema of async_step_user asks for name, and whether the entry title follows it
- **method**: h7x_rules.py section 72 reads the form's schema, then completes an entity-priced flow with the name Cabin. load1 0.75-2.8, thread_factor 1.00; a count, so contention does not move it.
- **reproduced**: 1; perturbed 0
- **independent_value**: 1 (title follows the name: 1)
- **attacks**: The live rule page could not be read from this box (contributors.home-assistant.io is refused by its network policy): the wording is the finder's, unchecked here. The field is there, required and prefilled with 'Heat Pump Optimizer', and it becomes the entry title, which is what tells two entries apart. Nobody is harmed: one prefilled box. Hygiene only. Of the two repairs, recording the deviation costs no function.
- **reachable**: yes: first setup screen
- **class**: I5
- **seam_rule_enumerates**: no: it is the harness, which checks this one screen; the phenomenon has only this seam

## D10-s1-73: refute, low

- **value**: 0
- **metric_definition**: settings whose storage place breaks the tree's rule (data holds only what no options page edits), or whose place changes what the integration reads
- **method**: h7x_rules.py section 73 looks up every DATA_ONLY key and price_entity among the options pages, and compares EntryConfig under both placements. load1 0.75-2.8, thread_factor 1.00; a count, so contention does not move it.
- **reproduced**: 1; perturbed 0 (the perturbation only moves the key)
- **independent_value**: 0 misplaced; 0 read differences
- **attacks**: The finder's 1 reproduces but does not measure a fault. price_entity is edited on the options page 'entities' (1 page); each of the four DATA_ONLY keys is edited on 0. Options is therefore its one right place by the rule written at entry_config.py:624, which tests/config_flow_steps.py guards. Keys held in both places: 0. EntryConfig read from either placement is identical: 0 differences. The proposed fix, adding it to DATA_ONLY, would put a setting the options flow edits into ConfigEntry.data, which is the registered class N-entry-data-placement itself. It is also no odd one out: 66 entity ids are editable in options and all are stored there. Nothing a household or a developer meets.
- **reachable**: yes, the storage is real, but it has no consequence
- **class**: N-entry-data-placement (the fix would create it; the tree does not show it)
- **seam_rule_enumerates**: no: it is the harness, which checks one key

## D10-s1-74: weaken, low

- **value**: 1
- **metric_definition**: reauth submissions with another account's token that are accepted, beside what the finder's mismatch rule does to the same account's new token
- **method**: h74_reauth.py submits a rotated token of the same viewer and a token of another viewer, shipped and under the finder's rule; --real-ha runs ConfigFlow of Home Assistant 2026.12.4. load1 0.75-2.8, thread_factor 1.00; a count, so contention does not move it.
- **reproduced**: 1 (and fallback 1); perturbed 0
- **independent_value**: 1 of 1 other-account tokens accepted; the finder's rule also refuses 1 of 1 same-account tokens
- **attacks**: Part one holds: another account's token is accepted and the unique id rewritten; the query is { viewer { name } } and the answer's name is thrown away. But the finder's perturbation refuses the SAME account's rotated token too (wrong_account for both), because the identity is a hash of the token: aborting on that mismatch would break every legitimate reauthentication. Only a fetched account id can separate the two. Part two, the entries[0] fallback, is not reachable in reauth in real HA: async_step_reauth takes _get_reauth_entry when it exists, real HA has it, async_start_reauth always sets entry_id, and a missing one raises KeyError there. The harness reached it by calling _entry_from_context directly with a context real HA does not make. What the house does wrong: it plans on another home's prices, only after its owner pasted another account's token on purpose or by mistake, and it is undone by pasting the right one. Hence low. The rule page could not be read here.
- **reachable**: part one yes; part two (the fallback) no, only by direct call
- **class**: new
- **seam_rule_enumerates**: no: it is the harness, with the two sites written in

## D10-s1-75: weaken, low

- **value**: 2
- **metric_definition**: shape departures of services.async_register_services itself (name, @callback), beside the services registered by async_setup with no config entry
- **method**: h7x_rules.py section 75 runs async_setup on an empty install and counts registrations and the thread they run on. load1 0.75-2.8, thread_factor 1.00; a count, so contention does not move it.
- **reproduced**: 3; perturbed 0
- **independent_value**: 2 (18 of 18 services registered without an entry)
- **attacks**: The live rule page could not be read from this box (contributors.home-assistant.io is refused by its network policy): the wording is the finder's, unchecked here. The function the rule exists for is met: 18 of 18 services are registered before any entry exists, all on the event loop's thread. The title is wrong on one point: async_register_services is a plain def, not async. The third violation counted, the coroutine wrapper in __init__.py, is there so the services module is imported off the event loop (#525); making it synchronous, as the perturbation does, would bring that blocking import back. That leaves a name and a decorator on one function: 2, not 3. No consequence for a house; hygiene for a developer.
- **reachable**: yes, but without consequence
- **class**: I5
- **seam_rule_enumerates**: no: it is the harness; the phenomenon has only this seam

## D10-s1-76: verify, low

- **value**: 2
- **metric_definition**: manifest requirements without '==', beside whether pip resolves an exact numpy pin under Home Assistant's own package_constraints.txt at the hacs.json floor and at 2026.12.4
- **method**: h7x_rules.py section 76 and h76_pins.sh (pip --dry-run under the constraints files of Home Assistant 2025.6.0 and 2026.12.4). load1 0.75-2.8, thread_factor 1.00; a count, so contention does not move it.
- **reproduced**: 2; perturbed 0
- **independent_value**: 2; exact numpy pins resolving on both releases: 0 of 3; ranges: 2 of 2
- **attacks**: The live rule page could not be read from this box (contributors.home-assistant.io is refused by its network policy): the wording is the finder's, unchecked here. The 2 stands, and so does the finding's documented-deviation half. Its other half must not be built: Home Assistant pins numpy 2.2.2 at the floor and 2.3.2 at 2026.12.4, so none of the exact pins tried (2.2.6, 2.3.2, 2.5.5) resolves on both, and no exact pin can. The perturbation's own numpy==2.5.5 resolves on neither: shipped, it would stop the integration loading. The ranges resolve on both. Only numpy is constrained by Home Assistant; scipy is not. So the fix is a comment in quality_scale.yaml, nothing in the manifest.
- **reachable**: yes: real HA installs requirements under that constraints file
- **class**: I5
- **seam_rule_enumerates**: yes: it walks every entry of manifest requirements

## D10-s1-77: verify, low

- **value**: 2
- **metric_definition**: entities whose unique_id suffix carries their platform's name as its own underscore-separated word, less feature nouns
- **method**: h7x_rules.py section 77 sets up all six platforms and splits each suffix into words. load1 0.75-2.8, thread_factor 1.00; a count, so contention does not move it.
- **reproduced**: 2 of 87; perturbed 0
- **independent_value**: 3 by the looser rule, 2 after the feature noun
- **attacks**: The live rule page could not be read from this box (contributors.home-assistant.io is refused by its network policy): the wording is the finder's, unchecked here. My looser rule finds 3 of 87: climate, optimizer_switch and sensor_gap_advisor; the last names missing-sensor advice, so 2 as claimed. Collisions: 0 of 87. Nobody meets a unique id; renaming one without a registry migration would orphan the user's entity and its history, so the repair carries more risk than the fault. Recording the exception is the right size.
- **reachable**: yes: the ids are in real registries, which is why the rename is risky
- **class**: I5
- **seam_rule_enumerates**: yes: it instantiates every entity of every platform

## D10-s1-78: verify, low

- **value**: 1
- **metric_definition**: environments with homeassistant-stubs beside homeassistant that check_pins accepts, with typing_ruler.py --mypy's own exit code in the lock's environment and in that one
- **method**: h78_stubs.sh runs the ruler's entry point in the CI lock's environment (--require-hashes --no-deps), the same plus homeassistant-stubs 2026.9.3, and the finder's stub-dropped copy; three parallel tree copies. load1 0.75-2.8, thread_factor 1.00; a count, so contention does not move it.
- **reproduced**: 1; mypy errors 29 -> 0 under drop-shadow-stubs; reject-shadow-stubs 0
- **independent_value**: 1 (exit 1 against exit 0)
- **attacks**: Lock environment: exit 0, 10 of 10 checks pass. With the stubs: check_pins passes, then 29 errors and exit 1. The finder's dropped copy: exit 0. The fault fails loud, never silent: a shadowed environment goes red on a clean tree, and no false green was seen. CI installs the lock, which names no homeassistant-stubs (0), so only a hand-made local environment meets it, and costs a developer the time to find out why. The gap is in the instrument and the only file to change is tests/typing_ruler.py (check_pins asks for versions of named packages and lists no installed *-stubs). My first runs exited 1 everywhere because this box's baseline copy carries macOS '._*.py' files that count_suppressions cannot decode; they are not repository code, and I removed them from my scratch copies only.
- **reachable**: developer machines only; not in CI and not in a house
- **class**: I3
- **seam_rule_enumerates**: no: it is the harness; the one seam is check_pins
