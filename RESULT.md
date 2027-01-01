Fix review: merge c626824436f5d5c9c7278bab654d79bab4a16707

Instruments: seats/D17-s2/loop_return.py is the finder's; r13_loop_reading_null.py and its --upstairs arm are the builder's;
ev/update_arm.py, ev/topo_enum.py and the mutants are this reviewer's. Base f7caa76e9c, whose custom_components equal origin/main's 4989674191b5.

1. Finder's harness, 38 C, radiators below and floor heating above: 0.00 kWh at the base, 16.54 at the head, 16.54 without the sensor. All seven
   readings (none, 21 to 45 C) give 16.54 at the head. One-zone radiators 18.06 and the mirrored house 21.28 at both ends (ev/finder-*.txt).
2. Which houses change: 200 settings (one or two zones, each floor's answer, emitter lists) in both trees; exactly 3 differ, each a house whose
   only slab is upstairs (ev/topology-diff.txt). A house of zone groups counts as floor heating below, so its answer stays (read: told_entries).
3. Null matrix, 96 houses, no sensor, 27 C and 38 C, two cycles: 0 of 96 houses without the sensor differ, and 1 of the other houses' 160
   sensor arms; 32 of the fault's 32 arms do. Of those 32, 32 were unlike the house without the sensor before, 0 are now. The harness sees:
   in 49 arms of other houses the sensor does act (ev/null.txt).
   The one other arm (radiators on both floors, smart_read, no tank, 27 C; 96.07 to 95.90 kWh) has no slab in either tree. Repeated twice in
   each tree, all readings, every row is byte-identical (ev/one-house.txt): not the change. Cause not found; the box was fully loaded then.
4. Mutants of the three changed lines: 11 of 11 killed by features_model.py or guard_pins.py, among them the base's own line put back
   (ev/mut.txt, ev/mut2.txt). Two of slab_keep's die by a KeyError that stops features_model.py, not by a named check.
5. A restart in the middle: six hours at 38 C, disk kept, 15 minutes off, six more half hours: every plan and slab equal to the house without
   the sensor, before and after (ev/update-restart.txt).
6. The first hours after v12.0.0: see note A.
7. What a house loses with the sensor in the upper loop (--upstairs, against an ideal reading): nothing where the model's transfer is right;
   0.5 to 0.6 K after a day where it is a fifth less or a quarter more; 5.7 K at first where the slab starts 6 K warmer, 2.3 K after 4.5 h.
   In plan terms, from item 1's base: a true 25 C reading planned 12.68 kWh, now 16.54. The help text and two docs now say it is not used.
8. The three reversed checks (features_model.py, guard_pins.py twice; commit 85e31d4391 names them) took the only slab for the sensor's; the help text
   puts the sensor "on a lower floor heated by radiators, in the radiator loop". The reversal is right.
9. Siblings that read this sensor: read_fields' other callers (reading_ok, modelled_slabs, _propagated_slab) follow the new answer. flow_anchor
   and setup_check take it as water, not as a slab; flow_meter offers it on one zone only. None has the fault.
10. Gates at the head: features_model 1266 ok, guard_pins 1248 ok, structure passes, env_drift --all: no unclaimed drift, no stale fixture.
    entities.py: 3533 ok, rc 0, the features freeze among them.
    VERSION, manifest, notes and golden files untouched. merge-tree onto origin/main is clean. All six languages carry the new sentence.
11. The delta since 9a93d4e6fc: two mutation pins and the harness's --upstairs arm; no production code.

Note A: transitional: v12.0.0 stored the sensor's water as the slab (39.0 C after six hours) and learned a loss scale from it (1.10 against 0.90).
   The fix takes both back. With the room held at 21 C the first half hours after the update plan 0.00, 6.47, 8.48, 10.70, 12.16 kWh; a house
   never given the sensor 14.69, 13.60, 13.32, 14.12, 14.28; staying on v12.0.0 6.30, 0.00, 0.00, 0.00, 0.00. So the first hours still plan too
   little, then too much. In closed loop (a model house follows the plan; 12 h on v12.0.0, then 24 h; ev/closed-loop.txt) the room goes from
   18.94 C to 19.92 in 5 h and stays at 19.4 or more; on v12.0.0 it stays between 18.5 and 19.4. The loss scale rises from 1.00 to 1.22 in
   12 h and is back at 1.03 after 23 h. A day's transient that leaves no hour colder than without the fix, so no block. Nothing in the
   change or its text says it; the release notes can. Removing the sensor does not shorten it.
Carry: #5176
Note B: dead-branch: above_room_limit's "no limit" answer applies to a radiator loop below, whose reading now moves no slab: with the branch
   taken out the finder's 16 rows are identical. The help text still explains that limit at length beside the new sentence.
Carry: #5176
Note C: shown-value: in such a house with the sensor, Slab Temperature (Estimated) is on by default and now always unavailable, as it is without the
   sensor; README says "unavailable until it feeds the model", which here is never.
Carry: #5176

Not done: the CI mutation table, the scoped gate (CI's), and the red history of the branch's checks, which was not read here.
