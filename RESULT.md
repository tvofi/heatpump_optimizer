Design review: approve 0fb1b3e8d284a9988a50d78fd3143868f380e7f6

Second round. Base 4989674191 plus spike/prototype.patch. Read: the delta from 49ce89f2dc and the first review's points. Own script: rv/attack2.py (output per zone beside it); the designer's three scripts were run again.

## The four points
1. Bundle: settled. `WITHHELD` is read at the one place the bundle lays out `stores`. Collector on: absent; rule emptied: present. The self-test still judges the file.
2. Clock: settled. Two wrong cycles, 400 days ahead or behind: all 192 old rows kept (was 2). Full ring of 1,344: 1,342 after two, 1,326 after ten, as the note says. The loss is stated as accepted.
3. Fault: settled. A fault in each of five places: 0.95 kWh, cost 1.377, action, next prediction and start counter as without one; 5.70 kWh over six cycles (was 6.65).
4. Temperatures: settled. 192 of 192 quarters at 10, 15, 30, 60 and 120 minutes; the carry to R13-LOOK-BACK says what an empty cell means.
The first review's two notes: stretches are summed (A wins with 0, 1 and 2 cuts); the partly covered quarter is in the carry.

## Attacked by own run
| attack | result |
|---|---|
| update from v12.0.0 | no record file: loads empty, no error. 29 room_history files (one full, 28 with a cell at or just past each bound) read the same by main and the prototype: 15 whole, 14 with a column refused |
| a damaged record file, five kinds | an empty ring each time, nothing raised |
| restart at minute 13 of a quarter, with the unload's save | old rows kept, the open quarter added to (0.4433 of 0.4750 kWh; one minute unsettled). The reason of that quarter is wrong: note 1 |
| the same without that save | rows since the last save are empty, none wrong |
| clock change, autumn and spring, 26 h, at 10, 30, 120 min; zones Stockholm and Kathmandu | 104 of 104 quarters equal, 49.400 kWh and all run seconds, the same as the ordinary day |
| second writer | `run_action` has one caller, `adopt_action`; no other code adds to the kWh totals while running (the other write is the restore) |
| sun's share, surplus 0, 0.8 and 5 kW, export price 0.3 and -0.1 | the record's cost equals the ledger's in each (rv/sun.py) |
| released entry | no subscriber left after `detach` |
| design/r13-honest-saving at 25fa82a288 | its patch applies on top; no budget rises, one falls and has to be recorded |

Suites on the prototype: structure passes with no raise, debug_collect 238 checks, finite_boundary 168 checks (with spike/tests.patch). measure.py again: 30 of 30 null controls equal, cost within 0.0002.

## Decisions still open: no fixer starts before both are ruled
- decision: owner. The record has no switch to turn it off, and the file stays at a reset and after removal. It is in Home Assistant's folder and its backups, not in the bundle or the diagnostics.
  Carry: R13-DAY-RECORD
- decision: orchestrator. coordinator.py after R13-CALENDAR-AND-SMALL, ledger.py in turn with R13-HONEST-SAVING, and the files beyond the roster's three: debugger.py, ledger.py, room_history.py, __init__.py.
  Carry: R13-DAY-RECORD

## Notes for the fixer
1. Rule 3 does not hold over a restart. `Held.tally` starts empty, and `_acted` writes over the reason loaded from the file: an action held 12 minutes before a reload loses to one held 2 minutes after it (without a reload it wins). One quarter per restart. Keep a loaded reason, or save the tally; the planned "restart mid-quarter" test should assert the reason, not only energy.
   Carry: R13-DAY-RECORD
2. In `measure.py` the houses "solar cells", "capacity tariff" and "room list" record no temperature at all (0 of 192). For the room list, section 4 says `room` is the list's mean; no run shows it. And "solar cells" has a fee but no surplus. Give those houses readings and a surplus in the test.
   Carry: R13-DAY-RECORD
3. A record first made after `detach` leaves one subscriber that holds the coordinator. It takes a set-up that ends before any action was adopted, and an action adopted after that.
   Carry: dismissed: no caller found that adopts after release

Not run: the full gate, entities.py, stress.py, features.py, the archscore, a real core. No token count is reported by this harness.
