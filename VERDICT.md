Fix review: merge 0337e06885d4de77db4e653e23d768c7ef30e996

Round: 1

RESULT python3 tools/ci/sweep.py --self-test at 0337e06885d4de77db4e653e23d768c7ef30e996: 165 checks, 0 failed.

RESULT sentinel revert, missing start sorted as "": 165 checks, 10 failed, the ten rows that a code unit queued, waiting, pending, requested or in_progress with no start time beats an older success, and the same five against an older cancellation.

RESULT predicate revert, the return kept to conclusion failure: 165 checks, 14 failed, including a code unit in_progress at the head with no red left to its run, the queued twin, a running code unit named while a running body unit is not, and a code unit red beside a newer attempt still running left.

RESULT probe through sweep_selftest.World at this head: an older queued code unit with started_at null beside a newer success started_at 2026-12-08T12:00:00Z posts nothing and names the unit still running. An earlier in_progress unit with started_at 2026-12-01T00:00:00Z beside that success posts one dispatch. The '~' key is the one code_red states, and it beats every real stamp.

RESULT git merge-tree --write-tree origin/main HEAD exited 0. The three-dot diff of VERSION, the manifest version, the notes heading, both claim files and the budget files is empty. Live check conclusions have no failure. The role-contract diff against origin/main is empty.

Note: ordering: a code unit that stays queued with started_at null holds the stale pin after a newer success of the same unit, because '~' sorts after every stamp. A unit that later gains a start stamp is ordered by it, and the newer success then wins. Carry: #3885

Note: figure: the body's self-test count of 152 is 165 at this head. The 0 runner-min figure names replay.py, which is not in the tree, so that figure was not re-derived.

bus-nonce: 85135ff29d781cca19e9c0cd8ec21f57
