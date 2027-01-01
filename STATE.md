# design-r13-message-path, second round
Work in progress: design/r13-message-path-wip (note and spike/). Predecessor read at 2c5945a0f7.

Done
- Points 1 and 3: told ids kept 3 h into a run; an update counts the old `sent` and the registry's remembered ids as told; the cold watch's whole state is stored. spike/restarts.py in a real core.
- Point 2: nothing silences another message but two explained pairs; new ones of a group go out as one message. spike/check_rule.py, all pairs.
- Point 4: spike/houses.py runs the real step() on 100 houses; matrix running.

Next
- choose the memory of an old floor (48 h to 10 days) and the second clock for Off windows; years.py again; sketch.patch; design.md; RESULT.

Ruled out
- "A clear by its check ends a told id": the floor-return and plan checks clear at the first payload before they can judge.
