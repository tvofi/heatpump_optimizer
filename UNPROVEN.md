# Seven rules without a number

For each: take the line out on a scratch tree, run the script on both trees on one machine, the untouched tree twice for the null.
`P` stands for `PYTHONPATH=tests/hastub python3`.

| item | take out | command | what must move |
|---|---|---|---|
| py2-10 inlet window -5..35 C, const.py:2037 | the inlet key's row | `P tests/features_dhw.py`, `P tests/features_model.py` | kWh of hot water planned with a 60 C inlet reading, against 1 % |
| py3-34 element's share of the house sample, pump_signals.py:207 | return no sample, as v11.0.0 | `P tests/features.py`, `P tests/features_model.py` | share of samples the heat-loss learner gets, and its error after 14 days |
| py4-16 settle window from the end of the charge, dhw_learning.py:108 | stamp only on a heated sample | `P tests/features_model.py`, `python3 harness/dhw_settle.py <tree>` | K of draw booked with no draw |
| py4-31 wood sample horizon, external_heat.py:295 | a fixed 1.0 h | `P tests/features.py`, `P tests/features_model.py` | wood energy credited at a 120 min interval |
| py4-32 split kept through an unread tank, external_heat.py:305 | reset the split, as v11.0.0 | the same | the same with one probe dropped |
| py4-38 coupling anchor horizon, flow_lift.py:269 | the constant alone | the same | samples learned at a 120 min interval |
| py4-66 a pre-heating step warms the room, slot_drivers.py:50 | `patches/P3.patch` | `P tests/features_plan.py`, `P tests/features_surface.py`; then count the steps whose reason differs over the golden scenarios | share of heating steps with another reason, against 1 % |
