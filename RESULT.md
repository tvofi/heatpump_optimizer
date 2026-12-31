INCOMPLETE: R12-OWNER-COMBI-LAYERED only; the other groups follow

# route-r12-carries-heating

## R12-OWNER-COMBI-LAYERED

Built at 3e0d92eee2 (pull request #5033), released in v12.0.0. `custom_components` at 3080188d92 equals the accepted head 6d1eb7ec38 but for the version in manifest.json and the card.

| carry | half | disposition | proof |
|---|---|---|---|
| 0 owner's words, 25 December | 1 acceptance: not worse than v11.2.0 on the matching house | implemented d04c3bef18 | Run again here on 3080188d92 and ab7f45c2ad with the harness of probe/pre-t-field-house-final (four of its lives). -10 C: cost 175.8 against 259.9 over four days, hot water missed 0.00 against 0.56 K.h, no room under its minimum in either. 7 C: 63.9 against 90.7, 0.035 against 0.038 K.h. All four equal the published figures to the last digit. |
| 0 | 2 matrix of store kinds, piping and pumps | moved R13-COMBI-QUICK-SETUP | Coil, uniform and tank-in-tank stores with one or two probes are measured; the rest of the list is not. |
| 0 | 3 existing installs move over without a new question | implemented 3e0d92eee2 | Lines read: `store_as_two_tanks`, thermal_model.py 1222-1241. An unasked store is planned as layered; a repair notice asks once. |
| 0 | 4 a known limit, no regression | dismissed: a statement of history that asks for nothing | - |
| 1 evidence of the live set-up | whole | implemented d04c3bef18 | A house with the combi option off comes back unchanged from `store_as_two_tanks` (its first return). That set-up, two ordinary tanks on a layered store, is the `split` arm below: 0.48 and 2.99 K.h under the minimum over four starts, 0.52 and 2.40 at e404079adf. |
| 3 first measurement | whole | implemented d04c3bef18 | Table below: the rooms went 141 and 145 K.h under with the option on, now 0.02 and 1.20. Planned heat the pump refused fell from 149 and 158 to 16 and 36 kWh. |
| 4 the pump's own start line | whole | implemented d04c3bef18 | Lines read: the plan drops a charge the pump would not start (dhw_start.py `place_startable`, called at dhw_planner.py 1128, from `dhw_start_below_c`), and the arbiter opens a run on the same line (`charge_open`). It needs the pump's hysteresis to be known; where it is not, every charge counts as startable. |
| 5 the judge's COMBI list | whole | implemented 3e0d92eee2 | 15 rows in decisions.tsv at b752a0e03207. Gone: the six of the flux exchange and the three marked REMOVE. The three MERGE rows run on the one zone engine (`simulate_step` returns `step_implicit_nzone`; `_valved_flows` has one body). The three left, `outlet_bounded_kw` twice and `tank_charge_rate`, hold the pump's outlet limit; the mutation ledger holds killed mutants for both (3 and 6). |

Of the group's 11 carries six were marked before this job.

### Issue #4932

The fault is gone in v12.0.0. The issue's own harness (ciproxy/job-layered-text-e404079a) was run again on 3080188d92, 40 lives of 40. It got three changes: the entry migration v12 makes, the new name of the store flag, and, with one probe, the lower level read from the previous plan as the coordinator does. K.h under the room minimum, summed over four starts:

| store | option on, e404079adf | option on, 3080188d92 | two tanks, 3080188d92 |
|---|---|---|---|
| layered 10 K | 141.18 | 0.02 | 0.48 |
| layered 21 K | 144.51 | 1.20 | 2.99 |
| about 6 K | 0.00 | 0.00 | 0.00 |
| fully mixed | 0.00 | 0.00 | 0.00 |

- Rooms: no row is colder than the same house set up as two tanks, which is the issue's second condition.
- Mixed tank: its rooms are as before, its hot water is not. The house here leaves the store question unanswered, so it is planned as layered. Its probe is 1056 K.h under 45 C against 456 before, equal to the two-tank set-up (1041). Heat missing at the tap is 0.91 against 0.70 kWh. The issue's third condition (a mixed tank keeps its result) is therefore met for the rooms only. With the question answered "uniform" it was not run here; the field-house record has it.
- Setup text, the first condition: not checked here.
- Limit: the two code states also differ in all else merged between them. Limits of the house harness apply; no installation's data.
