VERDICT: FAIL
head=ded178cfbf4693fe8a5efe4aa1b6f86ba8e72397
target=4a44a6f34277cbe03b5208247b718418bf136c6e (base re-runs of red scripts)
tree=02fd895ef18f3266208eb8c1257d942f22d8514c
HEAD runs (script rc seconds):
features_dhw	1	400
features_model	1	35
features_plan	1	721
features_actuation	0	91
features_surface	1	87
features_inputs	1	64
block_duty	0	21
manual_plan	0	21
guard_pins	0	21
entities	1	1815
features	1	1015
structure	1	262
base re-runs (script rc) for scripts red on HEAD:
features_dhw	0
features_model	0
features_plan	0
features_surface	0
features_inputs	0
entities	137
features	0
structure	0
scripts never red on HEAD are not re-run on base.
--- HEAD FAIL/ERROR/Traceback lines, 3 lines after ---
features_dhw: 96:  FAIL a combi store whose limit of 50 C lies under the 51.2 C that 45 C at the tap takes is charged to that and no further, and serves every window  [store to 51.18 C, 0.22 K*h a day short]
features_dhw: 97-  ok   without a cycle a combi store stops, and the pump is asked to stop, at the user's limit or at what the tap minimum takes of the store where that is higher, never above 70 C or the pump's outlet; a cycle keeps its own temperature; null: a separate tank keeps the user's limit
features_dhw: 98-  ok   a disinfection cycle that comes due takes a combi store with a limit of 50 C to 60 C and holds it there for the 20 minutes that credit it, while the heating draws on it
features_dhw: 99-  ok   so does one that comes due in a combi store with a limit of 55 C, where the readiness before a window is capped under that limit
features_dhw: --
features_dhw: 103:Traceback (most recent call last):
features_dhw: 104-  File "<repo>/tests/features_dhw.py", line 1136, in <module>
features_dhw: 105-    _lim_due = [_lim_held([51.0, need, 51.0], [6.0, 6.0, 6.0], [[55.0, 56.0, 57.0, 57.5], [55.0, 55.0, 55.0, 55.0]])[0] for need in (60.0, 57.0)]
features_dhw: 106-                ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
features_model: 535:Traceback (most recent call last):
features_model: 536-  File "<repo>/tests/features_model.py", line 7584, in <module>
features_model: 537-    _lv_ws = _pl_opt._with_buffer_exo(_lv_o[0], _lv_w, None, _lv_dw)
features_model: 538-  File "<repo>/custom_components/heatpump_optimizer/optimizer.py", line 1922, in _with_buffer_exo
features_plan: 76:Traceback (most recent call last):
features_plan: 77-  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 9732, in _command_frequency
features_plan: 78-    if not await off_restore.in_flight(self.hass, self.entry, number_restore.FREQUENCY_RESTORE, self._freq_watchdog.command(
features_plan: 79-           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
features_plan: --
features_plan: 97:Traceback (most recent call last):
features_plan: 98-  File "<repo>/custom_components/heatpump_optimizer/heat_curve.py", line 277, in publish_ecl110_topics
features_plan: 99-    await hass.services.async_call(
features_plan: 100-    ...<9 lines>...
features_plan: --
features_plan: 376:  FAIL no hot-water channel publishes no hot-water COP; a combi store publishes none either (#4167)  [[] combi=None [1.6272945260089406, 1.9169046620261396]]
features_plan: 377-  ok   a throttled plan without a tank trajectory publishes no space COP, never a guessed flow (#4167)
features_plan: 378-  ok   a tank trajectory exactly one entry per step is enough for both channels' COPs (#4167)
features_plan: 379-  ok   heat price: price over COP to 3 decimals, sign kept; None on a missing price, a non-finite or non-positive COP, and past either list (#4167)
features_plan: --
features_plan: 412:  FAIL combi store at 0 C: the published plan is the candidate least under its hot-water requirement (null: unpriced, the hold candidate further under it ships)  [calls [7.764, 6.603, 6.533] published [6.602906928624158] unpriced [6.532892082862055]]
features_plan: 413-  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, no buffer)
features_plan: 414-  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, 750 l buffer behind a valve)
features_plan: 415-  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (combi enabled, no buffer)
features_plan: --
features_plan: 422:  FAIL a candidate scoring lower whose tank walk breaches further than the incumbent's is refused on its priced shortfall, the incumbent's requirement and availability put back (null: unpriced, it is adopted)  [walk costs [], free adopted False]
features_plan: 423-  ok   separate store under a smart-write valve: the hold candidate ranks with each side's breach cost, the dearer hold that holds ships over the fixed target that breaches (null: unpriced, the fixed target ships)
features_plan: 424-
features_plan: 425--- The all-off arm prices its hot water at its own walk (R11-NIGHTLY-COLD-RANK P2, #4183)
features_plan: --
features_plan: 448:  FAIL the priced-switch candidate is built at the coil read it is handed, else at the zero-power forecast  [wood temps seen []]
features_plan: 449-  ok   the all-off arm scopes every space solve at the initial guess, a re-plan's warm start included
features_plan: 450-  ok   the all-off arm's coil-present predicate is stable over the plans one solve walks
features_plan: 451:Traceback (most recent call last):
features_plan: 452-  File "<repo>/tests/features_plan.py", line 7952, in <module>
features_plan: 453-    _cr_mv, _cr_fx = _cr_stub_loop(True), _cr_stub_loop(False)
features_plan: 454-                     ~~~~~~~~~~~~~^^^^^^
features_surface: 26:Traceback (most recent call last):
features_surface: 27-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
features_surface: 28-    await save()
features_surface: 29-  File "<repo>/tests/features_surface.py", line 504, in async_save
features_surface: --
features_surface: 1360:Traceback (most recent call last):
features_surface: 1361-  File "<repo>/tests/features_surface.py", line 8793, in <module>
features_surface: 1362-    _nz_b = _nz_m.simulate_trajectory_batch(_nz_start, _nz_pw, _nz_w)
features_surface: 1363-  File "<repo>/custom_components/heatpump_optimizer/thermal_model.py", line 4020, in simulate_trajectory_batch
features_inputs: 155:  FAIL carry fdea0996 D12 rows: with no mode select the own charge writes the disinfection's (None, 48, None), not the lowered gate; on a flow-unit space set-point it writes (Heating + DHW, 48, 55) where heating writes Heating; on a cooling select it writes nothing; each null row (hot water planned) is the base's  [{'no mode select': {'own': (None, 60.0, None), 'disinfection': (None, 60.0, None), 'role heating': (None, 30.0, None), 'null': (None, 30.0, None)}, 'flow-unit space set-point': {'own': ('HEATDHW', 60.0, 55.0), 'disinfection': ('HEATDHW', 60.0, 55.0), 'role heating': ('heat', 60.0, 55.0), 'null': ('heat', 60.0, 55.0)}, 'cooling select': {'own': (None, None, None), 'disinfection': (None, None, None), 'role heating': (None, None, None), 'null': (None, None, None)}}]
features_inputs: 156-  ok   carry fdea0996 D12 row: the switch-on lead write (_lead_mode -> _mode_for) into a heating step under the own charge writes Heating + DHW on Tuya; null: the role reading heating, and hot water planned, write Heating
features_inputs: 157-  ok   carry 886c2ffb (#4243): the heat split's dwell takes the role's duty over an owned Heating select (the hour all hot water; 45 min of it then heating), idle and defrost weigh neither share and an all-idle hour is unobserved; null: a read-back select and no role splits 30/30 min as at the base, a select not read live is unobserved; observed_duty with no role reading is the base's rule on all 6 (key x live) cells
features_inputs: 158-  ok   carry 886c2ffb: HeatEnergyMeter.observe_cycle hands the signals' role duty to the dwell (a live Heating select under a dhw reading is the half hour on hot water); null: no role reading, the select's heating
--- base logs, last line ---
entities.log:   ok   the CI ratchet refuses a non-finite, mistyped or unknown budget row
features.log: ALL 6489 FEATURE CHECKS PASSED
features_dhw.log: ALL 97 FEATURE CHECKS (DHW SEAM) PASSED
features_inputs.log: ALL 289 FEATURE CHECKS (inputs) PASSED
features_model.log: ALL 667 FEATURE CHECKS (MODEL SEAM) PASSED
features_plan.log: ALL 687 FEATURE CHECKS (PLAN SEAM) PASSED
features_surface.log: ALL 1313 FEATURE CHECKS (surface) PASSED
structure.log: STRUCTURE RATCHET PASSED
