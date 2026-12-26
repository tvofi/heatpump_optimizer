VERDICT: INCOMPLETE (after entities)

head=1482198b4657f1c12480ac8984bd4d99700bf03b
base=bb113e71a625d0147772f1ef50977e09192b802e
tree=8bb307b691d814a7d6b5427824180838bf23b956
repo versions: 11.3.0

steps (name rc seconds):
features_cycle	0	7
features_actuation	0	103
ledger_check	0	5
mutant_driver_anchors	0	2
entities	1	1255

FAIL excerpts (each log's FAIL line with 3 lines after, then last 40 lines):
--- entities
    | 1304:Traceback (most recent call last):
    | 1305-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1306-    await save()
    | 1307-          ~~~~^^
    | --
    | 1348:Traceback (most recent call last):
    | 1349-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1350-    await save()
    | 1351-          ~~~~^^
    | --
    | 1360:Traceback (most recent call last):
    | 1361-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1362-    await save()
    | 1363-          ~~~~^^
    | --
    | 1372:Traceback (most recent call last):
    | 1373-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1374-    await save()
    | 1375-          ~~~~^^
    | --
    | 1384:Traceback (most recent call last):
    | 1385-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1386-    await save()
    | 1387-          ~~~~^^
    | --
    | 1396:Traceback (most recent call last):
    | 1397-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1398-    await save()
    | 1399-          ~~~~^^
    | --
    | 1411:Traceback (most recent call last):
    | 1412-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1413-    await save()
    | 1414-          ~~~~^^
    | --
    | 1423:Traceback (most recent call last):
    | 1424-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1425-    await save()
    | 1426-          ~~~~^^
    | --
    | 1435:Traceback (most recent call last):
    | 1436-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1437-    await save()
    | 1438-          ~~~~^^
    | --
    | 1447:Traceback (most recent call last):
    | 1448-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1449-    await save()
    | 1450-          ~~~~^^
    | --
    | 1459:Traceback (most recent call last):
    | 1460-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1461-    await save()
    | 1462-          ~~~~^^
    | --
    | 1471:Traceback (most recent call last):
    | 1472-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1473-    await save()
    | 1474-          ~~~~^^
    | --
    | 1483:Traceback (most recent call last):
    | 1484-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1485-    await save()
    | 1486-          ~~~~^^
    | --
    | 1495:Traceback (most recent call last):
    | 1496-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1497-    await save()
    | 1498-          ~~~~^^
    | --
    | 1507:Traceback (most recent call last):
    | 1508-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1509-    await save()
    | 1510-          ~~~~^^
    | --
    | 1519:Traceback (most recent call last):
    | 1520-  File "<box>/head/custom_components/heatpump_optimizer/store.py", line 1130, in save_held
    | 1521-    await save()
    | 1522-          ~~~~^^
    last 40:
    |   ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
    |   ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
    |   ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
    |   ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
    |   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 
    | -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    |   ok   R11 N-confounded-learner barrier: the census returns 331 seams (consumer arm 142, mutator arm 119, tripwire 141), its preconditions hold, and every seam is dispositioned with its guard deciding a branch
    |   ok   R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam
    |   ok   R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse
    |   ok   R11 N-confounded-learner guard binding (#4568): gutting heat_loss_refit's settle filter alone refuses it, and a token matching two branch tests refuses guard-ambiguous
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
    | 1 of 3400 ENTITY CHECKS FAILED
