Fix review: approve 9e0e1697e44ccbc84a8b5af4095840bd53213c43

Difference 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d..9e0e1697e44ccbc84a8b5af4095840bd53213c43, with every piece also read against its own base. First round on this head. Harnesses in `harness/`, output in `out/`. CC/ is custom_components/heatpump_optimizer/.

**In short.** The one product line that changes a house's behaviour is right, and every pin in the difference that should kill its mutant does. No block is left. Eight notes, mostly texts.

## Blocks

None at this head. Two were found on the way and are repaired in it:
- `tests/class_ratchet.py` was red at 960fe257 and already at 3321d46ddb (N-silent-zero 53 over 52, `loop_ready`). c3f3c72f4e: rc 0, failed=0.
- `tests/features.py` stopped at a third stand-in, `_rt_baseline`, that no piece named; then 3 of 6440 were red. 3bebc3b5a7 and the three commits up to 9e0e1697: rc 0, all 6442 checks passed.

## Notes

1. **The meter test on the emitter store is not pinned.** `CC/thermal_learning.py:802`. Reading only the power meter, or only the heat meter, leaves guard_pins.py green and adds no failure in features.py; the heat half also passes debug_collect.py. The line is right. Were it broken, a metered house would lose its learned emitter strength at the upgrade. Repair: load an unconfirmed store with each meter alone.
   - Carry: #5016
2. **Two texts disagree about the wood-tank probe.** The new quick-setup text says the two-tank model needs the top sensor, which is what the physics needs: the bottom sensor alone gives no tank temperature (`CC/external_heat.py:85`, `CC/valve_store.py:982`). `docs/setup.md:238` ("either probe ... switches the two-tank physics on") and the catalogue line in `CC/topology.py` ("top or bottom") say either will do. For the layout being valid that is so, for the physics it is not.
   - Carry: #4965
3. The Danish text of `space_setpoint_low_limit_entity` still says the controller rejects ("afviser") a write, English "cuts". 6299060a26 corrected the same word in Norwegian only.
   - Carry: #4965
4. `blueprints/automation/notifications.yaml:44`: "inputs that report only on change are exempt" says too much. Only the listed keys are (`CC/inputs.py:338`, `CC/const.py:2041`); a temperature that reports on change still has its limit.
   - Carry: #4965
5. `docs/configuration.md`, shortest hot-water leg: a lengthened leg that would leave under 5 minutes of heating takes the whole step (`CC/duty_legs.py:241`); the sentence does not say so. And the page that applies a Modbus prefix saves without the navigation control "every page that saves" has (`CC/config_flow.py:3868`).
   - Carry: dismissed: small omissions, nothing a user would do wrongly
6. closeout.py: the upper end of "rounds 1..n" is not pinned; refusing round n+1 too leaves the self-test green. The refusal also calls every file it names "round n", older rounds included. At this tree, closing round 12 will name eight files to move first (out/bf58-clmut.txt).
   - Carry: R12-CLOSEOUT-CLEANUP
7. One of the 25 newly wired checks, "still_fans nzone guard", holds with its guard removed. The ledger already marks that mutant equivalent.
   - Carry: dismissed: equivalent by the ledger
8. The new stress scenario winter/1z/space/valve-hybrid has no partner on main, so until main has it only its recorded budget, with factor 3, watches it.
   - Carry: #4967

## 1. Production lines

| line | house | right? |
|---|---|---|
| `_load_folds`, `metered=` through `probe_install` | none changes: same key as before (`heat_pump_power_entity`) or a heat meter | yes |
| `_buffer_load_key`, a store without a volume mark counts as unchanged | any whose owner set the loss rate and whose learner has no sample | yes |
| `ValveCurveShift.loop_ready` | none: the same answer on every path, read | yes; five mutants die, the sixth (mark never cleared) changes nothing |
| emitter_learning.py and off_restore.py | none, docstrings | true |

Upgrade, run with a store written by v11.3.5 (out/buffer-rate.txt), 500 L tank, rate set to 0.42: v11.3.5 0.42, 3321d46ddb 0.163, 960fe257 0.42 (that code is the same here). Restart on the new version: 0.42. Volume changed to 1000 L after that: the new tank's own 0.129. A volume changed in the same step as the upgrade cannot be seen and keeps the old rate, as in v11.3.5. First start: guard_pins.py case 1.

## 2. Tests and pins

- All eight ledger pins of 129ff01183 die, both variants where there are two; its three marks "equivalent" survive as written (out/c-pinmut.txt). There `_sidM_night_hold_tie FALSE: np.True_` in the null row is my printout, not a failure: the value is true.
- d21651edf9: 1152705b, ece1b506 (both ends) and 07b78c43 die. It pins the first two a second time beside 129ff01183: harmless.
- 1a48707ef8: with a write to the groups' thermostats added, exactly the new check fails, 1 of 738.
- 7175ebbb1d: averaging removed, stale room used, stale outdoor used: each turns its pin red.
- 277b32a5ae: one mutant per check, 24 of 25 die (note 7). `dead_pins.py` of the rest review: 15 and 10 checks, none false.
- **dfa3b8568c now kills the mutant of the power-feedback cap.** Without that commit it survived; it dies at 334ce79f4b, at 960fe257 and here.
- 84d8744ef7: the old rule put back, or the reset on a changed volume removed: red. 17ecf7a0c9: both mutants find their line exactly once.
- closeout.py: without the separator, without older rounds, or on the file name alone, the self-test is red.

## 3. The texts (6299060a26)

15 keys changed, all seven catalogues compared: the same statement in each, except note 3, which the piece did not touch. strings.json equals en.json. The English and the docs were checked against the code sentence by sentence; true but for notes 2, 4 and 5. The part-load limits, start counts (5, 6, 6, 7 and 2), rain threshold, factory reset list and Frost hold sentence hold. The translations were not read by native speakers.

## 4. tests/stress.py: can a slower tree pass because of it?

No. The change only leaves out two arguments a tree does not know. For the ordinary scenarios they are None, so both trees solve the same case. Run against main: equal call counts on both sides, nothing flagged. With extra calls planted and the plan unchanged, all three ordinary scenarios are flagged, cold and warm (out/c-pair.txt). The hybrid scenario was never comparable with main, before or after (note 8).

## 5. The join

- closeout.py: bf5863b844 already holds all of 3321d46ddb's version; its file is to be taken whole. The head has that.
- Read line by line against the pieces: no line of a piece is missing, no check vanished, no conflict marker. The `pump_duty_mode` text has both additions in all seven catalogues; configuration.md keeps "or No cooling circuit is on".
- 334ce79f4b lacked 277b32a5ae and 7175ebbb1d; 960fe257 has both.
- My own trial join first dropped the buffer repair, by my mistake; I corrected it and used that join only to compare. The mutants of section 2 were run at 960fe257 unless said otherwise; the pins are the same here.

## 6. Runs

At this head: features.py rc 0, all 6442 checks passed; guard_pins.py rc 0; env_drift.py --all e6494df9f1 rc 0, "NO STALE FIXTURE: 57 committed fixture(s)"; structure.py, comment_ratchet.py, closure.py canonical and no-copies, claims against main: rc 0. class_ratchet.py rc 0 and mutation_table.py on the changed lines rc 0, both at c3f3c72f4e.

Whole, on the pieces themselves:

| piece | script | rc | last line |
|---|---|---|---|
| d21651edf9 | guard_pins, features_surface, open_meteo | 0 | 1029, 1460 passed; all open-meteo passed |
| bf5863b844 | closeout self-test, entities | 0 | 77 checks, 0 failed; 3498 passed |
| 1a48707ef8 | features_actuation, entities | 0 | 738, 3498 passed |
| 129ff01183 | guard_pins, debug_collect, entities, features | 0 | 1055, 238, 3497, 6440 passed |
| 6299060a26 | entities, features, config_flow_steps, doc_claims, features_actuation, features_inputs, features_surface, features_model, debug_collect, deployment_shape, class_ratchet | 0 | 3498, 6440, 1389, 494, 737, 405, 1460, 1166, 237 passed |
| 277b32a5ae | guard_pins, entities | 0 | 1080, 3501 passed |
| 7175ebbb1d | guard_pins, entities, boost_duration | 0 | 1055, 3501, 72 passed |
| 7175ebbb1d | features | **1** | stops at the first stand-in; cured at the head |
| 7175ebbb1d | class_ratchet | **1** | the red of its base 3321d46ddb; cured at the head |

Not run here: the other scripts the pieces reach, stopped when the boxes m2-suite-a, m2-suite-b and m2-stress took over the whole runs; among them entities.py at this head and stress.py whole. Their results are not part of this verdict. Red history was not read. No real Home Assistant.

## Lines per piece

- d21651edf9 clean
- bf5863b844 clean (note 6)
- 1a48707ef8 clean
- 129ff01183 clean, with 2ccffb1567 clean and 0675061164 clean (note 1)
- 6299060a26 clean (notes 2 to 5)
- 277b32a5ae clean (note 7)
- 7175ebbb1d clean; it repaired the second stand-in only, the third came with 3bebc3b5a7

## The list

- Blocks: none.
- Notes: 1 to 8 above.
