# State: fix-r13-hot-water-step
Head 05236650cdd0d994b7ed4e6e83285a60cdb5f547 on handoff-wip/r13-hot-water-step (and -wip): the solve record at 0ab745bec3, main 33fe6194ce, two commits.
## For whoever goes on
- Where the solve record moves again: merge main into its head, cherry-pick the two commits, then `tests/structure.py`, the mutation table with `--max 0`, `same.py`, `features_dhw`, `features_model`, `guard_pins`, `optimality`.
## Ruled out
- A tank walk per distinct draw: 35 s in one house. One walk at the first row's level: breaks lockstep's rule.
- "Misses no more" without the planners' 0.05 K: surplus 3.05 in place of 1.66, 5 redundant steps.
- A set-point held to the outlet limit in a tank of its own: cheaper in one house, misses twice as much there; no gain in eight others.
## Helpers here, tools/
`compat.py HARNESS ARGS` runs a round-13 finder's harness on a tree with the solve record (H72=1 for #5115); the harnesses lie on handoff-wip/finder-r13-D0-s1..s3 and probe/r13-find-D2-s1-neon, -D9-s1-neon. `same.py TREE OUT` plans 26 houses; `carries.py TREE` the unmeasured carries; `rep48.py TREE` and `own48.py TREE` the tank behind a low outlet limit; `calls.py TREE SCENARIO OUT` counts calls.
