# Edges and order

Hours below: my own longest-path sum, `durations.json` P75 plus 0.28 h a carry, no allowance limit. "Median" is `closing_mc.py`'s formula without its randomness.

## Points, worst first

**1. Room control does not wait for the power loop, and its file list hides it.** The approved design (50a1936267, part-2-actuation.md lines 33-34, 54) changes `_flow_target`, `_map_inputs` and `_feedback`'s `rec.w_c` in `pump_arbiter.py`. R13-SEAM-POWER-LOOP moves and redesigns that same loop (pump_arbiter.py:858-982). Survey features.md: pump-to-plan "before nzone-actuate". As written, both change one control law in parallel.
Change: R13-NZONE-ACTUATION after += R13-SEAM-POWER-LOOP; files += pump_arbiter.py, flow_anchor.py; add it last in that HOT-FILES row. Cost: 0 h.

**2. Pause ships before the hand-back it stands on.** Pause is Off with a return. D16-s3-02: under Off, one unavailable entity leaves the others on the optimizer's values (27 over 24 cells). Survey actuation.md: "Needs hold-ledger first for the pause alone". R13-TIMED-WISH has no `after`; v12.1 carries pause and does not need the ledger.
Change: new group R13-PAUSE (S) after R13-TIMED-WISH and R13-SEAM-HOLD-LEDGER; "Carries pause" leaves TIMED-WISH; pause moves from v12.1 to v12.2, in `needs` too; R13-FAMILY-VIEW after += R13-PAUSE.

**3. Four solver findings sit in the hot-water group.** D0-s1-02, D0-s1-72, D0-s2-71, D0-s2-72 name `_multi_start_minimize`, `_best_runs`, `_derive_hold_schedule`, `_run_plans`: all `optimizer.py`, which R13-HOT-WATER-STEP does not list. D0-s2-72's command runs `--dhw no-dhw`. Survey solver.md puts them after `one-descent-stage`, which is R13-SEAM-OBJECTIVE's; HOT-FILES runs the two groups the other way in dhw_planner.py. Plans then move twice, against ADR-R13-005.
Change: move the four to R13-SEAM-OBJECTIVE.

**4. After point 3, HOT-WATER-STEP no longer needs SPEED.** What remains is in dhw_charges, dhw_planner and thermal_model; only the moved four had to be paid for by the faster re-solve. That edge is on the longest median chain (kernel, speed, hot-water step, hot-water wish, family view).
Change: remove R13-SEAM-SPEED from its `after`; keep SOLVE-RECORD. Its stress rows must still pass. Effect: see 5.

**5. Room control waits for STEP-PASS without using it.** The design needs `register_release` and arming (the ledger), not the ticker; part 2, written before it, names nothing like it. The stale-step bugs matter when users get control, which is the form.
Change: R13-NZONE-ACTUATION: replace R13-SEAM-STEP-PASS by R13-SEAM-HOLD-LEDGER; R13-NZONE-FORM after += R13-SEAM-STEP-PASS. With points 1, 4, 6 and 7 applied: P75 339 to 310 h, median 254 to 244 h. Price: a rebase in pump_arbiter.py and coordinator.py.

**6. A room wish has no effect until THERMOSTAT lands, and room control does not wait for it.** GROUPS.md: a person's own change becomes "a wish". TIMED-WISH only stores a room target; R13-THERMOSTAT makes the solver follow it. Design C6 makes the solver plan with that figure.
Change: R13-NZONE-ACTUATION after += R13-THERMOSTAT. Cost: 0 h.

**7. THERMOSTAT lacks two inputs.** (a) Its answer "when and what it costs" is the quick solve R13-SEAM-SPEED builds (ADR-R13-004, -007). (b) Floors are built twice, coordinator.py:4080 and :8131; R13-SOLVE-INPUTS joins them. Without it the wish must be written in both, or `simulate_plan` ignores it.
Change: after += R13-SEAM-SPEED, R13-SOLVE-INPUTS. Cost: 0 h.

**8. SPEED and SOLVE-RECORD rewrite the same arms in parallel.** SPEED re-uses descents in `_lowest_arm` and the cap repair (D9-s1-03, D9-s1-77); SOLVE-RECORD deletes the `_space_avail` save-and-restore there (optimizer.py:1749-1870, 4068-4083) and `_Descents` (1543). HOT-FILES orders them, but SPEED is ready first. A full edge costs about 24 h median.
Change: in SPEED's note: "the valved walk first; the re-solve and quick solve as a second pull request, after R13-SEAM-SOLVE-RECORD."

**9. One removal, three owners.** The second continuation (optimizer.py:1575, 1592) is in ONE-ENGINE-END's note, in SOLVE-RECORD through R12-SIMPLIFY-P08, and in the live roster's carry on R13-HOT-WATER-STEP. OBJECTIVE must extend the same function (D0-s1-71).
Change: give it to R13-SEAM-OBJECTIVE only; strike "one continuation" from ONE-ENGINE-END; the `_Descents`/`_cop_column` carry goes to SOLVE-RECORD, the continuation carry to OBJECTIVE.

**10. The longest chain is misnamed.** "Depth 10" is hotfix, write door, hold ledger, step pass, room control, form, comments, verification, close-out, release; the chain PLAN.md:82 prints has nine. With the hotfix open it is also longest in hours. A late hotfix moves the close, yet line 97 protects only kernel and speed.
Change: PLAN.md:82 and :97, STATE.md:43: name both chains; add the hotfix and the door to "must not wait".

**11. HUB-SPLIT's reason contradicts its edges.** "Opens the layers the n-zone model and the feeds need", but FEEDS precedes it and no n-zone group follows.
Change: strike that clause; no edge.

## The 25 pairs

All six pairs sharing three files; 76 share two, so the other 19 are from the seams the task names.

1. ASSISTANT-REMOVAL, SETTINGS-TABLE: right
2. WRITE-DOOR, STEP-PASS: right
3. SOLVE-INPUTS, CAPS-AND-FLOORS: right
4. INPUT-RANKING, FIRST-HOUR: right
5. INPUT-RANKING, NZONE-FORM: none needed
6. FIRST-HOUR, NZONE-FORM: none needed
7. STEP-KERNEL, STEP-INPUT: right
8. SPEED, ONE-ENGINE-END: point 9
9. PINS, OBJECTIVE: none needed
10. OBJECTIVE, ONE-ENGINE-END: point 9
11. WRITE-DOOR, POWER-LOOP: right
12. WRITE-DOOR, READINGS: none needed
13. WRITE-DOOR, CAPS-AND-FLOORS: none needed
14. WRITE-DOOR, NZONE-ACTUATION: right
15. HOLD-LEDGER, POWER-LOOP: none needed
16. HOLD-LEDGER, SAFE-STOP: right
17. HOLD-LEDGER, READINGS: none needed
18. TIMED-WISH, NZONE-ACTUATION: right
19. THERMOSTAT, HUB-SPLIT: none needed
20. THERMOSTAT, NZONE-ROOM-LAW: point 6
21. FEEDS, PRICE-SOURCES: right
22. LIFECYCLE, HUB-SPLIT: right
23. HUB-SPLIT, SOLVE-INPUTS: right
24. HUB-SPLIT, CAPS-AND-FLOORS: none needed
25. HUB-SPLIT, NZONE-ACTUATION: none needed

Not looked at: governance and text edges, the card's code, the other 57 two-file pairs, and `closing_mc.py` re-run with these changes; "right" and "none needed" rest on group notes and surveys, not on a code reading of each pair.
