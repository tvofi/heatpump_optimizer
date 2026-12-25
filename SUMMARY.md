# A4, control and lifecycle: special cases added in round 12

Of 348 added or changed items, 27 can go, 37 fold into a more general rule, 26 are unproven and 214 stay. The other 44 are moves or the same rule rewritten. The removals save about 70 lines and 38 branches. The architecture score hardly moves: +0.0012 for the nine unused arms and the overflow merge together, the only set scored.

Range: v11.0.0 `8178ae9f` to v11.1.0 `638ef80f`, ten modules. No product file was changed.

## Census

`python3 census.py <old package> <new package> coordinator pump_arbiter off_restore freq_control duty_switch entry_tasks worker_pipe store solve_gate inputs`

It prints 348 rows, and `table.tsv` holds 348. A row is a new function, class or module constant, or a condition whose text the old module did not have. All conditions are counted, not only those on the brief's topics.

| verdict | rows |
|---|---|
| KEEP | 214 |
| MERGE | 37 |
| REMOVE | 27 |
| UNPROVEN | 26 |
| OUT: moved, or the same rule rewritten | 44 |

63 of the KEEP rows rest on a measurement here. The other 151 were judged by reading the code and its callers; the column `experiment` says `read` there.

## What was measured

Each item was taken out alone on a scratch tree and the production functions driven with and without it. Every probe ran twice untouched, and the null was equal both times. "Red" counts checks that newly fail in the scripts that ran.

| item | with it | without it | red | verdict |
|---|---|---|---|---|
| `duty_switch._kept_minutes`, `late_min` | a pass 1 to 60 s late still runs the 10-minute hot-water leg | leg skipped, 5 of 5 late passes | 1 | KEEP |
| `coordinator._longest_h` | 120-minute install: 12 house-loss intervals a day | 0 | 0 | KEEP |
| `store._saved_back` | second start after a clock that was ahead: slab seed 22.0 °C | 29.76 °C, and the outage recovery is lost | 1 | KEEP |
| `coordinator._fold_cop_evidence`, envelope test | hot-water intervals set no cap on space power | cap 4.524 kW against 5.0, 9.5 % lower | 1 | KEEP |
| `pump_arbiter._idle_row`, tank gate | idle step on a held supply: tank set-point 40 °C | 48 °C, so the tank charges | 3 | KEEP |
| `pump_arbiter._row_mode` | Block Space Heating: hot-water mode | stays in Heating, also where the mode is the only lever | 2 | KEEP |
| `pump_arbiter._note_taken` | Off restores the person's 47 °C | the old 40 °C | 1 | KEEP |
| `pump_arbiter._flow_target`, comfort line | comfort, hot water pinned off: water 35 °C | 43 °C, from a plan comfort does not follow | 1 | KEEP |
| `entry_tasks.abandoned` | a task that outlives the unload writes nothing | one switch write by the old run | 1 | KEEP |
| `pump_arbiter._send_again` | set-point rewritten 0 s after switch-on | 45 to 60 s after, same value | 2 | REMOVE |
| `pump_arbiter.recut_late` | the new step's displace or valve value | the old step's, 60 s at most, then the tick corrects it | 1 | REMOVE |
| `store._incomplete` and `required` | a receipt line without `sek` is dropped | KeyError on load; no released writer makes such a line | 2 | REMOVE |
| `worker_pipe`, reply size cap | a frame declaring 10 GB is refused | the read is asked for; only a corrupted reply does this | 0 | REMOVE |
| nine arms no production caller reaches | - | every production value the same | 4 scripts stop early | REMOVE |
| `store`, zone-loss declarations | - | nothing writes or loads them | 0 | REMOVE |
| `entry_tasks`, two "no task" arms | - | only a test stub returns no task | 6 of 8 scripts | REMOVE |
| `worker_pipe`, two "no descriptor" arms | - | the worker's pipe always has one | 0 | REMOVE |
| `solve_gate.gate_for`, nested `getattr` | - | only a test double has no entry | 2, and 1 double | REMOVE |
| `pump_arbiter._observe`, lapse arm | 5 of 12 ledger rows read baseline after a lapse | none; no write moves | 1 | MERGE |
| `pump_arbiter._served`, frost lease | after a frost hold: hot-water mode | Heating + DHW; no bound broken | 0 | MERGE |
| `store._bound_epoch`, text arm | draw-map row a year ahead: a steadiness figure 0 min | 20 min; the rows used are the same 2 | 2 | MERGE |
| `coordinator._predicted_next_room_temp` | experiment on a 60-minute install: 0 pairs | 11, each a 60-minute prediction against a 30-minute reading | 1 | MERGE |
| `inputs`, four overflow tests | act only near 1e306 | the plain merge tried moves 3 results there, none at an ordinary value | 1 | MERGE |
| `off_restore.async_restore`, in-flight keys | - | nothing moved at 120 cut points of the one path driven | 0 | UNPROVEN |

The nine arms are `coordinator` 1706, 2896, 4815, 6669, 9379 and 10217, `pump_arbiter` 1213 and 1511, and `freq_control` 182. The tenth tried, the unset-entity arm in `_pv_export_price`, stays: a test forbids building a reader there.

**Controls.** Five sound items passed the same bar; each moved the delivered value when taken out:

- the write fence `off_restore.writing`: a write raced by an unload left the switch off
- `pump_arbiter._settled`: a pump's off-state 25 °C was taken as the person's set-point
- the unread-file block in `store`: 1234 kWh was overwritten by 0
- the deadline in `worker_pipe.send_job`: still blocked at 8 s instead of refused at 2 s
- the price-cover test in `_fetch_tibber_prices`: no price now instead of 1.0

A sixth, the wait for in-flight writes in `EntryTasks.end`, also passed. The planted branch in `_planned_duty` moved nothing in 24 states and no check, so it comes out as REMOVE.

## Removals, by fixer

| group | take out | lines | branches |
|---|---|---|---|
| F1 arbiter | `_send_again` with its call; `recut_late` with its calls | 14 | 10 |
| F2 store | `required`, `_incomplete`; the four `zone_loss_*` declarations and the `slug` kind, unless the N-zone writer lands first | 25 | 14 |
| F3 worker pipe | the size cap; the two no-descriptor arms | 23 | 3 |
| F4 arms only tests reach | the nine arms; the two "no task" arms; the nested `getattr` | 8 | 11 |

F4 needs the test doubles repaired first: the stub's `async_create_task` must return a task, and the doubles must pass a reader, a snapshot, four price values and an entry.

## Merges, by fixer

- **M1 arbiter:** lease the served duty once on every path, and record it there for the ledger. This covers `_observe` and `_served`.
- **M2 off restore:** `async_arm` asks `may_write()` and adds `busy`. Each registration carries its own plain name.
- **M3 inputs:** one overflow test in the unit converter, with its own refusal so that the reason stays "not a number". `step_bounds` and `on_entity_grid` share their rounding. `_begin` records unless told not to. `StateLookupHass` keys its log latch on something that lives longer than one call.
- **M4 store:** drop a draw-map row that is ahead in `DrawRange`, as `room_history.drop_ahead` does. `_log_off_domain` uses `_where`. `_LEARNER_SENSORS` and `SENSOR_LEARNERS` become one list.
- **M5 coordinator:** predict the room over the interval in force. One function answers "the store cannot deliver tap water" (3 places), one "the fee entity is unreadable" (2 places), one the pairing limit. The literal `(MODE_AUTO, MODE_ECONOMY)` tests in four other modules read `SOLVING_MODES`. `_store_admitted` and `_apply_split` use what already exists.
- **M6 solve gate:** the coordinator names the failure when it raises, so `_fetch_failure` does not parse two translation keys.

## Unproven

| item | rows | to settle it |
|---|---|---|
| `coordinator._async_learn_splits` | 5 | returns at most one zone at this head; 82 lines became 116. Settle it with the N-zone work, not alone |
| `off_restore.async_restore`, in-flight keys | 4 | drive a disinfection write, which arms no baseline, against an Off |
| `coordinator._raise_cop_issue` | 5 | the old and new cost figure on days 1, 3 and 15 of a month |
| `store._rewritten` | 5 | replace it by an empty list; run `tests/entities.py` and `tests/finite_boundary.py` |
| issued-forecast rows for the debug bundle | 5 | take them out; run `tests/debug_collect.py` |
| `coordinator._best_effort_cycle_step`, cap of 64 texts | 2 | raise one new error text a cycle for a year of cycles; read the size |

## Also seen, by reading only

- `coordinator._current_grid_fee_value` gives no fee when the fee entity is unreadable, but the solve still plans with a fee of zero (`grid_fee.fee_vector`). The shown price and the plan then disagree.
- `StateLookupHass` is rebuilt on each use, so the warning about a reading from the future repeats instead of being said once.
- `off_restore.async_restore`: a key that arms after the snapshot may be restored without the record being saved. Not reproduced.

## Limits

- **`tests/entities.py` is partial.** The untouched run and the "no descriptor" run both hit a 1500 s cap on the shared box.
- **`tests/features.py` was not run whole for any item**, and `features_plan.py` and `features_model.py` ran only for some. The red counts are lower bounds.
- **`tests/dst_checks.py` shows 8 failure lines on the untouched tree here.** The cause was not looked for, and no verdict uses it.
- **No cost figure:** the commit messages gave no product measurement for these items, and no closed-loop cost run was made. No KEEP claims a cost gain.
- **The nine arms** were taken out as one set, not one by one.
- **The facts in columns 5, 8, 9 and 10** of the table were read from the code by helper seats. I did not re-read each one.
