# Groups

Generated from PLAN.json. Findings: all, then bugs, then those of medium or high severity. `(d)` a design note comes first.

## Wave 0: starts at once

| group | size | seam | findings | bugs | med+ | after | ADR |
|---|---|---|---|---|---|---|---|
| R13-ASSISTANT-REMOVAL | M | setup | 6 | 6 | 2 |  | 009 |
| R13-BLUEPRINTS | M | surface | 9 | 8 | 6 |  | 011 |
| R13-CALENDAR-AND-SMALL | S | surface | 1 | 0 | 0 |  | 011 |
| R13-CARD-DRAWINGS | M | card | 4 | 4 | 0 |  | 012 |
| R13-CARD-HELPERS | L | card | 10 | 6 | 1 |  | 012 |
| R13-CHECKS-SAY-RED | L | governance checks | 32 | 24 | 9 |  | 015 |
| R13-DAY-RECORD (d) | M | evidence | 0 | 0 | 0 |  | 011 |
| R13-DOCS-CHANGE-FIRST | S | governance | 0 | 0 | 0 |  | 018 |
| R13-FINDER-RECORDS | S | governance records | 0 | 0 | 0 |  | 015 |
| R13-FIX-TWO-FLOOR-VALVE | S | physics | 1 | 1 | 1 |  | 006 |
| R13-GATE-one-door | M | governance | 0 | 0 | 0 |  | 015 |
| R13-GATE-test-box | M | governance | 0 | 0 | 0 |  | 015 |
| R13-HA-DEPS | S | governance | 0 | 0 | 0 |  | 016 |
| R13-HELD-OUT | S | governance records | 0 | 0 | 0 |  | 015 |
| R13-HOTFIX-LIVE-1 | M | governance | 2 | 2 | 2 |  | 001 |
| R13-LOOPS-end | S | governance | 2 | 2 | 2 |  | 015 |
| R13-MEASURES-HONEST | L | test guards | 17 | 1 | 2 |  | 014 |
| R13-OWNER-CI-TIME | M | governance | 1 | 0 | 0 |  | 015 |
| R13-POLICY-full-universe | S | governance | 0 | 0 | 0 |  | 017 |
| R13-REPLAY-HOME | L | evidence | 23 | 20 | 8 |  | 015 |
| R13-ROSTER-derived-done | M | governance | 2 | 2 | 1 |  | 015 |
| R13-STRESS-GUARD | M | test guards | 8 | 8 | 0 |  | 007 |
| R13-GATE-writer-reviewer | M | governance | 1 | 1 | 1 | R13-GATE-one-door | 015 |
| R13-PLAN-one-date | M | governance | 0 | 0 | 0 | R13-ROSTER-derived-done | 017 |

## Wave 1: first minor release

| group | size | seam | findings | bugs | med+ | after | ADR |
|---|---|---|---|---|---|---|---|
| R12-LEDGERED-SURVIVORS | L | governance | 0 | 0 | 0 |  | 014 |
| R12-OWNER-BUG-CAUSE | M | governance | 0 | 0 | 0 |  | 015 |
| R12-TEXT-dev-docs | L | text | 99 | 0 | 0 |  | 018 |
| R13-BETA-CHANNEL | S | release | 0 | 0 | 0 |  | 017 |
| R13-COMFORT-MONEY (d) | M | solver | 1 | 1 | 1 |  | 005 |
| R13-COP-LEARNER | M | pump behaviour | 5 | 5 | 2 |  | 008 |
| R13-FIX-BLOCK-FLOOR | S | overrides | 1 | 1 | 1 |  | 003 |
| R13-FIX-LOOP-READING | S | plant | 1 | 1 | 1 |  | 008 |
| R13-FIX-STORE-SAVE | S | cycle | 1 | 1 | 1 |  | 010 |
| R13-FIX-TIBBER-HOME | S | solver | 1 | 1 | 1 |  | 010 |
| R13-HA-RULES | S | surface | 7 | 0 | 0 |  | 016 |
| R13-LEARNER-LAWS | L | house learning | 11 | 10 | 2 |  | 008 |
| R13-NUMBER-DOOR | M | settings | 9 | 5 | 0 |  | 016 |
| R13-NZONE-PUBLISH | M | plan form | 1 | 1 | 1 |  | 013 |
| R13-POLICY-standin | S | governance | 9 | 0 | 0 |  | 017 |
| R13-SEAM-ENTITIES | L | surface | 9 | 7 | 3 |  | 011 |
| R13-SEAM-LEARN-EVIDENCE (d) | L | house learning | 11 | 10 | 3 |  | 008 |
| R13-SEAM-NOTICES | L | install services | 10 | 9 | 0 |  | 011 |
| R13-SEAM-STEP-KERNEL | L | physics | 5 | 1 | 0 |  | 006 |
| R13-SEVERITY-TEXT | S | policy | 0 | 0 | 0 |  | 017 |
| R13-SOLVE-INPUTS | L | solve run | 1 | 1 | 0 |  | 005 |
| R12-TEXT-comments-tooling | L | text | 201 | 1 | 0 | R13-CHECKS-SAY-RED | 018 |
| R13-AUDIT-PLAN-PERMANENT | S | governance checks | 0 | 0 | 0 | R13-CHECKS-SAY-RED | 017 |
| R13-CARD-HOUSE | XL | card | 7 | 5 | 0 | R13-CARD-HELPERS | 012 |
| R13-EMITTER-KNOWN (d) | L | physics | 0 | 0 | 0 | R13-FIX-LOOP-READING, R13-HOTFIX-LIVE-1 | 008 |
| R13-FIX-FREQ-SPLIT | S | actuation | 2 | 2 | 2 | R13-HOTFIX-LIVE-1 | 002 |
| R13-HELP-PAGE | L | setup | 0 | 0 | 0 | R13-ASSISTANT-REMOVAL | 009 |
| R13-HONEST-SAVING (d) | L | money | 3 | 3 | 0 | R13-CARD-HELPERS | 011 |
| R13-MESSAGE-PATH (d) | L | surface | 0 | 0 | 0 | R13-SEAM-NOTICES | 011 |
| R13-ONE-ENGINE-END | L | physics | 0 | 0 | 0 | R13-SEAM-STEP-KERNEL | 013 |
| R13-SEAM-FEEDS | L | hub | 14 | 13 | 3 | R13-FIX-TIBBER-HOME | 010 |
| R13-SEAM-LIFECYCLE | L | install services | 14 | 13 | 0 | R13-FIX-STORE-SAVE, R13-REPLAY-HOME | 010 |
| R13-SEAM-READINGS | L | readings | 14 | 13 | 4 | R13-REPLAY-HOME | 010 |
| R13-SEAM-SOLVE-RECORD | L | solver | 7 | 6 | 2 | R13-STRESS-GUARD | 005 |
| R13-SEAM-SPEED (d) | L | solver | 3 | 2 | 1 | R13-SEAM-STEP-KERNEL, R13-STRESS-GUARD | 007 |
| R13-SEAM-WRITE-DOOR | L | other writes | 10 | 10 | 1 | R13-HOTFIX-LIVE-1 | 001 |
| R13-SETTINGS-TABLE | L | setup | 15 | 9 | 3 | R13-ASSISTANT-REMOVAL | 009 |
| R13-SYSID-ONE-FIT | M | house learning | 3 | 2 | 0 | R13-SEAM-STEP-KERNEL | 006 |
| R13-TIMED-WISH (d) | L | overrides | 7 | 7 | 4 | R13-FIX-BLOCK-FLOOR | 003 |
| R12-OWNER-SETUP-TESTS | L | governance | 0 | 0 | 0 | R13-SEAM-SOLVE-RECORD | 014 |
| R13-GATE-no-admin | S | governance | 2 | 2 | 2 | R13-GATE-one-door, R13-GATE-test-box, R13-GATE-writer-reviewer | 015 |
| R13-HOT-WATER-STEP (d) | L | hot water | 5 | 5 | 2 | R13-SEAM-SOLVE-RECORD | 005 |
| R13-QUICK-SOLVE (d) | M | solver | 4 | 4 | 2 | R13-SEAM-SOLVE-RECORD, R13-SEAM-SPEED | 007 |
| R13-RECORDS-ONE-READER | M | governance records | 12 | 12 | 4 | R13-PLAN-one-date | 015 |
| R13-SEAM-HOLD-LEDGER | L | other writes | 9 | 9 | 5 | R13-SEAM-WRITE-DOOR | 001 |
| R13-SEAM-OBJECTIVE (d) | L | solver | 10 | 10 | 2 | R13-COMFORT-MONEY, R13-SEAM-SOLVE-RECORD, R13-SEAM-SPEED | 005 |
| R13-SEAM-PINS | M | overrides | 2 | 1 | 1 | R13-SEAM-SOLVE-RECORD | 005 |
| R13-LEAD-exam | S | governance | 0 | 0 | 0 | R13-GATE-no-admin, R13-PLAN-one-date | 015 |

## Wave 2: second minor release

| group | size | seam | findings | bugs | med+ | after | ADR |
|---|---|---|---|---|---|---|---|
| R13-AUDIT-UNIVERSE | M | governance records | 12 | 4 | 0 | R13-FINDER-RECORDS | 015 |
| R13-CAPS-AND-FLOORS (d) | M | solve run | 0 | 0 | 0 | R13-SOLVE-INPUTS | 005 |
| R13-ALL-WELL (d) | M | surface | 0 | 0 | 0 | R13-CARD-HOUSE, R13-MESSAGE-PATH | 011 |
| R13-BACKUP-HEATER | S | money | 0 | 0 | 0 | R13-HONEST-SAVING, R13-MESSAGE-PATH | 011 |
| R13-CARD-HOUSE-ZONES | L | card | 0 | 0 | 0 | R13-CARD-HOUSE, R13-NZONE-PUBLISH | 012 |
| R13-HUB-SPLIT | M | hub | 0 | 0 | 0 | R13-SEAM-FEEDS, R13-SEAM-LIFECYCLE, R13-SOLVE-INPUTS | 010 |
| R13-INPUT-RANKING (d) | L | setup | 6 | 6 | 0 | R13-CARD-HELPERS, R13-SETTINGS-TABLE | 009 |
| R13-MESSAGE-FORM | S | setup | 0 | 0 | 0 | R13-MESSAGE-PATH, R13-SETTINGS-TABLE | 011 |
| R13-ONE-FACT-ONE-OWNER | M | settings | 1 | 1 | 1 | R13-MEASURES-HONEST, R13-SETTINGS-TABLE, R13-SYSID-ONE-FIT | 016 |
| R13-ONE-RECORD (d) | M | governance records | 0 | 0 | 0 | R13-GATE-writer-reviewer, R13-LOOPS-end, R13-ROSTER-derived-done | 017 |
| R13-PRICE-SOURCES | M | money | 0 | 0 | 0 | R13-SEAM-FEEDS, R13-SETTINGS-TABLE | 010 |
| R13-SEAM-POWER-LOOP (d) | L | pump duty | 1 | 1 | 1 | R13-SEAM-WRITE-DOOR | 002 |
| R13-SENSOR-PLACEMENT (d) | L | house learning | 0 | 0 | 0 | R13-MESSAGE-PATH, R13-SEAM-LEARN-EVIDENCE | 008 |
| R13-STEP-INPUT | L | physics | 1 | 0 | 0 | R13-SEAM-SPEED, R13-SYSID-ONE-FIT | 006 |
| R13-THERMOSTAT (d) | L | comfort bounds | 1 | 1 | 1 | R13-HONEST-SAVING, R13-SEAM-SOLVE-RECORD, R13-SOLVE-INPUTS, R13-TIMED-WISH | 004 |
| R13-HOT-WATER-WISH (d) | L | hot water | 0 | 0 | 0 | R13-HOT-WATER-STEP, R13-TIMED-WISH | 003 |
| R13-NZONE-ROOM-LAW | L | solver | 0 | 0 | 0 | R13-EMITTER-KNOWN, R13-ONE-ENGINE-END, R13-QUICK-SOLVE | 013 |
| R13-PAUSE (d) | S | overrides | 0 | 0 | 0 | R13-SEAM-HOLD-LEDGER, R13-TIMED-WISH | 003 |
| R13-SAFE-STOP (d) | M | pump duty | 0 | 0 | 0 | R13-SEAM-HOLD-LEDGER | 001 |
| R13-SEAM-STEP-PASS | L | pump duty | 8 | 8 | 7 | R13-FIX-FREQ-SPLIT, R13-SEAM-HOLD-LEDGER, R13-SEAM-WRITE-DOOR | 002 |
| R13-WHAT-IF-PAGE (d) | L | card | 0 | 0 | 0 | R13-CARD-HOUSE, R13-HONEST-SAVING, R13-QUICK-SOLVE, R13-SOLVE-INPUTS | 012 |
| R13-HYBRID-SOURCE (d) | M | hot water | 2 | 2 | 2 | R13-HOT-WATER-STEP, R13-SEAM-STEP-PASS | 005 |

## Wave 3: third minor release

| group | size | seam | findings | bugs | med+ | after | ADR |
|---|---|---|---|---|---|---|---|
| R13-LOOK-BACK (d) | M | card | 0 | 0 | 0 | R13-CARD-HOUSE, R13-DAY-RECORD | 012 |
| R13-FIRST-HOUR (d) | M | setup | 0 | 0 | 0 | R13-CARD-HOUSE, R13-INPUT-RANKING | 009 |
| R13-FAMILY-VIEW (d) | S | card | 0 | 0 | 0 | R13-ALL-WELL, R13-HOT-WATER-WISH, R13-PAUSE, R13-THERMOSTAT | 012 |
| R13-NZONE-ACTUATION | L | other writes | 0 | 0 | 0 | R13-NZONE-ROOM-LAW, R13-SEAM-HOLD-LEDGER, R13-SEAM-POWER-LOOP, R13-THERMOSTAT, R13-TIMED-WISH | 013 |
| R13-NZONE-VALVE-HOUSES (d) | L | solver | 0 | 0 | 0 | R13-NZONE-ROOM-LAW | 013 |
| R13-WHAT-IF-DAY-WARMTH | S | card | 0 | 0 | 0 | R13-SEAM-OBJECTIVE, R13-THERMOSTAT, R13-WHAT-IF-PAGE | 012 |
| R13-NZONE-BARE-VALVES (d) | L | other writes | 0 | 0 | 0 | R13-NZONE-ACTUATION | 019 |
| R13-NZONE-FORM | M | setup | 0 | 0 | 0 | R13-CARD-HOUSE-ZONES, R13-NZONE-ACTUATION, R13-SEAM-STEP-PASS, R13-SETTINGS-TABLE | 013 |
| R13-NZONE-BARE-FORM | S | setup | 0 | 0 | 0 | R13-NZONE-BARE-VALVES, R13-NZONE-FORM | 019 |

## Wave 4: text and classes

| group | size | seam | findings | bugs | med+ | after | ADR |
|---|---|---|---|---|---|---|---|
| R12-CLASS-CLOSE-GOV | M | governance | 0 | 0 | 0 | R13-AUDIT-UNIVERSE, R13-CHECKS-SAY-RED, R13-POLICY-standin, R13-RECORDS-ONE-READER | 018 |
| R12-CLASS-CLOSE-PRODUCT | M | governance | 0 | 0 | 0 | 30 groups (PLAN.json) | 018 |
| R12-TEXT-comments-production | L | text | 137 | 2 | 0 | 30 groups (PLAN.json) | 018 |
| R12-TEXT-comments-tests | L | text | 80 | 4 | 0 | 30 groups (PLAN.json) | 018 |
| R12-TEXT-product-strings | M | text | 15 | 1 | 0 | 30 groups (PLAN.json) | 018 |
| R13-TEXT-DOCS | M | text | 44 | 5 | 3 | 30 groups (PLAN.json) | 018 |

## Wave 5: close

| group | size | seam | findings | bugs | med+ | after | ADR |
|---|---|---|---|---|---|---|---|
| R13-TEXT-VERIFY | M | text | 0 | 0 | 0 | R12-TEXT-comments-production, R12-TEXT-comments-tests, R12-TEXT-comments-tooling, R12-TEXT-dev-docs, R12-TEXT-product-strings, R13-TEXT-DOCS | 018 |
| R13-CLOSEOUT-CLEANUP | M | governance | 0 | 0 | 0 | 14 groups (PLAN.json) | 018 |
| R13-STAMP-ROUND-MAJOR | S | governance | 0 | 0 | 0 | R13-CLOSEOUT-CLEANUP | 017 |

## What each group does

**R13-FIX-TWO-FLOOR-VALVE.** Two floors behind a mixing valve, one of them with two kinds of emitter: every solve crashes and the house gets no plan. `_settled_groups` sums its circuits by zone. Ships alone as a hotfix, with a solve test of that house. R13-SEAM-STEP-KERNEL then deletes the two sibling copies. Under way: ships in v12.0.1, before the plan. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target.

**R13-STRESS-GUARD.** The speed check that the solver work is judged by: zone groups and one plant per solve shape come from the setup matrix, time is judged per kind of house as well as over the sweep, hot-water kernel metered apart, `combi_tank` rows run as the house they name. Show the added gate seconds (R13-OWNER-CI-TIME). D9-s3-72 and D9-s3-76 are settled by a sentence. One more row per kind of house: the quick solve, from today's plan with one start, beside the full one.

**R13-MEASURES-HONEST.** The counters read what they claim: dotted and `_view` reads of private names, loads resolved to their module, protocol declarations not counted, a reading below its record refused. Dead members named by the census are deleted here, except those a product group deletes. No move of this plan takes credit for a counter that moves here. New rows are first values; an existing row that rises needs the owner's word (`## Raise justification`). Expected readings after it: literal copies 97 to 90, attributes set in several places 70 to 74, private reach 2 to 18. Baseline, predictions and end are then read again with the corrected counters; the weights and the calibration are not touched. Decided: the three counters may be corrected, and both ends are read again.

**R13-CHECKS-SAY-RED.** A check that did nothing, or lost its verdict, is not green. Order: delete six dead tools; pipefail and a named decision for every required job; one runner that refuses a self-test without its tally; a refusal test names its reason; exit status driven by one table. Second part: on a pull request, only the refusal sites its diff touches are neutered (about 950 old ones are not backfilled). The old untested refusals and exits (D11-s4-05, D11-s5-01, D11-s5-02) become a counted list that may only fall; the three findings close when the list refuses a rise.

**R13-REPLAY-HOME.** One way to read a home's download, and a replay that behaves as Home Assistant does: the task double returns a task, rows are delivered between cycles, one id map, units and options of the install, nothing dropped without a name. It is the proof other groups use, so it goes first. Structured settings are re-serialised from their parsed value, never passed as text (privacy). E13-BUNDLE closes with one local run.

**R13-ASSISTANT-REMOVAL.** The old assistant goes as designed (697059b1e8): two modules, its services, texts and docs. Five findings and one false document go with it. First of the setup changes, because it takes lines out of every file they edit.

**R13-CARD-HELPERS.** What the new card would otherwise copy again: one place for an icon button's name, the lane strip's position, the open edit of the layout editor, one remove handler, patch pD, one formatter for numbers, money and clock in the reader's own locale, and text with its ground colour from one switch. Numbers stand in the reader's own language (21,5), in place of the point house.md C6 chose: decided. Chart readings carry their own unit (#4753). All four parts have a prototype in source/prototypes (buttons, gestures, lanerows, pD); +1.04 is the four together. The buttons change the blanks between attributes, which card_drift reports as 48 differences: claim them, and nothing else may differ. The reviewer compared all 50 states that card_drift draws: only blanks differ. They never draw the feedback row (`feedbackRowHtml`), where two buttons are rewritten: add that state before the claim.

**R13-CARD-DRAWINGS.** The pipe that leads nowhere (`processTagRouting`, `teeAt`; the trial diff in house.md clears all seven test houses), the empty space below the setup boxes, a box as wide as its widest row in the language, and one frame that draws from the measured width. Takes over R13-PROCESS-VIEW-LOOSE-PIPE, R13-SETUP-BOX-SPACE, R12-SIMPLIFY-P17.

**R13-DAY-RECORD.** The recorder half of look-back: runs, temperatures, price and the reason at the time, two weeks, bounded. Early, so that it has data when the page comes. Budgets B4 and B6 of D9-criteria.md hold; size and privacy are the design.

**R13-CALENDAR-AND-SMALL.** The plan as a calendar, off from the start; the forecast row that is no mapping; the fuse advisor that cannot pickle a JSON fragment and then is silent (reproduce first); the plan sensor's attribute size.

**R13-BLUEPRINTS.** Each blueprint reads what the integration publishes instead of guessing: the override's own identity, the day's price level, the house's own load, the receipt held. Users must import them again: first in the notes.

**R13-SEAM-STEP-KERNEL.** One step drive and one steady house. New helpers (unvalved drive, direct heat list, state after a step) replace the three spellings in the step functions; new ones for slabs in series, a slab at rest and a node's draw replace the loops in `sysid._held_groups` and `_nzone_top_equilibrium`. The dead limits computed on every valved step go. The direct circuits' limits take their certainty by circuit, which closes a gap the code records itself. Hot-file order: rebase on R13-FIX-TWO-FLOOR-VALVE. D2-s1-71 is a change of behaviour and a commit of its own, outside the equality proof: a capped source never gives less than no source. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target.

**R13-SEAM-SPEED.** The valved walk. First re-measure at main: pull requests 5045 and 5058 made a step cheaper after the baseline. Then the valved sub-step walk as one array operation. One limit for a plan: 60 s on a Pi 4 (B1 of D9-criteria.md), the box figure derived from it; the older 30 s on the box goes. The two reflective writes the merged step-speed work added to zone_physics.py go here. It also pays the larger part of the what-if page's aim: the house with two zones and a tank needs a walk about five times cheaper for a quick solve under 9 s on a Pi 4. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target. Takes over R12-ONE-ENGINE-CPU.

**R13-SEAM-SOLVE-RECORD.** One objective row and one frozen solve record. The scalar objective becomes row 0 of the batch; plan, status, score, walk and end state come back together, so no stage saves and restores attributes. The rest of the removals P08 and P09 go in the same branch, because they delete lines every later solver change would edit. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target. Takes over R12-SIMPLIFY-P08, R12-SIMPLIFY-P09.

**R13-SEAM-PINS.** A pin answers for itself: is it on, is it off, and what to release for a given breach. A release frees the run-up a breach needs, latest steps first, not the whole block. Not the finder's rename of the private name, which the scorer's own list calls a game. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target.

**R13-SEAM-OBJECTIVE.** Plans move here, once; only houses that do not pay in SEK have moved before, in R13-COMFORT-MONEY. One price for heat left in any store, one descent stage for both solve paths, one reference house under the pump's own limit, and the two open issues on the day temperature and the end of the plan. The price level of the end credit failed two backtests before: it is a part of its own, tried last. The choice among several starts, the hold schedule and the best runs (D0-s1-02, D0-s1-72, D0-s2-71, D0-s2-72) belong to the one descent stage and go here. The second continuation in optimizer.py is removed here and nowhere else. It needs the cheaper walk of R13-SEAM-SPEED to pay for its second descent, not the quick solve. Where both are ready, R13-QUICK-SOLVE goes first in optimizer.py; an order, not an edge. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target. Takes over R12-SEAM-solver-objective, R12-SEAM-solver-tank-credit.

**R13-HOT-WATER-STEP.** One charge function (COP, outlet bound, share below), candidates by score, needless steps taken back, a verdict that waits until the heat can arrive. Layered stores: a need above the outlet limit, and the cold two-zone houses whose cause is not found yet; commit 49f6d69ba0's bound is taken only if that measurement asks for it. Control: 68 houses with a tank of their own at three price seeds, nobody misses more. The charge function also reaches the hot-water power in optimizer.py (D2-s1-72). Second control, since that function changes them: stores in layers, uniform, and tank in tank, with one and two zones, nobody misses more. Its stress rows must pass before the speed group too. The help page's row `hot_water` says that this version runs short more often in some houses and that a repair is planned. Once that is repaired the sentence goes: its part of the row, its line of the report and its text in six languages. If R13-HELP-PAGE is on main, this group removes it; if not, the page ships without it. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target. Takes over R12-OWNER-COMBI-LAYERED.

**R13-HYBRID-SOURCE.** One answer to `does the other source make the hot water now`, read by planner, arbiter and comparison; the wood advisor reads its probes itself. The season switch says the burner may fire, not that it does: the pump still holds the tank's minimum and hygiene whenever the measured tank falls below need, and without a tank sensor the option takes no duty from the pump. D8-s1-03 may ship first, alone. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target.

**R13-SEAM-WRITE-DOOR.** One `send` puts a value on the entity's grid inside the band, asks whether it can arrive, calls, and only then records it; it answers landed, held or owed and sends again within a bound. Two pull requests: valve, frequency, circulation, heat curve and MQTT; then arbiter, power switch, modes and disinfection. Grace stays per device; no second send on a missing reading; the heat curve keeps its daily budget in front of the door. A tree check refuses a service call outside it. After both hotfixes on main. `inputs.write_setpoint` is half a door already: build on it.

**R13-SEAM-HOLD-LEDGER.** Every hold is one entry: entity, value before, value written. One table says which exit gives which back. The eight registration tables of off_restore.py go (consumers, writers, releases, stale, cooling, stop, before-stop, keeps), with `night_before` and `_RELEASED_HOLDING`. Needs a store migration; an entity deleted for good ends with a repair after a bounded time. The frequency watchdog rests under a fault hold (D16-s3-75, a fault of its own beside D16-s3-04).

**R13-SEAM-STEP-PASS.** One ticker in the cycle's own order, and one frozen record of what this house can do (hot water, a switch, its modes, a driven curve) that every row function reads. The started disinfection finishes (the owner's order of 25 December) inside the same pass. Learners share `_commanded_split`: a control of their own. Supply reads the effective plan, and a closed run clears its on flag too: one half alone still switches on wrongly (D16-s2-72). It takes two things from the groups before it: from the write door the answer that a command is still owed, and from the hold ledger the hand-back when an option is switched off (D12-s1-01), which has no exit today. Takes over R12-OWNER-DISINFECTION-CYCLE.

**R13-SEAM-POWER-LOOP.** A pump over its plan is brought down to it, the designed half of #5064. The loop moves into a module of its own first. Safe default: tell the planner the lowest level this pump holds on its step, so the plan stops asking for less; a write one step under the water only where the stop hysteresis is read and wider. Four notes have failed: the design is timeboxed to two reviews, then the default alone is built. Takes over R12-SEAM-actuation-feedback-P2.

**R13-SAFE-STOP.** Heat returns if Home Assistant stops. Part 1: a check row, and recipes per relay and per make of pump (the form and the example of #4243, with its author's consent). Part 2: an off order that expires and is renewed each tick. Covers houses with a timed switch. For a driven curve or set point without one the check row says `not covered`.

**R13-TIMED-WISH.** One record of what a person asked for until when (boost, block, pause, room target, hot water by), one store, one owner of `has it ended`, a timer for the end, settled at load. The action published, booked and written comes from one overlay: nothing in Off, nothing a pump mode blocks. Blocks and boosts respect the plan's own floors. Away is settled at every cycle, not only as a solve is prepared.

**R13-THERMOSTAT.** Turning the thermostat moves the floor and the target of that zone, per step, for a chosen time; never the comfort weight. With the buttons too cold and too warm. The array is zone by step from the first day, as the n-zone model needs. The savings reference holds the same wish. An old stored value stays quiet at the update. The field's text is corrected first, as its own small change. A call without an end, as an automation makes it, keeps today's meaning: the value stays until it is changed. An end is given by the card and by the new action. Comfort mode keeps its stored target at the update. Waits for the solve record, which carries the target per step, and not for the quick solve: until R13-QUICK-SOLVE the answer to a wish comes with the ordinary solve, up to a minute on a Pi 4, and the card shows that it is calculating. Today's text promises that the plan holds the value, which moves the room by 0.003 K (D17-s3-07); the text goes ahead as its own small pull request.

**R13-HOT-WATER-WISH.** Hot water by a chosen time is one extra demand window with its own temperature (#4242); the water heater entity is a face on the wish, boost and away, and holds nothing itself.

**R13-COP-LEARNER.** An electrical ask that follows no longer stands in for a heat ask that follows; the efficiency is asked at the store the heat goes into, never from the outdoor temperature alone; a finite floor and a cap at Carnot. Measure the external-heat threshold on a real charge: it falls by a third at a hot tank. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target.

**R13-SEAM-LEARN-EVIDENCE.** One row per learner names its keys, sensors, anchor and count; one answer per interval says seen, asked by the plan, or nobody knows, and the plan's word is never taken as a measurement. Snapshot health before the interval marks, or still fewer snapshots remain usable. Provisional folds under an open window need a design. Where no sensor can see it, the plan's word stays as the weakest evidence, as the documentation promises, and gives way to the first measurement. Control: a house with an indoor sensor and nothing else still learns; hot water off is a known split.

**R13-LEARNER-LAWS.** The learners' arithmetic: one running threshold and one floor with its source, one standby decay, one release of a deferred draw, a seed on the first sample, a day counted once, drift judged on promises made hours ahead.

**R13-EMITTER-KNOWN.** What counts as known. One rule: a value with no samples gives way (COP, solar, buffer, emitters, hot water). The first figure of every emitter kind comes from the house's own loss and design temperature, since the nameplate is 3 to 10 times what one night measured. A floor for the supply temperature that emitters can use. Plans move in every house with emitters: claim the direction. A return reading goes to the store of its own loop; the form asks which loop the sensor is in. Until then, by R13-FIX-LOOP-READING, it is not used where the lower floor has radiators and the upper a floor loop. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target.

**R13-SENSOR-PLACEMENT.** One judgement, per sensor and time, of whether a room reading is the room. It decides the placement warning and what every learner leaves out, so the two cannot disagree. Silent for a boost, airing, a stove, strong sun and a light house.

**R13-SYSID-ONE-FIT.** The fit only the test harness enters leaves production (about 400 lines), and the experiment carries wind and rain as the plan does. Each lost check is named: dead with its code, or moved to `identify_slab`. The size of the one-zone experiment is decided here. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target. Takes over R13-ONE-ZONE-EXPERIMENT-SIZE.

**R13-STEP-INPUT.** The step takes the record it builds inside today and returns its side results as one, in place of `model._step_*` written by two modules and read by two others. The dead `house` parameter goes. About 250 test call sites move with it. Waits for the walk only. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target.

**R13-SEAM-READINGS.** One table says when anything reads an optional slot, and one reader answers with the value, its age and whether it can be true. A dead meter that never repeats a value gets an age limit. A wrong row hides a real sensor: every row is tested both ways. Later zones get their reading and its lift as the first ones do (D17-s1-03); a solar reading has an upper limit (D1-s3-75).

**R13-NUMBER-DOOR.** Every outside number goes through `finite_float` or `typed_number`, and a check refuses a new hand-written one. Wide and shallow: it closes the class by the check, not by the list.

**R13-SEAM-FEEDS.** The feeds leave the coordinator: one object per feed holds the rows, when they went stale and the single answer to what the plan stands on now; no reader invents 5 degrees. One Tibber client for setup and cycle. The detectors of snow, heater and outage hold the eleven attributes the coordinator writes from several places. A dead weather feed raises a notice and has a stand-in.

**R13-PRICE-SOURCES.** Home Assistant's own Nord Pool, whose tomorrow comes only through an action. A price entity without a unit: setup asks once, and never guesses from the size.

**R13-SEAM-LIFECYCLE.** A store saves by asking for its document after the read has landed, each module's last save runs once at unload and at stop, loads start after construction, and an await of the cycle returns only if the entry lives and the mode is the one it began in. Energy is saved after the last interval is settled. P05's rest goes here. Takes over R12-SIMPLIFY-P05.

**R13-HUB-SPLIT.** The process worker leaves the coordinator (about 400 lines and seven globals), yes/no questions about the installation move to entry_config, and room readings stop loading solver arithmetic. No finding: it ends three calls that go the wrong way, and takes 400 lines out of the hub.

**R13-SOLVE-INPUTS.** One function builds the limits of the plan and of every what-if, from readings taken once. Today the what-if leaves out manual pins, the fuse, the learned capacity, free heat and room sources. Control: an ask that changes nothing answers 0 in every house. Comes before the page that multiplies its callers.

**R13-CAPS-AND-FLOORS.** One list of ceilings and floors, each with its reason: the power limit other automations can set, and the mold guard with each humidity beside its own temperature, a slow mean over days, and the setting explained. Steady humidity and one sensor give the same floor as today. The limit ends when its source goes stale. A limit under the pump's lowest level is reported, and the design decides what the rooms and the tank then get: today's solver would switch an on/off pump off for as long as it stands. The frost hold stands above it.

**R13-HONEST-SAVING.** The saving in parts that sum to today's total to the cent: cheaper hours, cooler rooms, stored heat. One length of a month, published. A peak window closes by the clock, whatever the call order.

**R13-BACKUP-HEATER.** What the electric heater costs, as one line of the same settlement and one row of the message table. No signal, no line.

**R13-SEAM-NOTICES.** A notice is raised with its entry, kept over a reload, and cleared by the first settled cycle that does not raise it again. Checks return findings and never touch the registry. A feature switched off withdraws what it said. Reverses D6-s6-03's repair: its test stays and must hold. D12-s2-78 ships first, alone: a house without hot water is offered a wrong write to the tank. The prototype shows the score, not the finished move: it still hands `hass` to every check, and block_duty fails 8 of 286. A check takes readings and settings only.

**R13-MESSAGE-PATH.** One table: event or notice, urgency (act now, look, log), group, text, button. Phone messages, trouble first; the cold alarm; fewer notices. Quiet hours queue instead of drop. A healthy year replayed gives no cold alarm. The new choices in the form are R13-MESSAGE-FORM. No cold alarm from a predicted room: a house without a room sensor gets none and is told so.

**R13-ALL-WELL.** One line, one sensor, one place that writes the sentence; the card prints it. With `still learning`. A stale input gives `cannot see`, never `well`. The score moves to the health page. A house without a room sensor reads `room not measured`, not a fault.

**R13-SEAM-ENTITIES.** An entity's gate is one declaration, from which availability, default and reason follow; five mixins become one. Every plan sensor and the card read one published `plan is too old`. New entities appear after the update, and plan sensors go unavailable in Off: release note.

**R13-SETTINGS-TABLE.** One table of settings as data: range, unit, default, page, who switches it off, which companion it needs. Form, services, learners and store read it; one judge checks the configuration a save would leave, on every door, and only the pair the save touches. Combi store in quick setup comes with it. The same judge runs at setup and raises a notice, so a fault stored long ago is found too (D15-s2-80, D12-s2-02). Takes over R13-COMBI-QUICK-SETUP, R12-NZONE-CONFIG-FLOW.

**R13-INPUT-RANKING.** One function gives every optional input with rank, gain, what is lost without it, and whether that is measured or estimated. First setup, last page, overview, card and entity read it; the three rankings and the typed `recommended` go. The order is measured over the setup matrix (cloud). Mandatory and optional are marked alike on every page. The gap terms the three rankings compute become one record here, not earlier. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target.

**R13-FIRST-HOUR.** The last page of setup and three steps on the card, both from the ranking. A dashboard the user made is never changed.

**R13-HELP-PAGE.** The approved page without AI, 28 rows, in its own four steps. The AI box only if its test passes. Everyone in the home may read it; what it changes stays with administrators. Home Assistant opens an options menu to administrators only, so the others read it through the action and through a tab on the card, which is the last step here. It waits for no settings table: the page is an entry in the options menu and adds no setting. If R13-HOT-WATER-STEP is on main first, the row `hot_water` ships without the sentence about running short. Takes over R12-OWNER-ASSISTANT-GUIDE.

**R13-CARD-HOUSE.** The card as approved, in house.md's own steps, each shipping alone: 1 to 4, 7, then 6, for one zone and two floors. Step 2 first: it cures four findings outright and carries the shared blocks, the control rule and the aligned time fields.

**R13-CARD-HOUSE-ZONES.** Steps 5, 8, 9 and 10: the house for zone groups, with each group's name, temperature and line. Takes over R12-NZONE-CARD-DOCS.

**R13-FAMILY-VIEW.** A setting of the same card, never a second card: the house, the line, and the buttons this house has.

**R13-WHAT-IF-PAGE.** Six sliders, the quick plan at once and the full plan after it; cost and coldest room always together. The three comfort choices are three ready positions of the page. The two sliders on the Plan tab go. Warmth by day is not among them yet, since it hardly moves today's plan: R13-WHAT-IF-DAY-WARMTH adds it. Aim: under 10 s on a Pi 4 from letting go of a slider to the new figures, in every kind of house. This group pays for all but the solve, 1 s: the way to the worker and back, its turn before background solves, the drawing. Measured from release to figures, per kind. From the first 0.1 s the page shows that it is calculating and that the old figures are old, with the time expected for this house; for a tank house on a Pi 4 that may be 12 to 45 s. The saving shown at the ready positions is the one of R13-HONEST-SAVING.

**R13-LOOK-BACK.** The page that reads the day record.

**R13-NZONE-PUBLISH.** `zones` and `zone_forecast` get their writer: limits, age and whether measured, within 16,384 bytes at 32 zones. The card's test fixture is shown to be the real shape. A box the diagram draws can be moved. Takes over R12-NZONE-CYCLE-SURFACE.

**R13-ONE-ENGINE-END.** What is left of one engine: lower-floor special cases, `SplitZone.air_c`, `house_slab_c`, a zone's own night limit, a loss set to 0 that keeps the measured one. P11's list is checked once and closed. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target. Takes over R12-ONE-ENGINE, R12-SIMPLIFY-P11.

**R13-NZONE-ROOM-LAW.** Part 1 of the approved design: thermostat law, circuit supply, ceilings per room, one judge. Shadow only, writes nothing. Its extra solves are the quick solve. Takes over R13-NZONE-FULL-MODEL.

**R13-NZONE-ACTUATION.** Parts 2a and 2b: measured water less the shift in one rule; writes to a room's thermostat through the door, holds in the ledger, a person's own change as a wish. Seven shadow days of ten before the first write in a house. A house whose pump follows a flow set point: the room shift and the power loop touch one figure, so the loop is settled first. Decided: a person's change holds to the room's next day or night boundary, two hours at least; seven of ten shadow days.

**R13-NZONE-FORM.** Part 3: the choice per room in the form and its row on the card. Opens control to users, behind a choice that is off. Decided: without a buffer tank a room is offered only with its share of the flow entered.

**R13-NZONE-VALVE-HOUSES.** Houses behind a mixing valve, where the zone's emitters are learned. No second learner: main's has the source already. What is missing is the proof: five cells at 30 minutes over the full weather set.

**R13-ONE-FACT-ONE-OWNER.** The facts of the one-source study that have no comparing check, and the repeated rows that are one fact. Python owns; card, services and texts are compared by the test #5063 began. Nine solver defaults read const. D7-s3-01 is cured by #5063: its harness is run and it closes here. Predict from the counter after R13-MEASURES-HONEST. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target.

**R13-HA-RULES.** Three quality rules are deliberately not met: say so, each with its reason. The stub's package named right; the shims below the lowest Home Assistant go.

**R13-RECORDS-ONE-READER.** Merges, runs and verdicts are each read in one place; a verdict is posted once; a cancelled run names its cause. First-verdict yield is 0.698, not 0.852.

**R13-AUDIT-UNIVERSE.** What round 14's finders count with: no unreachable cell in the universe, ledgers that agree with each other. The six ledgers of D12 and D16 are merged and read. `band_model_gap` is set to 0.2, as the owner accepted.

**R13-FINDER-RECORDS.** Round 12's finder reports and one judge record land, round 13's with them, without which three terms of the objective cannot be read. Coverage is read per step from round 13's reports and each short step is named.

**R13-HELD-OUT.** Known faults nobody was told of: the finder half is counted after the judge, the reviewer half needs five of them in this round's fix branches, so it starts before the first fix is reviewed. What they are stays with the orchestrator.

**R13-SEVERITY-TEXT.** The approved definition stands once. Before round 14's finders; the definitions are approved, with at most 10 medium faults a round as the limit for converged; the pull request carries them into the policy files.

**R13-AUDIT-PLAN-PERMANENT.** The updated workflow lands with its checker, its tests and the roster path of audit-verify.js. The architect's copy and its list of changes are with the orchestrator.

**R13-BETA-CHANNEL.** Trial versions between the three minor releases, at most ten, each from a green main; stamp.py ignores them today. Decided: yes, for this round.

**R13-ONE-RECORD.** One record and one writer for claims, messages, results and verdicts, one queue, an archive of finished records. No database.

**R13-TEXT-DOCS.** README and docs: 40 judged sentences and the sentences lost in a merge (#4379). Each product group already corrects what it makes false (R13-DOCS-CHANGE-FIRST), so this is the rest. With RELEASE_NOTES.md and SECURITY.md, which users read.

**R12-TEXT-product-strings.** Every string after the last change that moves one, with one table of writing rules per language checked beside sentence case.

**R12-TEXT-comments-production.** Comments of the package and the card that contradict the code. First strike out what the refactorings deleted. In four parallel lanes by seam, as for the tools. D5-s3-34 (defrost.py) keeps five of its nine units: lines 100, 198, 263 and 503, and in line 306 only the clause on NaN. Lines 85, 161, 352 and 610 and the first clause of 306 are true at the baseline: leave them alone (issue 5776). Takes over R12-TEXT-card.

**R12-TEXT-comments-tooling.** 202 judged units in the tools; no product group touches them. In four parallel lanes by folder, after the dead tools are deleted.

**R12-TEXT-dev-docs.** The development record states the tree. 101 judged units, none behind a product group. Dead and stale policy documents go with it (the owner's order of 25 December). Takes over R12-OWNER-STATELESS-DOCS.

**R12-TEXT-comments-tests.** Comments of the test suite and tests/README.md, with the 77 unlanded lines of the readme branch, each checked again. Takes over R12-TEXT-tests-readme.

**R13-TEXT-VERIFY.** One last check of every surface, in parallel readers: each text finding again against the code as it ends. Replaces six verify groups. Takes over R12-TEXT-verify-strings, R12-TEXT-verify-comments, R12-TEXT-verify-docs, R12-TEXT-verify-card, R12-TEXT-verify-dev.

**R13-PAUSE.** Pause: Off, and back at a time. Needs the hold ledger, because under Off one device that is away today leaves the others on the optimizer's values. The pump then runs by itself. Only a measured room at the house's own lowest temperature ends a pause, with a message; the frost hold by outdoor temperature never does, so nobody's service visit is interrupted.

**R13-NZONE-BARE-VALVES.** Rooms whose valve has no thermostat of its own. A design note and its review come first, and may start as soon as the plan is approved. Ruled: such a valve may be controlled even if it does not open by itself. The test at setup closes it, falls silent, and watches whether it opens; the result chooses the text, not whether control is allowed. A valve that stays shut, or was not tested, gets a very clear warning, which the person accepts for that valve before control can be switched on, and which stays visible afterwards in the form and on the card. It says: if Home Assistant stops, the battery or the radio dies, or the integration is removed, the valve stays where it was, the room may go cold, and the water flow past the pump may fall too low. Another valve in its place asks again. The note answers with measurements: does opening such valves before a planned stop, restart or removal reach them in time; how long may one stay shut before it is opened or the command renewed, so that a crash finds few of them shut, and what does that cost in battery and comfort; how many circuits must stay open for the pump's minimum flow, a silent valve counted as shut; and who holds the room's temperature between two cycles. Holds in the ledger, writes through the door, seven shadow days of ten as for thermostats. Control: a house that does not use it is unchanged, byte for byte. No such valve can be controlled when this group is merged: the writer refuses a valve that has no stored acceptance, and only R13-NZONE-BARE-FORM can store one. A check proves the refusal. Until then such rooms may collect shadow days if the note allows it.

**R13-WHAT-IF-DAY-WARMTH.** The seventh slider, warmth by day, and its place in the three ready positions. It comes when the thermostat and the new objective have made it move the house. Shown first, in the study's six houses: one degree more leaves no house cooler, where four of six became slightly cooler before. If that does not hold, the slider stays away and the figures go to the owner.

**R13-QUICK-SOLVE.** The solve from the plan in hand, and the quick solve. A solve after a changed bound descends from the plan that stands; one quick solve (from today's plan, one start) serves the what-if page, the wish's answer and the room ceilings. Background solves take their turn by what they cost. Aim: the quick solve under 9 s on a Pi 4 in every kind of house; estimated before this round's work 1 to 4 s without a buffer tank, 12 s with one zone and a tank, 40 s with two, 33 to 45 s with a wood tank. The check: one row per kind of house in the stress run. A kind that reads under 9 s may not rise above it; a kind above it stands in a list with its figure, which may only fall. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target. If R13-THERMOSTAT is on main first, its answer to a wish moves to the quick solve here. In optimizer.py it goes before R13-SEAM-OBJECTIVE where both are ready.

**R13-MESSAGE-FORM.** The choices of the messages in the form: which urgency reaches the phone, and quiet hours that queue. Rows of the one settings table, never rows of their own. Until it lands the messages use the settings there are today.

**R13-FIX-TIBBER-HOME.** An account whose first home has no subscription gets no prices, and the setup never ends. The rule: the first home where it has a subscription, as today; else the only home that has one. Where several others have one, nothing is guessed: prices differ by area, so the choice comes with R13-SEAM-FEEDS, which moves this rule as it stands into the one Tibber client. Ruled: ahead of the plan, in v12.0.2. Prototype and what was run: `refs/heads/handoff-wip/r13-prework-patches`, the folder of the finding.

**R13-FIX-LOOP-READING.** Radiators below and floor heating above, with the sensor in the radiator loop as the help text says: the hot water is read as a warm floor and the plan stops heating. `read_fields` names the lower floor's slab, or nothing where that floor has none. The saved estimate of an only slab must still go to both state fields (slab_keep.py), or the first cycle fails. This reverses a tested decision: features_model.py and two checks in guard_pins.py say that in such a house the sensor reads the upper floor's loop, while the help text sends people to the radiator loop. Nothing tells the two placements apart, so the reading is not used there, which is the plan of a house without the sensor; the help text says so. Those three checks change, each with this reason. R13-EMITTER-KNOWN later asks which loop the sensor is in and gives each loop its own store, in the same function. Ruled: ahead of the plan, in v12.0.2. Prototype and what was run: `refs/heads/handoff-wip/r13-prework-patches`, the folder of the finding. The pull request names the three reversed checks.

**R13-FIX-STORE-SAVE.** A save that starts while the startup read is under way replaces what is stored with empty values. `async_save` takes a function and calls it after the read has landed; the ten savers hand over the function in place of the finished document. A save from inside a load still does not wait. This is the form ADR-R13-010 decides, so R13-SEAM-LIFECYCLE builds on it and redoes nothing. Ruled: ahead of the plan, in v12.0.2. Prototype and what was run: `refs/heads/handoff-wip/r13-prework-patches`, the folder of the finding.

**R13-FIX-BLOCK-FLOOR.** With heating blocked the room falls to 15.25 degrees in every house. The block ends at the floor the README names: the house's lowest comfort temperature less economy's 1.5 degrees, never under 15, taken from the function the plan itself uses (`zone_solver.widened_floor`) on the band before it was widened. R13-TIMED-WISH then asks the same function, per zone. Ruled: ahead of the plan, in v12.0.2. Prototype and what was run: `refs/heads/handoff-wip/r13-prework-patches`, the folder of the finding. Two checks in features_actuation.py expect the old 15 degrees (the house without an indoor sensor, and the resume margins) and change with it.

**R13-FIX-FREQ-SPLIT.** When a step changes between heating and hot water, the compressor keeps the old frequency, because the mode read a cycle ago still blocks the new duty, although the optimizer wrote that mode itself. `_commanded_split` asks `space_blocked` and `dhw_blocked`, which know that. Its learner readers get the same figure: a control of their own, one day replayed with a mode that follows late and one with a mode that never follows. R13-SEAM-STEP-PASS keeps the rule and moves the ticker. After the set-point hotfix is on main, so that a live comparison can tell the two changes apart. Ruled: ahead of the plan, in v12.0.2. Prototype and what was run: `refs/heads/handoff-wip/r13-prework-patches`, the folder of the finding. Starts after v12.0.1.

**R13-COMFORT-MONEY.** Comfort is priced in fixed units of money, so a house that pays in euro holds its rooms far dearer than one that pays in SEK: 9 to 87 % more cost for the same day. One reference price per currency multiplies the comfort terms and the default price of a start, where the solver's configuration is built; never the day's own prices. Houses that pay in SEK keep their plans byte for byte. The note answers first: which figure each currency gets and where it comes from; what an unknown currency gets; and what happens to a comfort weight that a person or the learner already turned down against today's scale, since the same weight then buys less comfort. Waits for nothing: it is one factor, not a new descent. May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target.

**R13-NZONE-BARE-FORM.** The form and the card for valves without a thermostat: the test at setup, the warning in the plain words of R13-NZONE-BARE-VALVES, its acceptance for each valve, and the switch that turns control on. The switch is offered only after the acceptance is stored; without it the writer refuses, whatever the form says. Without a buffer tank the room's share of the flow is asked for first. The warning stays visible in the form and on the card, and another valve in its place asks again. Six languages.
