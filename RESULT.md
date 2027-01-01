Design done: 0fb1b3e8d284a9988a50d78fd3143868f380e7f6

Note: design.md on refs/heads/design/r13-day-record; prototype and harnesses under spike/, on main 49896741. All four points are settled with a run; none is refused.
The reviewer's rv/attack.py, extended, is spike/review_points.py.

1. Bundle: settled. `WITHHELD` in debugger.py keeps the record out of the bundle's `stores`; the store self-test still judges the file. spike/bundle.py, collector on: absent; with the rule emptied: present.
2. Clock: settled, with a small loss stated as accepted. Each row now names its quarter, and no row is dropped in bulk. Two wrong cycles, 400 days off: 192 old rows kept (was 2); full ring 1,342 of 1,344, ten cycles 1,326. Each quarter recorded on a wrong clock costs the one old row in its place.
3. Fault: settled. Every fact goes through one guard, `hear`, and the work is done in the cycle's own fenced step. A fault in any of five places leaves kWh, cost, action, next prediction, start counter and unload as without it; 5.70 kWh over six cycles (was 6.65).
4. Temperatures: settled. The reading at an interval's close stands for the whole interval: 192 of 192 at 10, 15, 30, 60 and 120 minutes. An empty cell now means no usable reading; the carry says so.
- Note, longest action: settled. Stretches are summed per action: 9 minutes wins over 6 with 0, 1 and 2 cuts.
- Note, start in the middle of a quarter: in the carry to R13-LOOK-BACK, unmarked in the record.
- Deferring the work to the cycle's step needed two cares, both measured: the flush takes what still waits, so the last interval is not lost at unload; and facts wait until the file is read (six hours unreadable: nothing lost).

Again, as in round one: 30 house runs, kWh equal and cost within 0.0002; totals identical to untouched main, 30 of 30. File 71 KB (was 64), memory 81 KB, 1 to 3 bytes a cycle.
Suites on the prototype: structure (no budget raised), finite_boundary, debug_collect, features_surface pass on the final code; features_cycle, features_dhw, features_model passed just before one last edit that only respells four sensor reads.
entities.py: 12 of 3,533 fail. 11 are the map, README, closure and census lines the note lists for the fixer; the template arm fails on untouched main in this box too.
Architecture score: dS -0.0139, coord_footprint 2070 to 2090 (round one: 2085); the pull request owes that metric a stated reason.
With design/r13-honest-saving-wip (89738d3728): applies, no budget rises.
Not run: the full gate, tests/stress.py, tests/features.py, a real Home Assistant core. brief_lint.mjs reads only JSON, so it did not check the note's paths.

Decisions routed by the review, still open:
- Owner: the record has no switch to turn it off, and it stays at a reset and after removal. With point 1 corrected, it is in Home Assistant's folder and its backups, and not in the bundle or diagnostics.
- Orchestrator: coordinator.py after R13-CALENDAR-AND-SMALL; ledger.py in turn with R13-HONEST-SAVING; the group also edits debugger.py, room_history.py and __init__.py.
Comms: one checkpoint push failed; the later heartbeats landed. The inbox showed no command.
