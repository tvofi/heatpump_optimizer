Fix review: request-changes 1ade50c94c747bd4c34e27a1158faa7b4cba4deb
Seat: 43d90d82b66b
Six faults planted in production, each run on hand-made houses of its kind (1 on 3 houses, 2 on 2, 3 on 2, 4 on 5, 5 on 5, 6 on 2); faults 3 and 6 also lived a followed day. Two of six are found.
| planted fault | what the tests print |
|---|---|
| 1 two-floor houses: tank asked 6 °C low | FOUND: `tank set-point: asked for 49 °C in a step that heats the tank to 55 °C (28 min)`; `release: number.curated_tank_setpoint left at 49.0, found at 55.0` |
| 2 silent switch not given back | FOUND: `release: switch.curated_cap_limited left at on, found at off` |
| 3 two-floor houses kept 4 °C colder (plan down to 14.5 °C) | missed: ok, and its followed day ok |
| 4 minimum temperature ignored, 16 used for 19 (plan down to 15.7 °C) | missed: 5 houses ok |
| 5 day hours read in UTC, also with the suite set to Stockholm; or 6 h late | missed: ok |
| 6 power tariff turned round (peak cost 131 to 260 in the plan) | missed: 2 houses ok, followed day ok |
Control: the hot-water schedule made wasteful is FOUND by the followed day: `CONF_DHW_SCHEDULE_ENABLED costs 168.937 or more on than off`.
**B1 blocks (design-trace-missing).** The feature-off day can only turn off 4 switches: COP learning, hot-water schedule, price prior, staleness. That holds for all 25 followed houses; the 29 switches shipped off are never the one turned off, nor are away, quiet hours, tariff or solar. Turning COP learning off gave the same plan to the bit. The design rotates over every switch a house has on. The night does not say what it left out. Carry: R12-OWNER-SETUP-TESTS
**B2 blocks.** The NOT COVERED list is not true: 140 of 315 settings are stored in no house (weekend comfort, holidays, tariff hours and months, frost hold) and none is named, because only stored settings are looked at. The MQTT heat curve and the GCHV night registers are missing from the devices in the same way. Carry: R12-OWNER-SETUP-TESTS
**B3 blocks.** No check holds a room against its minimum, in the plan or in the followed day (faults 3 and 4). Carry: R12-OWNER-SETUP-TESTS
**B4 blocks.** The expected settings come from production's own reader (`OptimizationConfig.from_mapping`), so one it ignores is ignored on both sides (fault 4). Expect the stored value itself. Carry: R12-OWNER-SETUP-TESTS
**B5 blocks.** Every house runs in UTC from 06:00 to 07:30. Set a zone with an offset and check the plan's hours against the local clock; the zone alone does not find fault 5. Carry: R12-OWNER-SETUP-TESTS
False alarms: none. All 39 hand-made houses pass (wrong=0, 1421 CPU s); 11 repeated on the same tree gave no fault, and plans compared across runs were identical. Only this machine was used; the 165 generated houses and a whole night were not run here.
Base: not before the solve record, whose production code this head carries. It merges without conflict into 393ba9020ca8 and into main. On main alone (463533c559) only `comfort_rows` has to go: its import and one call. Done here: self-test 115 of 115, 6 of 6 houses ok with the same plans.
Cost: required gate +0. Longest day about 58 min here (72 s a cycle, 48 cycles; estimated, not run) against a limit of 180.
At the head: doc_claims 493 checks, rc 0; structure passed, rc 0; class_ratchet, generality_matrix and setup self-test (115) rc 0; entities rc 1, 1 of 3535 red: the D16.md cap, red on c28f5f7ed9 too and shortened on main since. stress.py 158 of 158, rc 0; house_plant self-test 14, rc 0.
Note: a price a millionth higher moved one day's cost by 15 % (193.5 to 164.7), so a smaller harm stays unseen. Carry: R13-SEAM-SOLVE-RECORD
Docs: none: tests and CI only | none | none
