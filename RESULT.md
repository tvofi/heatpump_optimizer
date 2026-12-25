# RESULT: ciproxy-batchc-56c57cc7-entities


head=56c57cc794465176f84a8135b9567afb3fb6c244
main=0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c
merged-tree=ed4a793edf3ef5ab8a82fd1d75dd71ef2c3288eb
rc=0
seconds=1764

## Planned commands
- tests/entities.py (whole): rc=0

## FAIL lines (each with the 3 lines after it)
```
```

## Tracebacks (whole, first 200 lines)
```
    | Traceback (most recent call last):
    |   File "<REPO>/custom_components/heatpump_optimizer/store.py", line 1128, in save_held
    |     await save()
    |           ~~~~^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 787, in <lambda>
    |     coord, "boost state", lambda: _store(coord).async_save(_store_payload(held_for(coord))),
    |                                   ~~~~~~^^^^^^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 739, in _store
    |     f"{DOMAIN}_{coord.entry.entry_id}_boost",
    |                 ^^^^^^^^^^^
    | AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    |   ok   turning the external-heat override on and off moves boost's held flag (#3862)
    |   ok   the external-heat override switch reports block_ignored true once the payload publishes it (#3862)
    |   ok   the switch unique id is prefixed with the entry id
    |   ok   the switch entity is named through its translation key
    |   ok   the switch pins today's object id for new installs
    |   ok   the switch is on while the mode is not off
    |   ok   turning on an already-on optimizer does not stomp the live mode
    |   ok   turning it off reaches the coordinator
    |   ok   the switch is off in mode off
    |   ok   turning on from off selects auto
    |   ok   the switch's mode attribute follows the live mode, not the stale payload's, while a refresh is still in flight (#1683)
    |   ok   the away switch pins today's object id
    |   ok   the away switch is off when the override is off
    |   ok   the DHW boost switch pins today's object id
    |   ok   the space boost switch pins today's object id
    |   ok   the DHW boost switch is named through its translation key
    |   ok   the space boost switch is named through its translation key
    |   ok   both boost switches are off when no overlay is live
    |   ok   turning DHW boost on holds and persists the DHW channel
    |   ok   turning space boost on holds and persists the space channel
    |   ok   turning DHW boost off releases and persists the DHW channel
    |   ok   the block switches pin block_dhw and block_space
    |   ok   the block switches are named Block DHW and Block Space Heating
    |   ok   Block DHW is gated like the DHW boost switch
    |   ok   turning Block DHW on holds the block channel and not the boost
    |   ok   a later DHW boost press clears the DHW block
    |   ok   a later Block DHW press clears the DHW boost
    |   ok   turning Block DHW off releases the block channel
    |   ok   with no coordinator data at all the switch reads the live mode, not crashes
    |   ok   and its extra attributes degrade to empty rather than raising
    |   ok   turning the away switch on reaches the coordinator's away setter
    |   ok   turning it back off reaches the same setter with the opposite flag
    | Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
    | Traceback (most recent call last):
    |   File "<REPO>/custom_components/heatpump_optimizer/store.py", line 1128, in save_held
    |     await save()
    |           ~~~~^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 787, in <lambda>
    |     coord, "boost state", lambda: _store(coord).async_save(_store_payload(held_for(coord))),
    |                                   ~~~~~~^^^^^^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 739, in _store
    |     f"{DOMAIN}_{coord.entry.entry_id}_boost",
    |                 ^^^^^^^^^^^
    | AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    | Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
    | Traceback (most recent call last):
    |   File "<REPO>/custom_components/heatpump_optimizer/store.py", line 1128, in save_held
    |     await save()
    |           ~~~~^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 787, in <lambda>
    |     coord, "boost state", lambda: _store(coord).async_save(_store_payload(held_for(coord))),
    |                                   ~~~~~~^^^^^^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 739, in _store
    |     f"{DOMAIN}_{coord.entry.entry_id}_boost",
    |                 ^^^^^^^^^^^
    | AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    | Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
    | Traceback (most recent call last):
    |   File "<REPO>/custom_components/heatpump_optimizer/store.py", line 1128, in save_held
    |     await save()
    |           ~~~~^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 787, in <lambda>
    |     coord, "boost state", lambda: _store(coord).async_save(_store_payload(held_for(coord))),
    |                                   ~~~~~~^^^^^^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 739, in _store
    |     f"{DOMAIN}_{coord.entry.entry_id}_boost",
    |                 ^^^^^^^^^^^
    | AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    | Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
    | Traceback (most recent call last):
    |   File "<REPO>/custom_components/heatpump_optimizer/store.py", line 1128, in save_held
    |     await save()
    |           ~~~~^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 787, in <lambda>
    |     coord, "boost state", lambda: _store(coord).async_save(_store_payload(held_for(coord))),
    |                                   ~~~~~~^^^^^^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 739, in _store
    |     f"{DOMAIN}_{coord.entry.entry_id}_boost",
    |                 ^^^^^^^^^^^
    | AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    | Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
    | Traceback (most recent call last):
    |   File "<REPO>/custom_components/heatpump_optimizer/store.py", line 1128, in save_held
    |     await save()
    |           ~~~~^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 787, in <lambda>
    |     coord, "boost state", lambda: _store(coord).async_save(_store_payload(held_for(coord))),
    |                                   ~~~~~~^^^^^^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 739, in _store
    |     f"{DOMAIN}_{coord.entry.entry_id}_boost",
    |                 ^^^^^^^^^^^
    | AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    |   ok   every switch turned off shows off at once, while the published payload still says on
    |   ok   and every switch turned back on shows on at once
    |   ok   the action sweep reaches every platform the integration forwards
    | Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
    | Traceback (most recent call last):
    |   File "<REPO>/custom_components/heatpump_optimizer/store.py", line 1128, in save_held
    |     await save()
    |           ~~~~^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 787, in <lambda>
    |     coord, "boost state", lambda: _store(coord).async_save(_store_payload(held_for(coord))),
    |                                   ~~~~~~^^^^^^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 739, in _store
    |     f"{DOMAIN}_{coord.entry.entry_id}_boost",
    |                 ^^^^^^^^^^^
    | AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    | Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
    | Traceback (most recent call last):
    |   File "<REPO>/custom_components/heatpump_optimizer/store.py", line 1128, in save_held
    |     await save()
    |           ~~~~^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 787, in <lambda>
    |     coord, "boost state", lambda: _store(coord).async_save(_store_payload(held_for(coord))),
    |                                   ~~~~~~^^^^^^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 739, in _store
    |     f"{DOMAIN}_{coord.entry.entry_id}_boost",
    |                 ^^^^^^^^^^^
    | AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    | Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
    | Traceback (most recent call last):
    |   File "<REPO>/custom_components/heatpump_optimizer/store.py", line 1128, in save_held
    |     await save()
    |           ~~~~^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 787, in <lambda>
    |     coord, "boost state", lambda: _store(coord).async_save(_store_payload(held_for(coord))),
    |                                   ~~~~~~^^^^^^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 739, in _store
    |     f"{DOMAIN}_{coord.entry.entry_id}_boost",
    |                 ^^^^^^^^^^^
    | AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    | Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
    | Traceback (most recent call last):
    |   File "<REPO>/custom_components/heatpump_optimizer/store.py", line 1128, in save_held
    |     await save()
    |           ~~~~^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 787, in <lambda>
    |     coord, "boost state", lambda: _store(coord).async_save(_store_payload(held_for(coord))),
    |                                   ~~~~~~^^^^^^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 739, in _store
    |     f"{DOMAIN}_{coord.entry.entry_id}_boost",
    |                 ^^^^^^^^^^^
    | AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    | Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
    | Traceback (most recent call last):
    |   File "<REPO>/custom_components/heatpump_optimizer/store.py", line 1128, in save_held
    |     await save()
    |           ~~~~^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 787, in <lambda>
    |     coord, "boost state", lambda: _store(coord).async_save(_store_payload(held_for(coord))),
    |                                   ~~~~~~^^^^^^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 739, in _store
    |     f"{DOMAIN}_{coord.entry.entry_id}_boost",
    |                 ^^^^^^^^^^^
    | AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    | Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
    | Traceback (most recent call last):
    |   File "<REPO>/custom_components/heatpump_optimizer/store.py", line 1128, in save_held
    |     await save()
    |           ~~~~^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 787, in <lambda>
    |     coord, "boost state", lambda: _store(coord).async_save(_store_payload(held_for(coord))),
    |                                   ~~~~~~^^^^^^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 739, in _store
    |     f"{DOMAIN}_{coord.entry.entry_id}_boost",
    |                 ^^^^^^^^^^^
    | AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    | Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
    | Traceback (most recent call last):
    |   File "<REPO>/custom_components/heatpump_optimizer/store.py", line 1128, in save_held
    |     await save()
    |           ~~~~^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 787, in <lambda>
    |     coord, "boost state", lambda: _store(coord).async_save(_store_payload(held_for(coord))),
    |                                   ~~~~~~^^^^^^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 739, in _store
    |     f"{DOMAIN}_{coord.entry.entry_id}_boost",
    |                 ^^^^^^^^^^^
    | AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    | Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
    | Traceback (most recent call last):
    |   File "<REPO>/custom_components/heatpump_optimizer/store.py", line 1128, in save_held
    |     await save()
    |           ~~~~^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 787, in <lambda>
    |     coord, "boost state", lambda: _store(coord).async_save(_store_payload(held_for(coord))),
    |                                   ~~~~~~^^^^^^^
    |   File "<REPO>/custom_components/heatpump_optimizer/boost.py", line 739, in _store
    |     f"{DOMAIN}_{coord.entry.entry_id}_boost",
    |                 ^^^^^^^^^^^
```

## Closing lines of the log (last 40)
```
    |   ok   mutpin: the solar irradiance sensor merges the published solar diagnostics into its attributes, and an empty block adds nothing
    |   ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
    |   ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
    |   ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
    |   ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
    |   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 
    | -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    |   ok   R11 N-confounded-learner barrier: the census returns 330 seams (consumer arm 143, mutator arm 120, tripwire 139), its preconditions hold, and every seam is dispositioned with its guard deciding a branch
    |   ok   R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam
    |   ok   R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse
    | 
    | -- R11-OUTSIDE-SOLAR-FORECAST-SENSOR: registry, age limits and D12 population
    |   ok   pv_forecast_entities is registered in const, age maps, _FLOW_OPTIONAL_ENTITY_KEYS and FACTORY_KEPT
    |   ok   enumerate.py d12-cells lists both absent and present levels for CONF_PV_FORECAST_ENTITIES
    | 
    | -- R12-SEAM-entity-metadata: #4740 and #4768 class sweeps and dr-4 enum checks
    |   ok   HybridSourceSensor and DutyStepSensor pass enum, slug, all-language translation, and ValueError checks (dr-4)
    |   ok   hybrid_source.REASON_UNKNOWN stays 'unknown' while sensor_value maps it to 'availability_unknown'
    |   ok   no entity.*.*.state key is 'unknown' or 'unavailable' in any catalogue or icons.json; freeze_reason.unknown kept (#4740, dr-7)
    |   ok   every sensor (max-config) with °C/°F/K unit declares TEMPERATURE or TEMPERATURE_DELTA (#4740, #4471)
    |   ok   every stateful binary_sensor declares a state icon map in icons.json (#4740, #4474)
    |   ok   learning_reset/finalize buttons are categorised and DebugFinalizeButton default tracks collector (#4740, #4473, #4366)
    |   ok   no two entities share a display name in any catalogue, and device_info.name follows entry.title (#4768, #4364, #4365)
    |   ok   a chosen entry title is shown as typed, and only the default title follows the language (#4365, D8-s2-01)
    | 
    | -- R12-SEAM-dead-state (#4674): test-oracle and dead name-kept symbols absent
    |   ok   const.PLATFORMS is absent from production
    |   ok   __init__._LAZY_ATTRS is absent from production
    |   ok   __init__._lazy is absent from production
    |   ok   __init__.__getattr__ is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._MENU_LABELS is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._TOP_MENU is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._OPTIONAL_ENTITY_KEYS is absent from production
    |   ok   climate.HeatPumpOptimizerClimate._enable_turn_on_off_backwards_compat is absent from production
    |   ok   coordinator.HeatPumpOptimizerCoordinator.dhw_temperature is absent from production
    |   ok   pump_signals.PumpSignals.dhw is absent from production
    |   ok   climate entity keeps TURN_ON and TURN_OFF supported features
    | 
    | ALL 3340 ENTITY CHECKS PASSED
```
VERDICT: PASS
