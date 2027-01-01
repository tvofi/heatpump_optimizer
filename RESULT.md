INCOMPLETE: code and its tests are done; the scoped gate, closures and mutation table are running.

# hotfix-r13-block-floor: D17-s3-02, #5108

- Code head: refs/heads/handoff-wip/r13-hotfix-block-floor a5659b528068c89df7bed69889e175335e3ab58c, on f7caa76e9c (handoff-wip/r13-hotfix-joined).
- Release note: Block Space Heating now lets the heating back on when the house reaches the economy floor (your lowest comfort temperature less 1.5 degrees, never below 15), instead of at about 15 degrees.
- Harness F2: 2.25 K at base, -0.25 K at head.
- Null control: 2664 house-kind cells, 288 differ, all at floor 19 with the room 15.50-18.25; floors 14 and 16 identical.
- Passing at this head or its parent: structure.py, features_actuation.py (765), block_duty.py (286), manual_plan.py, guard_pins.py, boost_duration.py (75), closure.py no-copies, doc_claims.py (run at the first commit).
- features.py: my run hit its 1500 s timeout with no FAIL line; not a pass yet.
- Mutation proof: PROOF boost.py:1172 LINE_REVERT, killed by tests/features_actuation.py.
- tests/scenarios.py, named in the brief, is not in the tree; the house kinds were driven through tests/plants.py's cycle helper. The diagnostics bundles under dev/audit/rounds/round9/prestudy/runs/ have comfort floor 19, so those houses have the fault while a block is on.
- Open point for review: night_min_offset is not applied to the release line.

Fix done: a5659b528068c89df7bed69889e175335e3ab58c
