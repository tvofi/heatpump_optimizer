VERDICT: PART-PASS features-and-golden
head=5f298b3f2dbd50efe0baae95f06e044ea5a18a7f
tree=7a08674684147fe5b1b753b8e69ead27c5d09adb
features_rc=1
golden_rc=0

## FAIL lines (each with 3 following lines)
    |   FAIL D16-s2-01 (note 10b) null control: with no tick queued the cycle writes the action cut at the solve (step 0's displace 2); the tick is what carries the newer step  [([], [('switch', 'turn_on', {'entity_id': 'switch.hp'}), ('mqtt', 'publish', {'topic': 'ecl110/displace/set', 'payload': '9', 'qos': 1, 'retain': False}), ('mqtt', 'publish', {'topic': 'ecl110/command', 'payload': '{"source": "heatpump_optimizer", "reason": "scheduled_update", "timestamp": "2026-01-10T06:16:00+00:00", "command": {"type": "ecl110_control", "heat_pump_on": true, "displace": 9}, "context": {"price": 1.0, "mode"
    |   File "<box>/heatpump_optimizer/custom_components/heatpump_optimizer/early_cutoff.py", line 352, in on_room_event
    |     limit = threshold(inp, now)
    |   File "<box>/heatpump_optimizer/custom_components/heatpump_optimizer/early_cutoff.py", line 288, in threshold
--

## Last 40 lines of features
    | == features
    | tree 7a08674684147fe5b1b753b8e69ead27c5d09adb
    | tests/features.py rc 1 ok 5458 fail 1 1015 s
    |   FAIL D16-s2-01 (note 10b) null control: with no tick queued the cycle writes the action cut at the solve (step 0's displace 2); the tick is what carries the newer step  [([], [('switch', 'turn_on', {'entity_id': 'switch.hp'}), ('mqtt', 'publish', {'topic': 'ecl110/displace/set', 'payload': '9', 'qos': 1, 'retain': False}), ('mqtt', 'publish', {'topic': 'ecl110/command', 'payload': '{"source": "heatpump_optimizer", "reason": "scheduled_update", "timestamp": "2026-01-10T06:16:00+00:00", "command": {"type": "ecl110_control", "heat_pump_on": true, "displace": 9}, "context": {"price": 1.0, "mode"
    |   File "<box>/heatpump_optimizer/custom_components/heatpump_optimizer/early_cutoff.py", line 352, in on_room_event
    |     limit = threshold(inp, now)
    |   File "<box>/heatpump_optimizer/custom_components/heatpump_optimizer/early_cutoff.py", line 288, in threshold
    |     return max(_targets(inp, now)[0], *_planned_room(inp.plan, now, bool(inp.opt_config.zones))) + MARGIN_K
    |                ~~~~~~~~^^^^^^^^^^
    |   File "<box>/heatpump_optimizer/custom_components/heatpump_optimizer/early_cutoff.py", line 278, in _targets
    |     for own in zone_configs(inp.opt_config) or (inp.opt_config,)]
    |                ~~~~~~~~~~~~^^^^^^^^^^^^^^^^
    |   File "<box>/heatpump_optimizer/custom_components/heatpump_optimizer/zone_solver.py", line 210, in zone_configs
    |     own = tuple(replace(config, **_zone_fields(config, zone, entry)) for zone, entry in zip(config.zones, _entries(config)))
    |                                                                                                           ~~~~~~~~^^^^^^^^
    |   File "<box>/heatpump_optimizer/custom_components/heatpump_optimizer/zone_solver.py", line 150, in _entries
    |     if config.zone_bands:
    |        ^^^^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'zone_bands'
    | features_rc=1

DONE
