INCOMPLETE

Delta review of D16-s2-01 (#5209), round 2. The head moves once more (a duty kept by its minimum leg), so no verdict is given on
0d53f2b9b1392e5b18a20da24684af9db5af6401; what follows was measured there and is used again on the new head.

## The defect the new head must remove: reproduced

`kept_leg.py` follows the production coordinator on the finder's rig, minimum legs at their default, map 20 Hz per kW. It counts
writes of the plan step's frequency while the pump is in the other duty, and the minutes such a value stands.

| cell | base 4989674191b5 | 0d53f2b9b139 |
|---|---|---|
| a: a charge kept over a heating step | 0 writes, 0 min | 1, 3 min (50 Hz in hot water) |
| a15: the same, legs of 15 min | 0, 0 | 1, 8 min |
| b: heating kept over a hot-water step, no cycle inside the leg | 1, 5 min | 1, 5 min (40 Hz in heating) |
| b2: the same, a cycle inside the leg | 0, 0 | 1, 5 min |
| c: a disinfection held over a heating step | 0, 0 | 1, 15 min, as long as the step lasts |
| d: a sweep standing down for a cold tank | 1, 10 min | 2, 10 min |
| a and b2 on a moving clock | 0, 0 | 1 each, 3 and 5 min |
| o: a restart inside a charge the actual-duty sensor shows | 0, 0 | 1, 9 min |
| null: legs 0 (a, b), long steps, shared steps, duty control off, no single duty offered | 0, 0 | 0, 0 |

Four things for the repair and its check:

- The class is every pass whose served duty is not the step's, not the minimum leg alone: c and d go through `cycle_duty` and the
  sweep's stand-down and never meet `_kept_leg`.
- `rec.kept_at == now` holds only inside one pass. The writers read the clock again, so a repair that compares it with their own
  `now` passes on a frozen clock and does nothing on a real one. The moving-clock cells show it.
- In cell o no mode write lands, as the select already reads hot water, so the record's landed leg (`rec.leg`) is empty: the kept
  duty comes from the sensor alone.
- The null cells keep every write they have at 0d53f2b9b139, minute and value (`kept_at_0d53f2b9b139.txt`).

## Points 1 to 4, at 0d53f2b9b139

1. No production line differs from ba491cec00 but what main brought: the branch's own three-dot diff of `custom_components/` is
   byte-identical at both heads, the tree equals main 4989674191b5 plus the reviewed patch, the merge commit equals the automatic
   merge, and no commit after ba491cec00 but that merge touches `custom_components/`.
2. Both test repairs fail on the defect and pass at the head. The watchdog's notice removed: `tests/features_surface.py` 1 of 1479
   red, the notice's own check. The three readers put back: `tests/features_actuation.py` 1 of 765 red, the #5209 check. At the head
   1479 and 765 pass. Each of these alone is red too, once: one reader of the three, either channel cut for an owned mode, either
   channel never cut, the learners moved to the plan's split, the watchdog never watching, the notice not persistent, the notice
   without its entity.
3. The finder's harness (sha1 fb6d7a3433355ad08bf1e1daca1b6435ebce2992): 365 of 1410 wrong minutes and 8.61 kWh at the base, 0 and
   0.00 at the head, null 0 at both. It sets both minimum legs to 0, so it cannot see the defect above.
4. `tests/entities.py` 3533 pass, `tests/structure.py` passed with recorded equal to measured, `tests/closure.py no-copies` rc 0.
   Scoped gate (34 scripts): the gate's own run passed the drift, card, replay and score scripts, `tests/features.py` and
   `tests/features_plan.py`; I stopped it there when the head moved and ran the others directly, all green so far;
   `tests/features_model.py`, `tests/features_inputs.py` and the typing census still run.

## The body: two lines stop `pr-contract`, whatever the head

Checked as the workflow calls them; with the two lines below both pass, and `policy_lint.mjs --pr-body` stays at 0 errors.

- Note: body: `carry_audit.py check --body` refuses `Carry: #5346` ("no live roster group lists it": an issue's owner is read from
  main's roster, where the group is not). `Carry: R13-FIX-FREQ-SPLIT` is routed, through the round's roster branch. It is the pull
  request's own group, so the line says why it may: #5346 is the group's second finding, a part the hotfix leaves out.
- Note: body: `figure_lint.mjs --pr-body` refuses the finder's figure, since its path is not in this tree. This text passes:
  "The finder's harness reads 365 of 1410 wrong minutes at the base and 0 at the head, null 0 at both. It rests on the finder's
  branch `handoff/audit-r13-find-B11` (D16/s2, freq_split.py, sha1 fb6d7a3433355ad08bf1e1daca1b6435ebce2992), not in this tree."
- Note: body: "the remaining readers are the learners'" leaves out the disinfection switch's guard, which still asks the last
  cycle's mode: D16-s2-04 (#5210), group R13-SEAM-STEP-PASS.
- Note: body: "for up to half an hour" is the default cycle's figure. The longest wrong stretch is one cycle: 10 min at a cycle of
  10, 30 at 30, 55 at 60, 115 at 120; 0 at the head at each.
