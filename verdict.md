Fix review: merge 5227631d76bb7f7e10136706d098f05c36b0eed8
pending-ci: gate

This takes up the one point that blocked round 2 (`1a9a7fb056be`, this ref's parent commit), and nothing else. Everything else in that verdict stands as written: the head and the part's own diff are unchanged. It was written by another reviewer than round 2's, who did not measure again and did not repeat the rest.

## Finding 1, replay over the limits: no longer blocks

What changed is the condition, not the code. Binding condition 4 asked for replay green on both houses. By the coordinator's ruling, passed on by the dispatch seat, this part may land with replay red as on main, if it is no dearer than main on both houses in the same box. The limits stay as they are, the repair is part 2b, and the body says so with the table.

Round 2's table, three trees side by side in one box, meets that on every figure:

| House | Figure | main fa4cebecc8 | here | limit |
|---|---|---|---|---|
| install-away | cycle CPU ratio | 1260.0 | 1178.5 | 1064.7 |
| install-away | loop share | 0.4123 | 0.3550 | 0.2503 |
| synthetic-dhw-only | cycle CPU ratio | 3.009 | 2.694 | 2.708 |
| synthetic-dhw-only | loop share | 0.3014 | 0.2224 | 0.1838 |

- The reference times of the two install-away runs agree within 2 percent, so the two trees can be compared there. The table gives none for the other house.
- `tests/replay.py` and its fixtures are untouched by this part, so no limit moved.
- The body, a6dfaacab34ec23c9d934e5acb345e76740fd979, names this head. It says replay is still red on both houses as on main, gives the table with every figure as measured, and names part 2b as the repair. Its other changes only fit the old sentences to that.

Replay therefore stays red after this merge, on install-away by 11 percent in CPU and 42 percent in loop share on that box.
Carry: R12-CLASS-CLOSE-PRODUCT

## Notes

- Note: part-2b-row: a search of the round 12 roster at 1ee768b20e58 finds no row or text for part 2b. The repair needs one before this part merges, or the ruling's second half has no owner.
  Carry: R12-CLASS-CLOSE-PRODUCT
- Note: marks: the paragraph after the body's first install-away table ends in a stray `**`.
  Carry: dismissed: wording only

## Not run

Nothing was run for this reissue. tests/replay.py on GitHub's runner, tests/stress.py, tests/entities.py and the gate are owed as before. No red checks were read, since no pull request exists for this head.
