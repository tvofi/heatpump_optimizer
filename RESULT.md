VERDICT: FAIL
head=9a52198ad6fd68dbfe49eabdbe04ffbf050d1048
target=ciproxy-batchd-9a52198a-suites-a (batch D, feature suites A)
main=771c3df73733c612609bb6238f1ded5aebdfcc47
tree=4e433398cfb80b4d5513d8d50a1dd10d60504f06
planned: features.py, features_plan.py, features_dhw.py, features_actuation.py, features_inputs.py

## commands
features.py rc=1 seconds=875
features_plan.py rc=0 seconds=971
features_dhw.py rc=0 seconds=96
features_actuation.py rc=0 seconds=82
features_inputs.py rc=0 seconds=61

## FAIL lines and failing output
    | features.py: 107:Traceback (most recent call last):
    | features.py: 108-  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 5711, in async_run_optimization
    | features.py: 109-    raise RuntimeError(
    | features.py: 110-        f"solver returned a failed plan: {result.status}"
    | features.py: --
    | features.py: 504:Traceback (most recent call last):
    | features.py: 505-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 506-    await save()
    | features.py: 507-          ~~~~^^
    | features.py: --
    | features.py: 818:Traceback (most recent call last):
    | features.py: 819-  File "<repo>/custom_components/heatpump_optimizer/sysid.py", line 2300, in _finish
    | features.py: 820-    self.result = self.identify_slab()
    | features.py: 821-                  ~~~~~~~~~~~~~~~~~~^^
    | features.py: --
    | features.py: 2434:Traceback (most recent call last):
    | features.py: 2435-  File "<repo>/custom_components/heatpump_optimizer/ledger.py", line 1192, in roll_receipts
    | features.py: 2436-    kept[month] = freeze(month)
    | features.py: 2437-                  ~~~~~~^^^^^^^
    | features.py: --
    | features.py: 2519:Traceback (most recent call last):
    | features.py: 2520-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 2521-    await save()
    | features.py: 2522-  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 7460, in save
    | features.py: --
    | features.py: 2572:Traceback (most recent call last):
    | features.py: 2573-  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 5669, in async_run_optimization
    | features.py: 2574-    record = self._solve_record(solve_now, horizon)
    | features.py: 2575-  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 5570, in _solve_record
    | features.py: --
    | features.py: 2630:Traceback (most recent call last):
    | features.py: 2631-  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 5654, in async_run_optimization
    | features.py: 2632-    horizon = self._forecast_arrays(now)
    | features.py: 2633-  File "<repo>/tests/features.py", line 28897, in _g_boom
    | features.py: --
    | features.py: 4180:Traceback (most recent call last):
    | features.py: 4181-  File "<repo>/custom_components/heatpump_optimizer/heat_curve.py", line 277, in publish_ecl110_topics
    | features.py: 4182-    await hass.services.async_call(
    | features.py: 4183-    ...<9 lines>...
    | features.py: --
    | features.py: 4190:Traceback (most recent call last):
    | features.py: 4191-  File "<repo>/custom_components/heatpump_optimizer/heat_curve.py", line 300, in publish_ecl110_topics
    | features.py: 4192-    await hass.services.async_call(
    | features.py: 4193-    ...<9 lines>...
    | features.py: --
    | features.py: 4211:Traceback (most recent call last):
    | features.py: 4212-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 4213-    await save()
    | features.py: 4214-  File "<repo>/tests/features.py", line 44808, in _ghc_store_gone
    | features.py: --
    | features.py: 4956:Traceback (most recent call last):
    | features.py: 4957-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 4958-    await save()
    | features.py: 4959-  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 7418, in save
    | features.py: --
    | features.py: 5045:Traceback (most recent call last):
    | features.py: 5046-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 5047-    await save()
    | features.py: 5048-  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 4511, in save
    | features.py: --
    | features.py: 5129:Traceback (most recent call last):
    | features.py: 5130-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 5131-    await save()
    | features.py: 5132-  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 7375, in save
    | features.py: --
    | features.py: 5137:Traceback (most recent call last):
    | features.py: 5138-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 5139-    await save()
    | features.py: 5140-  File "<repo>/tests/features.py", line 57734, in async_save
    | features.py: --
    | features.py: 5144:Traceback (most recent call last):
    | features.py: 5145-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 5146-    await save()
    | features.py: 5147-  File "<repo>/tests/features.py", line 57734, in async_save
    | features.py: --
    | features.py: 5151:Traceback (most recent call last):
    | features.py: 5152-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 5153-    await save()
    | features.py: 5154-  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 7499, in save
    | features.py: --
    | features.py: 5242:Traceback (most recent call last):
    | features.py: 5243-  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 5692, in async_run_optimization
    | features.py: 5244-    result = await _await_optimize(
    | features.py: 5245-             ^^^^^^^^^^^^^^^^^^^^^^
    | features.py: --
    | features.py: 5257:Traceback (most recent call last):
    | features.py: 5258-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 5259-    await save()
    | features.py: 5260-  File "<repo>/tests/features.py", line 59424, in async_save
    | features.py: --
    | features.py: 5271:Traceback (most recent call last):
    | features.py: 5272-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 5273-    await save()
    | features.py: 5274-  File "<repo>/tests/features.py", line 59628, in async_save
    | features.py: --
    | features.py: 5312:Traceback (most recent call last):
    | features.py: 5313-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 5314-    await save()
    | features.py: 5315-  File "<repo>/custom_components/heatpump_optimizer/dhw_learning.py", line 591, in save
    | features.py: --
    | features.py: 5323:Traceback (most recent call last):
    | features.py: 5324-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 5325-    await save()
    | features.py: 5326-  File "<repo>/custom_components/heatpump_optimizer/dhw_learning.py", line 607, in save
    | features.py: --
    | features.py: 5338:Traceback (most recent call last):
    | features.py: 5339-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 5340-    await save()
    | features.py: 5341-  File "<repo>/tests/features.py", line 60355, in async_save
    | features.py: --
    | features.py: 5918:Traceback (most recent call last):
    | features.py: 5919-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 5920-    await save()
    | features.py: 5921-  File "<repo>/tests/features.py", line 68811, in async_save
    | features.py: --
    | features.py: 5979:Traceback (most recent call last):
    | features.py: 5980-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | features.py: 5981-    await save()
    | features.py: 5982-  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 4510, in save
    | features.py: --
    | features.py: 6772:Traceback (most recent call last):
    | features.py: 6773-  File "<repo>/tests/features.py", line 84257, in <module>
    | features.py: 6774-    _ec_hot = _ec_fire(22.0)
    | features.py: 6775-  File "<repo>/tests/features.py", line 84223, in _ec_fire
    | features.py tail:   ok   the model spends a measured heat output instead of inferring one from the draw, and None is byte-identical to omitting it
    | features.py tail:   ok   the two-zone step spends it too, on the same rule (null control: None byte-identical to omitting it)
    | features.py tail:   ok   a planted 15 L/min over a 5 K drop reaches the house heat-loss replay as 5.22 kW
    | features.py tail:   ok   and the lower-floor replay, which is the two-zone step's own learner
    | features.py tail:   ok   observe_water folds the SUPPLY reading (45.0), not the return (40.0), into the flow-bias holder
    | features.py tail:   ok   a stale, negative, unreadable, unknown-unit, hot-water or nothing-commanded interval reaches no learner input (null controls: 20 min old, the hot water at zero, a power entity and a frequency sensor all reach one)
    | features.py tail:   ok   null control: with the key unset the replay is handed no measured heat and the prediction is byte-identical to a meter that read nothing
    | features.py tail:   ok   a replay that raises costs the sample and nothing else, through the helper both learners now share
    | features.py tail:   ok   the two-zone house replay predicts a different upper floor on the measurement than on the commanded draw it replaces
    | features.py tail: 
    | features.py tail: -- early cut-off — a warm room stops a space-heating pump inside the interval
    | features.py tail:   ok   _planned_room reads the first step's end (the i == 0 bound is inclusive)
    | features.py tail:   ok   _planned_room holds no reading past a trajectory shorter than its timestamps
    | features.py tail: Traceback (most recent call last):
    | features.py tail:   File "<repo>/tests/features.py", line 84257, in <module>
    | features.py tail:     _ec_hot = _ec_fire(22.0)
    | features.py tail:   File "<repo>/tests/features.py", line 84223, in _ec_fire
    | features.py tail:     c.room(value)
    | features.py tail:     ~~~~~~^^^^^^^
    | features.py tail:   File "<repo>/tests/features.py", line 84214, in room
    | features.py tail:     action(ev)
    | features.py tail:     ~~~~~~^^^^
    | features.py tail:   File "<repo>/custom_components/heatpump_optimizer/early_cutoff.py", line 202, in _changed
    | features.py tail:     on_room_event(held, held.wiring, event)
    | features.py tail:     ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^
    | features.py tail:   File "<repo>/custom_components/heatpump_optimizer/early_cutoff.py", line 352, in on_room_event
    | features.py tail:     limit = threshold(inp, now)
    | features.py tail:   File "<repo>/custom_components/heatpump_optimizer/early_cutoff.py", line 288, in threshold
    | features.py tail:     return max(_targets(inp, now)[0], *_planned_room(inp.plan, now, bool(inp.opt_config.zones))) + MARGIN_K
    | features.py tail:                ~~~~~~~~^^^^^^^^^^
    | features.py tail:   File "<repo>/custom_components/heatpump_optimizer/early_cutoff.py", line 278, in _targets
    | features.py tail:     for own in zone_configs(inp.opt_config) or (inp.opt_config,)]
    | features.py tail:                ~~~~~~~~~~~~^^^^^^^^^^^^^^^^
    | features.py tail:   File "<repo>/custom_components/heatpump_optimizer/zone_solver.py", line 211, in zone_configs
    | features.py tail:     if (gone := _until_return(config)) is config:
    | features.py tail:                 ~~~~~~~~~~~~~^^^^^^^^
    | features.py tail:   File "<repo>/custom_components/heatpump_optimizer/zone_solver.py", line 201, in _until_return
    | features.py tail:     until = config.away_until
    | features.py tail:             ^^^^^^^^^^^^^^^^^
    | features.py tail: AttributeError: 'types.SimpleNamespace' object has no attribute 'away_until'
