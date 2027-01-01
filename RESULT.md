Fix review: request_changes a5659b528068c89df7bed69889e175335e3ab58c class-open: zones answered in the options form are released at the house's floor, not their own; and the mutation ledger holds three rows the tree no longer matches

Round 1. Head a5659b5280, base f7caa76e9c (merge base with main 4989674191). `git merge-tree` with main: clean. HEAD in ev/HEAD.txt.
Instruments: F2 is the finder's (h_findings.py, sha1 7fb2fb46ef). The five scripts in harness/ are this reviewer's, run with the finder's rig.py and `PYTHONPATH=<their folder>:tests/hastub` from the tree measured.

## Blocking

1. A zone with its own target is judged at the house's floor (production). The options form and the assistant store a zone's day and night target and never `comfort_min_c` (`zone_answers.build_groups`). The plan gives such a zone its own floor (`zone_solver.with_house_band`). `away.delivered_floors_c`, which the new release line reads through `floor_rails`, does not call it, so every such zone reads the house's minimum.
   Settled by harness/zones2.py, house minimum 19, zones built by `build_groups`, block pressed, room stepped down:
   | first zone | plan's floor | floor read by the block | correct line | base f7caa76e9c | head |
   |---|---|---|---|---|---|
   | day 17, night 17 | 16.5 | 19.0 | 15.3 | held at 17.25 and 16.25 | released at 17.25 and 16.25 |
   | day 18, night 17 | 16.5 | 19.0 | 15.3 | held at 17.25 and 16.25 | released at 17.25 and 16.25 |
   | day 23, night 23 | 22.5 | 19.0 | 21.3 | held at 18.25 | held at 18.25 |
   The first two had no fault in v12.0.0. At head the block is refused at 17.25, above the 17 degree target of the zone, and a refusal lasts at least 60 minutes. The third keeps the fault of #5108.
   The branch's per-zone cells set `comfort_min_c` by hand, a shape the form never writes, so they pass.
   Tried: `with_house_band(opt_config, zone)` around `zone` in `delivered_floors_c` (one line, as `zone_solver._entries` does) makes the floors read equal to the plan's and corrects all three rows. It also moves the circulation pump's rail, so it needs that rail's checks.
   Carry: #5108
2. An unheated first zone gives the block another zone's floor (production). `floor_rails` leaves out groups without an emitter, so `rails[0]` is then the next group, not "the group the indoor thermometer stands in" as the docstring says. The form offers "none" as emitter for any zone.
   Settled by harness/matrix.py: first group unheated with floor 12, second at 21: room 15.5 to 19.75 held at base, released at head (18 cells plain, 18 on resume, at 5 degrees outside). With the line of point 1 applied the form's own zones show it too (floor read 20.5, own floor 11.5). `early_cutoff._other_zone_cold` already handles this case.
   Carry: #5108
3. The mutation table cannot run at this head (tests). `mutation_table.py --scope changed` and `--pin-killed` both stop at REFUSED: `boost.py:_space_floor CMP_BOUND 257b528f` still pins the old line, and the two `_guard_floor_hold` rows (CMP_BOUND and RETURN_DEL, 333cc43d) had their text edited but keep the old line's hash in their names. `--pin-killed` is what CI's autofix runs, so CI does not repair it. Remove the three rows and re-pin. Five sites are then unpinned: boost.py:1164 (two), boost.py:1172, coordinator.py:6231 (two).
   Carry: #5108

## Settled, no fault

- Finder's harness F2: base 2.25 K, head -0.25 K. Perturbed: base 0.3, head -0.3. Same numbers as the issue at base.
- Release test, 15392 cells at both ends (one zone, two floors, six group layouts, floors 14 to 22.5, away, no indoor reading, 5 and -15 degrees outside, plain and resume): 832 differ, every one is heat let through earlier; none is released at base and held at head. Floors 14, 15, 16 and 16.5, and away to 16, are identical: the 15 degree guard stands.
- First hour after updating: blocks pressed in v12.0.0, its stored data booted at base and at head. Floor 19 with the room at 17.0 or 16.0: head lets the heat on in the first cycle, the block keeps its stored end and ends on time. Floor 19 at 20.5 and at 15.1, floor 16 at 16.5, floor 14 at 15.5: every line identical to base. No error.
- Restart in the middle of a hold-off: no error. The hold-off itself is not stored, at base as at head.
- No block pressed, four houses, 6 hours: every write and every published action identical to base.
- Fixer's mutation proof: the old line restored is killed. My mutants: no 15 guard, no widening, last rail, lowest rail, air for floor, no margin, no resume margin: all killed. These ran on block_duty.py and the no-indoor-reading, resume and #5108 sections of features_actuation.py cut into one file (8 checks, green unmutated); air for floor ran on the whole script.
- Two survivors, both without effect on any value: `else 0.0` for the empty-rails fallback, and a plain subtraction for `widened_floor` (the outer `max` covers both).
- Whole scripts green at head: features_actuation.py, block_duty.py, structure.py. Closures: no script whose closure holds boost.py lacks zone_solver.py, the one new module import.
- VERSION, manifest, notes heading, budgets and claim files: untouched. The two changed checks in features_actuation.py are named in the body.
- Sibling places: the hot-water block reads the configured tank minimum; `ECONOMY_ABSOLUTE_FLOOR` has no other use as a release line.

## Notes

- Note: body: "With no space block pressed the rail is not called" is not so: the switch's `block_release` attribute asks it while the switch is off. It now shows "the room is at the safety floor" at floor 19 with the room at 17. Nothing is written by it. Carry: #5108
- Note: tests: `_Coord` in block_duty.py gains `floor_rails` twice. Carry: #5108
- Note: night: the line uses the day floor at night, as the body says; with a night drop over 1.5 K the block is let go above the night floor. Carry: dismissed: stated in body

## Runs named as open in the builder's record

- Scoped gate: 35 scripts selected. Run in part as one gate and the rest one by one at the same head, then the gate was ended as a repeat. All 35 pass: features.py (1654 s, the one the builder's run timed out on), entities.py (3533 checks), features_actuation.py, features_plan.py, arch_score.py, env_drift.py --all, golden.py in drift mode, card_drift.mjs, guard_pins.py, manual_plan.py, harness_headers.py and the others.
- Mutation table: refused at the head as committed (point 3). With the three rows removed, `--pin-killed` limited to block_duty.py and guard_pins.py kills four of the five new sites. The fifth, boost.py:1164 CLAMP_DROP, is killed by features_actuation.py (the cut file above). The table over all 32 drivers was not finished.
- Closures: not re-recorded; only the reading above.
