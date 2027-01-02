Fix done: fc2b9c5826e3a16818600dc91b0724d2dd68744d

R13-HELP-PAGE, step 1 of 4, as a first pull request: handoff-wip/r13-help-page. BODY.md and TITLE.txt are beside this file.
It stands on R13-ASSISTANT-REMOVAL (0b422d248b, merged in) and on main c28f5f7ed9. Remaining steps, on branches over it:
step 2 at handoff-wip/r13-help-page-2, step 3 at -3, step 4's first half at -4 (STATE.md has the heads).

## Two things for the lead at the merge
1. tests/structure.py has no breach and exits 2: class_excess_loc 13910 to 13879, max_class_loc 5421 to 5384 and
   module_excess_loc 16549 to 16544 are better than recorded and want `python3 tests/structure.py --record`. The brief says
   no re-recording, so it was not run. prepr refuses on this alone, and on the next point.
2. The contribution-licence box in BODY.md is unticked: certifying it is not this seat's.

## What the order asked
1. Paid, with no raise and no re-record. Tries: the page handed one snapshot of the house (help_page.source_of) instead of the
   coordinator, coord_footprint 2111 to 2062, dS -0.0283 to +0.0056; mixing_valve.published_view owns what the valve publishes,
   class_excess_loc and module_excess_loc under their budgets. The two rows had failed partly because the budget merge
   counted the removal's gain twice: 13920 and 16556 stood below what either parent measured (13930, 16588).
2. B5: each zone group's own lowest in force, also away and at night; group thermometers are named and counted. While updates
   fail no row shows an old value. C4: the pump's windows carry their fields' names in six languages.
3. Steps 2 and 3 are written, checked and pinned. Step 4: what the actions refused. Not built, each with its reason:
   - the commands row: it notes every write, and the write door (R13-SEAM-WRITE-DOOR) rewrites those places; carry C3 says to
     build it after the door's second pull request and leave the note in the door;
   - the versions row and the card tab: the approved design (section 7) gives the tab a design note of its own, with
     R13-CARD-HOUSE, and the versions row ships with it. There is no such note yet;
   - the known weakness tied to the season, or accepted (design section 7): not decided here, the text is as approved.
4. viewer.py decides who sees what. An answer's language is one of the six shipped, else Home Assistant's own.
5. Closures recorded (34 scripts), config_flow golden claimed with its direction, every new site pinned, the gate, prepr, body.

## Found on the way
- The plan's limits kept per step at the solve cost about 4850 Python calls a cycle on the event loop (tests/cycle_lane.py);
  they are now worked out when the page asks, 63 calls over the base.
- tests/help_checks.py is the design's own script. The removal left the script-run budget of 78 two above the count, which
  failed tests/entities.py on its branch; with this script the count is 78 and the check passes. No budget moved.
- README said `troubleshoot` answers optionally; it always does.

## Checks
- Full gate at 9c6994eeeb (MODE: FULL): every script passed but structure.py (above). After it: closures, and main c28f5f7ed9.
- Again at fc2b9c5826: env_drift --all (57 scenarios, no unclaimed drift), features_surface, config_flow_steps,
  features_cycle, guard_pins, cycle_lane, doc_claims, setup_check, help_checks pass. entities.py: 1 of 3529, main's own
  (dev/governance/dimensions/D16.md is over its token cap at c28f5f7ed9). The rest of the gate was not run again.
- The red history of the commits was not read here. The finder's probe.py and mine.py were not run again at this head: they
  call functions whose arguments changed. Their cases are in tests/help_checks.py by number.
