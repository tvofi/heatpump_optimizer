VERDICT: FAIL
head=ded178cfbf4693fe8a5efe4aa1b6f86ba8e72397
target=4a44a6f34277cbe03b5208247b718418bf136c6e
main=771c3df73733c612609bb6238f1ded5aebdfcc47
tree=02fd895ef18f3266208eb8c1257d942f22d8514c
scripts (name rc seconds):
features_dhw rc=1 seconds=400
features_model rc=1 seconds=35
features_plan rc=1 seconds=721
features_actuation rc=0 seconds=91
features_surface rc=1 seconds=87
features_inputs rc=1 seconds=64
block_duty rc=0 seconds=21
manual_plan rc=0 seconds=21
guard_pins rc=0 seconds=21
entities rc=1 seconds=1815
features rc=1 seconds=1015
structure rc=1 seconds=262
--- FAIL/ERROR/Traceback lines, with 3 lines after ---
features_dhw: 103:Traceback (most recent call last):
features_dhw: 104-  File "/home/user/heatpump_optimizer/tests/features_dhw.py", line 1136, in <module>
features_dhw: 105-    _lim_due = [_lim_held([51.0, need, 51.0], [6.0, 6.0, 6.0], [[55.0, 56.0, 57.0, 57.5], [55.0, 55.0, 55.0, 55.0]])[0] for need in (60.0, 57.0)]
features_dhw: 106-                ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
features_model: 535:Traceback (most recent call last):
features_model: 536-  File "/home/user/heatpump_optimizer/tests/features_model.py", line 7584, in <module>
features_model: 537-    _lv_ws = _pl_opt._with_buffer_exo(_lv_o[0], _lv_w, None, _lv_dw)
features_model: 538-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/optimizer.py", line 1922, in _with_buffer_exo
features_plan: 76:Traceback (most recent call last):
features_plan: 77-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/coordinator.py", line 9732, in _command_frequency
features_plan: 78-    if not await off_restore.in_flight(self.hass, self.entry, number_restore.FREQUENCY_RESTORE, self._freq_watchdog.command(
features_plan: 79-           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
features_plan: --
features_plan: 97:Traceback (most recent call last):
features_plan: 98-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/heat_curve.py", line 277, in publish_ecl110_topics
features_plan: 99-    await hass.services.async_call(
features_plan: 100-    ...<9 lines>...
features_plan: --
features_plan: 451:Traceback (most recent call last):
features_plan: 452-  File "/home/user/heatpump_optimizer/tests/features_plan.py", line 7952, in <module>
features_plan: 453-    _cr_mv, _cr_fx = _cr_stub_loop(True), _cr_stub_loop(False)
features_plan: 454-                     ~~~~~~~~~~~~~^^^^^^
features_actuation: 455:Traceback (most recent call last):
features_actuation: 456-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features_actuation: 457-    await save()
features_actuation: 458-  File "/home/user/heatpump_optimizer/tests/features_actuation.py", line 5187, in async_save
features_actuation: --
features_actuation: 542:Traceback (most recent call last):
features_actuation: 543-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/coordinator.py", line 5692, in async_run_optimization
features_actuation: 544-    result = await _await_optimize(
features_actuation: 545-             ^^^^^^^^^^^^^^^^^^^^^^
features_actuation: --
features_actuation: 558:Traceback (most recent call last):
features_actuation: 559-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/coordinator.py", line 5692, in async_run_optimization
features_actuation: 560-    result = await _await_optimize(
features_actuation: 561-             ^^^^^^^^^^^^^^^^^^^^^^
features_actuation: --
features_actuation: 582:Traceback (most recent call last):
features_actuation: 583-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/heat_curve.py", line 300, in publish_ecl110_topics
features_actuation: 584-    await hass.services.async_call(
features_actuation: 585-    ...<9 lines>...
features_actuation: --
features_actuation: 591:Traceback (most recent call last):
features_actuation: 592-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/heat_curve.py", line 300, in publish_ecl110_topics
features_actuation: 593-    await hass.services.async_call(
features_actuation: 594-    ...<9 lines>...
features_surface: 26:Traceback (most recent call last):
features_surface: 27-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features_surface: 28-    await save()
features_surface: 29-  File "/home/user/heatpump_optimizer/tests/features_surface.py", line 504, in async_save
features_surface: --
features_surface: 1360:Traceback (most recent call last):
features_surface: 1361-  File "/home/user/heatpump_optimizer/tests/features_surface.py", line 8793, in <module>
features_surface: 1362-    _nz_b = _nz_m.simulate_trajectory_batch(_nz_start, _nz_pw, _nz_w)
features_surface: 1363-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/thermal_model.py", line 4020, in simulate_trajectory_batch
entities: 1263:Traceback (most recent call last):
entities: 1264-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1265-    await save()
entities: 1266-          ~~~~^^
entities: --
entities: 1307:Traceback (most recent call last):
entities: 1308-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1309-    await save()
entities: 1310-          ~~~~^^
entities: --
entities: 1319:Traceback (most recent call last):
entities: 1320-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1321-    await save()
entities: 1322-          ~~~~^^
entities: --
entities: 1331:Traceback (most recent call last):
entities: 1332-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1333-    await save()
entities: 1334-          ~~~~^^
entities: --
entities: 1343:Traceback (most recent call last):
entities: 1344-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1345-    await save()
entities: 1346-          ~~~~^^
entities: --
entities: 1355:Traceback (most recent call last):
entities: 1356-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1357-    await save()
entities: 1358-          ~~~~^^
entities: --
entities: 1370:Traceback (most recent call last):
entities: 1371-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1372-    await save()
entities: 1373-          ~~~~^^
entities: --
entities: 1382:Traceback (most recent call last):
entities: 1383-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1384-    await save()
entities: 1385-          ~~~~^^
entities: --
entities: 1394:Traceback (most recent call last):
entities: 1395-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1396-    await save()
entities: 1397-          ~~~~^^
entities: --
entities: 1406:Traceback (most recent call last):
entities: 1407-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1408-    await save()
entities: 1409-          ~~~~^^
entities: --
entities: 1418:Traceback (most recent call last):
entities: 1419-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1420-    await save()
entities: 1421-          ~~~~^^
entities: --
entities: 1430:Traceback (most recent call last):
entities: 1431-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1432-    await save()
entities: 1433-          ~~~~^^
entities: --
entities: 1442:Traceback (most recent call last):
entities: 1443-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1444-    await save()
entities: 1445-          ~~~~^^
entities: --
entities: 1454:Traceback (most recent call last):
entities: 1455-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1456-    await save()
entities: 1457-          ~~~~^^
entities: --
entities: 1466:Traceback (most recent call last):
entities: 1467-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1468-    await save()
entities: 1469-          ~~~~^^
entities: --
entities: 1478:Traceback (most recent call last):
entities: 1479-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
entities: 1480-    await save()
entities: 1481-          ~~~~^^
features: 107:Traceback (most recent call last):
features: 108-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/coordinator.py", line 5711, in async_run_optimization
features: 109-    raise RuntimeError(
features: 110-        f"solver returned a failed plan: {result.status}"
features: --
features: 504:Traceback (most recent call last):
features: 505-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 506-    await save()
features: 507-          ~~~~^^
features: --
features: 818:Traceback (most recent call last):
features: 819-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/sysid.py", line 2300, in _finish
features: 820-    self.result = self.identify_slab()
features: 821-                  ~~~~~~~~~~~~~~~~~~^^
features: --
features: 2434:Traceback (most recent call last):
features: 2435-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/ledger.py", line 1192, in roll_receipts
features: 2436-    kept[month] = freeze(month)
features: 2437-                  ~~~~~~^^^^^^^
features: --
features: 2519:Traceback (most recent call last):
features: 2520-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 2521-    await save()
features: 2522-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/coordinator.py", line 7460, in save
features: --
features: 2572:Traceback (most recent call last):
features: 2573-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/coordinator.py", line 5669, in async_run_optimization
features: 2574-    record = self._solve_record(solve_now, horizon)
features: 2575-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/coordinator.py", line 5570, in _solve_record
features: --
features: 2630:Traceback (most recent call last):
features: 2631-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/coordinator.py", line 5654, in async_run_optimization
features: 2632-    horizon = self._forecast_arrays(now)
features: 2633-  File "/home/user/heatpump_optimizer/tests/features.py", line 28938, in _g_boom
features: --
features: 4180:Traceback (most recent call last):
features: 4181-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/heat_curve.py", line 277, in publish_ecl110_topics
features: 4182-    await hass.services.async_call(
features: 4183-    ...<9 lines>...
features: --
features: 4190:Traceback (most recent call last):
features: 4191-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/heat_curve.py", line 300, in publish_ecl110_topics
features: 4192-    await hass.services.async_call(
features: 4193-    ...<9 lines>...
features: --
features: 4211:Traceback (most recent call last):
features: 4212-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 4213-    await save()
features: 4214-  File "/home/user/heatpump_optimizer/tests/features.py", line 44849, in _ghc_store_gone
features: --
features: 4956:Traceback (most recent call last):
features: 4957-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 4958-    await save()
features: 4959-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/coordinator.py", line 7418, in save
features: --
features: 5045:Traceback (most recent call last):
features: 5046-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 5047-    await save()
features: 5048-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/coordinator.py", line 4511, in save
features: --
features: 5129:Traceback (most recent call last):
features: 5130-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 5131-    await save()
features: 5132-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/coordinator.py", line 7375, in save
features: --
features: 5137:Traceback (most recent call last):
features: 5138-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 5139-    await save()
features: 5140-  File "/home/user/heatpump_optimizer/tests/features.py", line 57775, in async_save
features: --
features: 5144:Traceback (most recent call last):
features: 5145-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 5146-    await save()
features: 5147-  File "/home/user/heatpump_optimizer/tests/features.py", line 57775, in async_save
features: --
features: 5151:Traceback (most recent call last):
features: 5152-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 5153-    await save()
features: 5154-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/coordinator.py", line 7499, in save
features: --
features: 5242:Traceback (most recent call last):
features: 5243-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/coordinator.py", line 5692, in async_run_optimization
features: 5244-    result = await _await_optimize(
features: 5245-             ^^^^^^^^^^^^^^^^^^^^^^
features: --
features: 5257:Traceback (most recent call last):
features: 5258-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 5259-    await save()
features: 5260-  File "/home/user/heatpump_optimizer/tests/features.py", line 59465, in async_save
features: --
features: 5271:Traceback (most recent call last):
features: 5272-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 5273-    await save()
features: 5274-  File "/home/user/heatpump_optimizer/tests/features.py", line 59669, in async_save
features: --
features: 5312:Traceback (most recent call last):
features: 5313-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 5314-    await save()
features: 5315-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/dhw_learning.py", line 591, in save
features: --
features: 5323:Traceback (most recent call last):
features: 5324-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 5325-    await save()
features: 5326-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/dhw_learning.py", line 607, in save
features: --
features: 5338:Traceback (most recent call last):
features: 5339-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 5340-    await save()
features: 5341-  File "/home/user/heatpump_optimizer/tests/features.py", line 60396, in async_save
features: --
features: 5918:Traceback (most recent call last):
features: 5919-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 5920-    await save()
features: 5921-  File "/home/user/heatpump_optimizer/tests/features.py", line 68852, in async_save
features: --
features: 5979:Traceback (most recent call last):
features: 5980-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features: 5981-    await save()
features: 5982-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/coordinator.py", line 4510, in save
features: --
features: 6772:Traceback (most recent call last):
features: 6773-  File "/home/user/heatpump_optimizer/tests/features.py", line 84298, in <module>
features: 6774-    _ec_hot = _ec_fire(22.0)
features: 6775-  File "/home/user/heatpump_optimizer/tests/features.py", line 84264, in _ec_fire
structure: 296:FAIL class_excess_loc 15561 > 15430 (+131)
structure: 297-  ok   const_modules_over_50 4 <= 4
structure: 298-  ok   coordinator_attrs 129 <= 129
structure: 299-  ok   coordinator_multiassigned_attrs 96 <= 96
structure: --
structure: 306:FAIL functions_cc_over_15 27 > 24 (+3)
structure: 307-  ok   functions_cc_over_25 6 <= 6
structure: 308-  ok   import_cycle_modules 0 <= 0
structure: 309-  ok   in_function_copies 0 <= 0
structure: --
structure: 316:FAIL module_excess_loc 20374 > 19923 (+451)
structure: 317-  ok   name_kept_members 35 <= 35
structure: 318-  ok   seam_cut_total 402 <= 402
structure: 319-  ok   unloaded_package_imports 0 <= 0
