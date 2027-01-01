INCOMPLETE: the scoped gate is still running

Head: 99502b7ddffa1e2bcbb0abe0f29607369b8720ac on refs/heads/handoff-wip/r13-hotfix-two-floor-valve

- Cause: the steady house the saving is measured from combined one value per emitter circuit (3 or more) with one per floor (2).
- Process state: (c), followed without the intended result. Several emitters a floor and the move of two floors onto the zone-group balance each had checks; no check solved a house with both.
- Since: 12.0.0. 11.3.4 and 11.3.5 plan the same house. First bad merge 3e0d92eee2 (#5033).
- Hit: two floors, a mixing valve mode other than none, two or more emitters on at least one floor.
- Cost test: the detector costs about 6 s in tests/features_model.py, which the gate already runs. Built here.
- Null control: 68 houses, 44 planned before and 68 after, 0 of the 44 moved by a bit.
- Gate: every step that has ended is green but tests/golden.py, red once inside the gate. Alone it is green at the base and at the fix, 57 scenarios equal to main. The reason for the red is open.
- Still running: tests/entities.py, the steps after it, and the finder's whole grid at both ends.
