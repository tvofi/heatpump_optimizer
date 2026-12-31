Design: 1670858cb9ec5a4a03851ffb8ce70f0845539301

Version 4 of the help page's note, on refs/heads/design/r13-help-page-v4: `design.md` and `spike/`. No production code, no pull request. Ground v12.0.0, d04c3bef186f3f4df0bc8d4eead12773a32b869c; the package is the same at main 718a1296a75310becb712074a1a93a5ffbb8ff2e.

| point of the brief | done | where |
|---|---|---|
| 1 the store's own sensor | `hot_water` and the start of `plan_dhw` go by `store_probes(...).direct_dhw`. Six one-sensor combi houses added: three stores, one and two zones. 48.0 °C is read as the hot water, and in two zones the weakness is named with a cold tank | design.md section 2; spike/plan_start.py, spike/houses.py |
| 2 the plan's start | `PlanStart(house, lower_floor, tank)` in the new `plan_start.py`, kept as `HubWriteBuffer.start` in `solve_pipeline.py`, written only by `commit`. None after a restart, and after a reload, until the first plan | design.md section 2 |
| 2 the test | sensor dead, solve, sensor back, publish without a solve, for each of the three facts and for a one-sensor house: Cannot tell. The same after a solve that fails; Fine after the next plan | spike/test_v3.py part 4 |
| 3 the two checks | the lower floor check sets the new fact; the room average check asks the function that writes it | spike/test_v3.py part 1 |
| 4 shorter | 1674 words. Version 3 had 1999 before its table, which is now the generated spike/rows.md. **Still over two pages:** what is left are rules | design.md |

## Measured

- `test_v3.py` and `test_page.py`: all ok on v12.0.0, 29 houses, 99 solves with one sensor silent. All eight mutants fail as they must; two are new ("today's reading as the start", "only the hot water setting").
- The wiring was tried for real on a copy of main, not published: `tests/structure.py` finds no metric over budget; `max_class_loc` and `module_excess_loc` fall by 14 each, because `_reading_ok` leaves the coordinator class. In two houses the start then came from the package itself, and changed only with the next plan.

## For the reviewer

- Changed beyond the two points, because they follow from them: the text for "no plan" in the two plan rows (it must also hold after a reload), two texts that said a sensor "does not answer" now, and step 1 of the building order, which now touches `coordinator.py` and `solve_pipeline.py`.
- A sensor that falls silent after a plan leaves that plan's Fine standing; the row `sensors` names the sensor.

## Open

- Who may read the page: decision: owner. No ruling on record; it must be quoted in the note before a fixer is dispatched.
- Carries are in design.md section 7.

## Not done

The gate was not run on the trial, only the structure ratchet and the two houses. Planted: the cold tanks, and the figure 0.0 in two of the four returned-sensor houses. The null control on the payload is planned for the fixer, not run. No red history was read: there is no pull request.
