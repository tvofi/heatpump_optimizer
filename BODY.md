The climate entity shows what the pump delivers now, from one derived view of the published action and payload (R12-SEAM-climate-state, ADR-R12-011). Five findings, no issue filed for any of them, so this closes none.

- **D8-s1-02**: a single-channel block leaves `heat_pump_on` as planned, because the supply command reads it. `boost._zero_blocked` is unchanged. `entity.action_heating` and the new `entity.action_mode` ask which channel still draws under a block: none is idle, hot water alone is `hot_water`. `action_heating_channels` (the plan views' `active_now`) shares the switch rule. Heat Pump Action, which published the same stale mode, reads the same helper.
- **D8-s1-03**: `_apply_unsolved_payload` takes `dhw_heating_active` from the running action, as the solved half does. The key set is unchanged.
- **D8-s1-05**: `entity.published_displace` reads the payload's `ecl110_displace`, fallback included, for the climate entity and Heat Pump Action. Without a command output it stays empty, whatever the action names, the state topic alone included: no displacement leaves the integration there, so none is in force (#4589).
- **D8-s1-06**: `entity.dhw_setpoint` is empty when `dhw_enabled` is false. The key stays.
- **D8-s2-01**: `_attr_name = None` stays and the device's default name is translated (`DeviceInfo.translation_key`, a `device` section in every catalogue). Main now names the device from the entry title (#4365), and Home Assistant lets `translation_key` win over `name`, so `entity.device_naming` holds both rules: a title the user chose is shown as typed, and an empty or default title ("Heat Pump Optimizer") follows the language. Removing `_attr_name` was the alternative; with `has_entity_name` Home Assistant joins device and entity name, so English would read "Heat Pump Optimizer Heat Pump Optimizer". The precedence was read in Home Assistant 2025.6.0 and 2026.12.3 (`helpers/device_registry.py`), not run in an instance.

What a user sees change: in da, de, fi, nb and sv, an entry left at its default title shows the device, and so the first part of every entity's full name, in the language, on existing installations too unless the user renamed the device. An entry with a title of its own shows that title. Entity ids and unique ids do not change. The setup text names the title rule and the name each language shows for the default. With the default title, sorted by FULL name, the climate entity (the device name alone) still leads the list in every language; with a chosen title it sorts under that title.

The heat-curve slot table moved from `sensor.py` to `entity.py`, whose helper reads it, so the `curve` row of `dev/audit/config/supported_installs.json` names `entity.py` as its gate's owner. The checks sit in `tests/features_actuation.py`, the section's home by `dev/audit/harnesses/features_freeze.py`; its closure is re-recorded, with the climate and sensor modules and their stubs added and nothing removed.

Limits: the displayed mode for a space draw under the plan's running floor (0.05 to 0.1 kW) with hot water blocked is `eco`, the plan's own lowest mode, since `hot_water` would name the blocked channel. An action that was `off` reads `idle` while a block is in force, as a full block already made it.

## Head

`0869de2783bab260ac8f5e53090296f22b427fad` stacks this change on #4845's `60257e5051c01dcb1b026cf63aa7cba0be44a453`, which stands on #4855's `3333c94416fe86355faf3857b1c0f17bd2a96e34`, which holds #4907's `f57c260316474246dc3d79bd803565bd04a9ed3b`, and #4843's `08e01e51082af45756d9a969bd28baedcb46fb6f`, with origin/main `b669484abf32c74ee2fb01b441fda0407ac87a36`: #4843, #4907, #4855 and #4845 merge first, and until they do, this diff against main carries their changes too. It is one merge of #4845's head into `1a24eebb8e2a2e8d1a92e6cf4774660b466c9783`, without a conflict, and changes nothing else. No budget value is above main's, no claim file differs from main, and `dev/audit/config/scopes.json` is byte-identical to #4855's.

`1a24eebb8e2a2e8d1a92e6cf4774660b466c9783` is three merges on this pull request's live head `c70ca3d1a86c3574d892fdb2dd3f652eb201c524`, one after the other:

- `fd3556a477816300831f6a6586744734e775b91b`, of #4845's earlier head. One hunk was resolved by hand, in `tests/features_actuation.py`: both sides had added sections at the same place, and both are kept whole.
- `efe4a2d1e3e673a483c9ef1d6efd12c0fd3198de`, of #4907's head. `climate.py` and `sensor.py` conflicted, and one conflict was of meaning: which heat-curve displacement an entity shows. The rule now is that one shows only where `heat_curve.commanded` says a displacement leaves the integration (#4589, #4907's rule), and there it is the payload's, with its fallback (D8-s1-05, this change's rule). The effective displacement keeps #4907's guard. The slot table stays in `entity.py`; the three slots that command are named there once, as `ECL110_COMMAND_SLOTS`, because this change had removed the imports that #4907 uses in `sensor.py`. This merge is the part to review.
- origin/main `b669484abf32c74ee2fb01b441fda0407ac87a36`, without a conflict.

`c70ca3d1a86c3574d892fdb2dd3f652eb201c524` merges the authored code head `258951c6edf596c67d4b2c4e68601bda605b4446` and then merges origin/main `d46b45d398` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`258951c6edf596c67d4b2c4e68601bda605b4446` merges origin/main `9e8d9ab5f87b0ee0675a2e0323313b6158453bba` (v11.0.6) into `99608e5265daada0d3bc259d998cc4e961e2acd1`. One file conflicted: both sides appended a section to `tests/features_actuation.py`, and both are kept whole. `tests/structure_budgets.json` was resolved by the repository's driver and keeps this change's lower value. No budget is raised, and no claim file differs from main.

`99608e52` was the earlier merge, of origin/main `957fc661c1dac3969162e424fc1157738c600bd5` into `722c2052bedc97ebde6c001a329f87ef1b0fd74e`. Eight files conflicted there and were resolved by hand, keeping both sides; that commit's message lists each hunk. Its device-name conflict was one of meaning: main uses the entry title, this change translates the name. The resolution above is the part to review. Heat Pump Action now has no state, instead of "unknown", when the action names no mode: main's rule (#4363) over this change's `action_mode`. The climate's `optimizer_mode` attribute keeps "unknown", as on both sides.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'custom_components/heatpump_optimizer/climate.py:218 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'`, at the earlier stacked merge `0c22ea1fb51382a31e1a25019fb0d8d34cb329c5`:

`PROOF custom_components/heatpump_optimizer/climate.py:218 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

At the authored head, every mutant `mutant_run.py --list` draws on the production lines was run. The survivors were a default that no check read, a `None` action and an equivalent line; the first two got checks and the third is gone. The device-name revert is killed by `tests/entities.py` (two of the shown-name checks).

At `99608e52`, the three sites of `entity.device_naming` were pinned to `tests/doc_claims.py`: `python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 2 --scripts tests/plan_view.py,tests/features_actuation.py,tests/doc_claims.py`. At the authored head, all 12 sites the diff added were pinned in `tests/mutation_ledger/killed_by/`: `python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 1 --scripts tests/plan_view.py,tests/features_actuation.py`. Three pins whose lines moved were deleted and pinned afresh.

## Null control

The new checks on the unmodified production tree: 8 of the section's 11 go red (run there without the one clause that calls `action_mode`, which the base does not have), and the supply-command control is green at both ends. Without a block every row keeps the plan's action and mode. At `258951c6edf596c67d4b2c4e68601bda605b4446` `python3 tests/env_drift.py --all 9e8d9ab5f87b0ee0675a2e0323313b6158453bba` exited 0: no drift against that merge base. At the earlier stacked head `5bd30cfb` the same command against origin/main `9f4fa043ef2479bdf117be9265ed451635d18163` exits 0: 57 scenarios, no unclaimed drift and no stale fixture.

## Figures

Base, then head; the checks were run again at the earlier stacked merge `0c22ea1f` and all pass, the base numbers are the authored ones. Each line is a check of `tests/features_actuation.py`, section "The climate entity shows the running state", over 3 actuators x 2 zone layouts x 3 steps x 4 blocks = 72 rows unless stated: `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`.

- D8-s1-02, rows heating at 0.0 kW: 12, 0. Rows off the rule: 18, 0. Space-blocked rows with a stale mode: 12 of 18, 0.
- D8-s1-02 null control, rows where the supply command or `heat_pump_on` differs from "off under a full block only": 0, 0.
- D8-s1-03, boost rows with a wrong flag, 16 rows (plan or none, hot water or none, four boosts): 2, 0.
- D8-s1-05, rows where an entity differs from the displacement in force, 20 rows (four outputs and none, four values): 4, 0 as first built. With #4907 the expected value changed in 7 of the 20 rows, to empty: 4 with only the state topic, 3 with no output where the action names a value. This head reads 0 wrong, and the 3 rows of a commanded curve whose action names no value show the last known one.
- D8-s1-06, configurations without hot water that show a set-point: 8 of 8, 0 of 8.
- D8-s2-01, languages where the `heat` family splits by shown name: 5 (da, de, fi, nb, sv), 0: `PYTHONPATH=tests/hastub python3 tests/entities.py`.
- At this head, everything below it included, against origin/main `b669484abf32c74ee2fb01b441fda0407ac87a36`, 2026-12-24, each rc=0: `tests/structure.py` (`class_excess_loc` 16181 (main 16227), `max_class_loc` 7316 (main 7380), `module_excess_loc` 21317 (main 21371)), `tests/closure.py no-copies`, `tests/env_drift.py --claims-only b669484a` and the D5 and D6 unit count (D5 `s2` 4144 of 4500). No other suite was run here after the merge; the rest is left to a cloud run and to CI.
- `tests/features_actuation.py`: 243 of 243 at `efe4a2d1`, the merge with #4907.
- Architecture score at `0c22ea1f`: dS +0.0017, #4845 included (`coord_footprint` 2512 to 2509); this change alone was +0.0000: `python3 tools/audit/archscore/score.py --diff origin/main`.
- At the earlier stacked merge `0c22ea1f` against origin/main `9f4fa043ef2479bdf117be9265ed451635d18163`, 2026-12-24, each rc=0: `tests/features_actuation.py` (221 of 221), `tests/features_inputs.py` (196 of 196), `tests/features_model.py` (358 of 358), `tests/features_dhw.py` (34 of 34), `tests/structure.py`, `tests/class_ratchet.py`, `tests/env_drift.py --claims-only origin/main` and `tools/pr/ci_predict.py --base origin/main` (no red predicted). At `5bd30cfb`: `tools/audit/check_scopes.py --repo .` rc=0, `tests/entities.py` rc=0 (3297 of 3297), `tests/doc_claims.py` rc=0 (485 of 485). The rest of the scoped gate was not run and is left to CI.

Sibling sweep, `grep -nE '\.get\("(mode|displace_value|heat_pump_on|dhw_heating_active)"' custom_components/heatpump_optimizer/*.py` and `grep -nE '"dhw_setpoint"|_attr_name' custom_components/heatpump_optimizer/*.py`:

- Shown mode: `climate.py`, `sensor.py: HeatPumpActionSensor`. Both closed here.
- Shown displacement: the same two. Closed here. `ECL110DisplaceSensor` already read the payload.
- Shown `heat_pump_on` (both entities): the command as sent, left as it is.
- `boost.py`, `pump_arbiter.py`, `early_cutoff.py`, `heat_curve.py` and the coordinator's own reads: commands or learner routing, which must see the command. Not displays.
- `debugger.py: cycle_row` `action_mode`: a log of the command. Left.
- `dhw_setpoint` in `sensor.py: DHWTemperatureSensor`: already guarded, unavailable without hot water, so Home Assistant publishes none of its attributes. The heating plan sensors: already guarded, key absent without hot water. The D8-s1-06 row set checks the tank sensor and `SpaceHeatingPlanSensor`.
- `_attr_name`: one site, the climate entity.

## Architecture score

- coord_footprint: this change adds nothing to it (2516 at #4845's head and here). Until #4907 is on main, the diff against main shows its ten statements: they hand a failed cycle's writes back, report a failed or refused write to the tick and keep a release to an absent entity owed, beside the actuation that owns them. They are answered in #4907's own body, and once it is merged this rise is gone from this diff. Measured with the score's own counter at `b669484a`, at #4855's head and at this change's last merge: 2512, 2519 and 2516.

## Red checks

- `governance / wave-script` at `c70ca3d1`: `UNRECORDED-BARRIER: N-instrument-locator`. Not raised by this change: it came from `main` with #4870, and #4904 repaired it there; this head holds #4904. The cheaper detector is the script itself, run locally.
- `gate` at `c70ca3d1`: it aggregates that red and runs that were cancelled before a verdict. It has no cause of its own.
- Reds at commits of the pull requests below this one (#4843, #4907, #4855, #4845): `governance / wave-script`, `arch-score / arch-score`, `tests / fast (3.14, 2/4)`, `(3.14, 3/4)` and `(3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`. This head holds those pull requests' heads. Each red was repaired or answered there, under their own `## Red checks`; none is raised by this change. The cheaper detectors are named there.
- `tests / nightly-status` at #4907's `8fefed0c` and `f57c2603`, #4855's `b1ba6677` and #4843's `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`


