## Ledger sample, seat D5-s3

30 rows marked `true` were drawn from each ledger with `random.Random(13).sample` over its `true` rows in file order. Each was checked against the code it describes.

- `ledger_m3.tsv` (strings): **1 of 30** false or unsupported (0 false, 1 unsupported).
- `ledger_m4.tsv` (comments): **4 of 30** false or unsupported (2 false, 2 unsupported).
- Together: **5 of 60**. The sentences below are leads, not findings.

| ledger | row | line | outcome |
|---|---|---|---|
| m3 | `entry_config.py#bcbbac1cdb` | 595 | holds |
| m3 | `fabric_learning.py#efe004fb43` | 594 | holds |
| m3 | `features_inputs.py#10d3562f01` | 6704 | holds |
| m3 | `features_inputs.py#bebcdeb69e` | 6700 | holds |
| m3 | `features_inputs.py#ebc6367bd4.1` | 673 | holds |
| m3 | `features_inputs.py#97c6c78eeb.1` | 2260 | holds |
| m3 | `features_inputs.py#71ddec5f7a.2` | 688 | holds |
| m3 | `coordinator.py#7ceb0f6b9e.1` | 5208 | holds |
| m3 | `features_inputs.py#f7843297ed` | 6381 | holds |
| m3 | `drift.py#5172362d05` | 386 | holds |
| m3 | `features_inputs.py#0bb00e3302` | 6564 | holds |
| m3 | `coordinator.py#7034f0e3c0` | 6309 | holds |
| m3 | `features_inputs.py#a98a238534.1` | 5562 | holds |
| m3 | `diagnostics.py#be9d3625f8` | 409 | holds |
| m3 | `features_inputs.py#37ca50b0b9` | 6163 | unsupported: "the learner starts from nothing" is asserted nowhere: the check compares loads, warnings, the loaded flag and the untouched file |
| m3 | `features_inputs.py#3608a6c33e` | 5370 | holds |
| m3 | `coordinator.py#4eb14320b8` | 5210 | holds |
| m3 | `coordinator.py#8588ff0bec` | 3264 | holds |
| m3 | `comfort_band.py#7a1acc33fb` | 154 | holds |
| m3 | `features_inputs.py#2ee2008ae2` | 3529 | holds |
| m3 | `features_inputs.py#775b53b81d.2` | 2258 | holds |
| m3 | `dhw_schedule.py#3bd3c8b99b` | 178 | holds |
| m3 | `features_inputs.py#dd9f8d887a.1` | 260 | holds |
| m3 | `frontend.py#e2ae39b3b5` | 71 | holds |
| m3 | `assistant.py#5438513a61` | 625 | holds |
| m3 | `features_inputs.py#ecc2a888d9` | 961 | holds |
| m3 | `coordinator.py#ffbf3b42d2` | 1572 | holds |
| m3 | `features_inputs.py#a5c07ac530.1` | 2236 | holds |
| m3 | `features_inputs.py#feea84c57b` | 5570 | holds |
| m3 | `assistant.py#63eb2ef7fa` | 627 | holds |
| m4 | `coordinator.py#2bab5894ff` | 1276 | holds |
| m4 | `coordinator.py#b8d1a55d9d` | 4290 | holds |
| m4 | `batchmath.py#6cfdb41a47` | 23 | holds |
| m4 | `assistant_flow.py#d4d166f082` | 154 | holds |
| m4 | `dhw_draws.py#bf10fbdbdc` | 176 | holds |
| m4 | `fd_gradient.py#8e3ab0aa01` | 25 | holds |
| m4 | `disinfection.py#4e36f43581` | 158 | false: "failed tells the two apart": it is cleared only by a good write, so a refusal after a failed write still reads failed (miss_probe.py: refused, failed still True); diagnostics publish it as write_failed |
| m4 | `climate.py#b93151e468` | 1 | holds |
| m4 | `coordinator.py#cdc15b4808` | 886 | holds |
| m4 | `entry_tasks.py#e2d188191d` | 19 | holds |
| m4 | `coordinator.py#8df6e5e3fa` | 5323 | holds |
| m4 | `heat_curve.py#4a444dd897` | 608 | holds |
| m4 | `const.py#0b6dde97c4` | 1178 | holds |
| m4 | `assistant.py#249c67c2c4` | 259 | false: "built purely from existing predicates": the solar_pv gate is a new lambda in this function (assistant.py:265) |
| m4 | `coordinator.py#7066f6c5a8` | 4713 | holds |
| m4 | `fault_log.py#08254050a6` | 259 | holds |
| m4 | `__init__.py#6698c01b15` | 348 | holds |
| m4 | `coordinator.py#21c9830dd2` | 1017 | holds |
| m4 | `const.py#d81301e4fa` | 652 | holds |
| m4 | `config_flow.py#f668a03034` | 2389 | holds |
| m4 | `fuse_advisor.py#866e0ba257` | 87 | holds |
| m4 | `away.py#00bfc356bc` | 251 | holds |
| m4 | `coordinator.py#67ad147386` | 3342 | holds |
| m4 | `comfort_floor.py#7a15e57b48` | 43 | unsupported: "makes the solve infeasible": comfort is a priced term, not a constraint of the solve; nothing in the code makes it infeasible |
| m4 | `coordinator.py#7fb9775633` | 4427 | holds |
| m4 | `boost.py#7e7c1f5aa3` | 564 | holds |
| m4 | `inputs.py#590169845c` | 1624 | holds |
| m4 | `const.py#7bd691b2b6` | 521 | holds |
| m4 | `away.py#6466c99d2f` | 371 | holds |
| m4 | `batchmath.py#02e09141eb` | 1 | unsupported: "re-planned 19 of 51 stress scenarios on CI's x86_64" is a past measurement that nothing in the tree settles; the rest holds |
