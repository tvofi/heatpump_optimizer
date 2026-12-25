VERDICT: INCOMPLETE
head=ded178cfbf4693fe8a5efe4aa1b6f86ba8e72397
target=4a44a6f34277cbe03b5208247b718418bf136c6e
main=771c3df73733c612609bb6238f1ded5aebdfcc47
tree=02fd895ef18f3266208eb8c1257d942f22d8514c
scripts (name rc seconds):
features_dhw rc=1 seconds=400
features_model rc=1 seconds=35
features_plan NOT RUN
features_actuation NOT RUN
features_surface NOT RUN
features_inputs NOT RUN
block_duty NOT RUN
manual_plan NOT RUN
guard_pins NOT RUN
entities NOT RUN
features NOT RUN
structure NOT RUN
--- FAIL/ERROR/Traceback lines, with 3 lines after ---
features_dhw: 103:Traceback (most recent call last):
features_dhw: 104-  File "/home/user/heatpump_optimizer/tests/features_dhw.py", line 1136, in <module>
features_dhw: 105-    _lim_due = [_lim_held([51.0, need, 51.0], [6.0, 6.0, 6.0], [[55.0, 56.0, 57.0, 57.5], [55.0, 55.0, 55.0, 55.0]])[0] for need in (60.0, 57.0)]
features_dhw: 106-                ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
features_model: 535:Traceback (most recent call last):
features_model: 536-  File "/home/user/heatpump_optimizer/tests/features_model.py", line 7584, in <module>
features_model: 537-    _lv_ws = _pl_opt._with_buffer_exo(_lv_o[0], _lv_w, None, _lv_dw)
features_model: 538-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/optimizer.py", line 1922, in _with_buffer_exo
