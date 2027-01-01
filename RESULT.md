Fix review: request_changes b524c0a33eb9ac779a81aacf47e06f2cd2cbd512 mutation-vacuous

Round 1. One check is missing; the production code is right as it stands and needs no change. The repair is the test-only patch at the end, proved here both ways. The later head 788116a2e0b95a6f8f0b361e7511e1d60c1474cc adds 18 mutation pins and nothing else, so this verdict reads the same there. The next round is only the delta of `tests/guard_pins.py`.

## Finding

F1. `slot_drivers._missed_floor` reads the record at the step the sentence names: `raises.at(list(kept.held).index(zone), k)`. With `k` replaced by `0`, `tests/guard_pins.py`, the new section of `tests/features_plan.py` and the whole of `tests/features_surface.py` stay green. Every new case holds its limit and its source constant over the day. "For the step it names" is the wording of #5066. With the mutant, a guard that starts at step 24, or a lift that grows from 0, prints a limit of 20.8 (20.5) with the source `none`: the reported fault again. The head itself answers `mold_guard` and `room_lift` there, on both solve paths. No mutation operator of the table draws this site, so the 18 pins do not cover it. It is the group's own gap, so it is repaired here and not carried.
Carry: #5066

## Points

1. Reproduced with the reviewer's own harness, 8 houses x 5 limits. Merge base: limit 20.8 (guard) or 20.0 (margin, lift) and no source, 32 of 32 raised cases. Commit: configured 19.5 and the right source in all 40. An independent oracle over 20000 random bands, margins, lifts and guards agrees except in 314 cases; the five printed were all an equal margin and lift, where either name is right.
2. Repaired where it is owned: `comfort_floor.solve_floor` records the raise from the arrays that build the floor, and both solve paths pass the same horizon's record. No threshold, flag or special case hides anything. The card leaves the sentence out only where both figures read the same.
3. Null controls: 32 solves on both trees (one and two zones, one and two stores, buffer, combi, with and without a written valve; limits off, guard, margin, lift), 55580 plan values plus the action, reason texts and cost. Largest difference 0, cost 0.
4. Update from v12.0.0: no stored form of `why_now` or of the record was found in the store, schema or snapshot modules (read, not run); each solve builds it. A floor without the two new keys keeps the plain sentence (card check, and its mutant is killed). No reset needed.
5. Reviewer's mutants: 36, each run without reused bytecode; 35 killed, F1 survives. They include all 18 sites the mutation table lists, and wrong values (setting off by 0.3, limit printed as the setting, wrong source, first zone for any zone, either solve path without the record). Each new check fails for at least two of them, except the one on the lift's share and the one on `stacked_raises`, seen failing for one each.
   `mutation_table.py --scope changed --max 0`: refused at b524c0a3 (18 unpinned, as the brief expects), passes at 788116a2. `structure.py` passes at both. No golden or claim file is touched; `card_drift.mjs` is green. VERSION, manifest version and release notes are untouched.
   Run on their own at b524c0a3, green: guard_pins, features_plan (692 checks), features_surface (1474), card.
   Scoped gate: `GATE_SCOPE=auto` at b524c0a3, mode SCOPED: 42 scripts green, 1 red. The red is `tests/typing_ruler.py`: 29 errors in config_flow, services, assistant_flow and repairs, none of them in this diff. The merge base gives the same 29 in the same box, so the change adds none; whether CI shows them was not checked.
6. merge-tree: clean with main (6a1af216), buffer-rate 9ab07730, emitter-jump c858fbcd and setpoint-climb 81a00e33. Conflict with late-quarter 20957512, in `tests/features_plan.py` only: both append a section at the end. Merge late-quarter first, since this branch needs a commit anyway, and keep both sections.
7. `BODY.md` names 788116a2, closes with `Closes #5066`, and holds only the figures of the issue. The body lint was not run here, and the red history was not read.

## Notes, not blocking

N1. `configured_c` is the band's own floor at that step. Under an economy widening or an away set-back it is the lowered floor, which is not a number the user finds in the settings; the payload comment calls it "the one in the settings then". Read from the code, not run.
Carry: dismissed: true of the band in force
N2. The repair notices list the possible sources and do not name the one in force; the body says so.
Carry: dismissed: no limit printed there
N3. The German notice addresses the reader as "Ihre" in texts that otherwise say "du" ("Verschiebe", "prüfe"). The file already mixes both.
Carry: dismissed: wording already mixed

## The patch for F1

Green on the commit; with `k` replaced by `0`, `guard_pins.py` fails on exactly the new check.

```diff
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index a6a9edab93..3fcccbc3d1 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -19414,6 +19414,10 @@ def _r13_floor_raise_pins() -> dict[str, bool]:
 
     now = [datetime(2026, 1, 15, 14, tzinfo=timezone.utc)] * 2
     house, tank = (sd._missed_floor(z, plan(22.0), plan(20.0), now, 0.25, one) for z in ("house", "hot_water"))
+    # The step the sentence names is the one whose setting and source are read: here the second of two that differ.
+    late = cf.FloorRaise(np.array([18.0, 19.5]), np.array(["none", "mold_guard"]), None)
+    missed = plan(20.0)._replace(held={"house": (np.array([21.0, 20.0]), np.full(2, 21.0))})
+    second = sd._missed_floor("house", plan(22.0), missed, now, 0.25, late)
     stacked, bare = (cf.stacked_raises([r]) for r in (one, one._replace(room_lifts=None)))
     return {
         "comfort_floor.raised_by: a guard at the margined floor leaves the margin named, a guard over it is named, a clipped "
@@ -19426,6 +19430,8 @@ def _r13_floor_raise_pins() -> dict[str, bool]:
         "slot_drivers._missed_floor: a room's setting to a tenth and its source, hot water neither": (
             (house["limit_c"], house["configured_c"], house["raised_by"]) == (21.0, 19.5, "mold_guard")
             and "raised_by" not in tank and "configured_c" not in tank),
+        "slot_drivers._missed_floor: the setting and the source are those of the step it names": (
+            (second["configured_c"], second["raised_by"]) == (19.5, "mold_guard")),
         "comfort_floor.stacked_raises: a single group is one row, with or without a lift": (
             stacked.at(0, 1) == (19.46, "mold_guard") and stacked.room_lifts is not None
             and stacked.room_lifts.tolist() == [[0.1, 0.2]] and bare.room_lifts is None),
```
