INCOMPLETE: at head 9dea0c7ff83aea2c8970ac08ab0591637dba6d15 the scoped gate and tests/card_browser.mjs had not finished.

Since the head last reviewed in full, 8946bc1f8b439870631d4e598b52e3d29f9cfa51:
- 39abedb648 finding 1 (returns on one run), 2 (one column past a phone canvas), 3 (editor boxes out of a finger's reach), 5 (lines no test held; most of them); two tee orders removed.
- 2d0e3b02a9 finding 4 (an open dialog kept its width when only the window changed).
- ff16b16703 finding 5, the last three lines (arrow key, Tidy, editor frame); docs sentence on the editor.
- 9dea0c7ff8 finding 7 (the docs sentence says what a finger does in the editor).
Finding 6 (Finnish title 5 px past its box at 320 px) is not changed.

Passed at ff16b16703: tests/card.mjs whole; card_drift (49 claimed, 1 identical); structure.py; closure.py no-copies; doc_claims.py (493); archscore dS +0.0000 NULL; mutation table --max 0 (empty scope). By the reviewer: findings 1 to 5 closed.
Scoped gate at 9dea0c7ff8 (MODE: SCOPED, 14 scripts, 31 scoped out): card.mjs, card_drift, env_drift, arch_score_head, plan_view, closure selftest passed; golden.py failed (the base fails 56 of 57 scenarios on the same machine); features.py and the rest still running.
Not done: closures not re-recorded; the "after" screenshots are of 8946bc1f8b; matrix and overlap counts not repeated at the head.
Not met: an arranged layout and the editor still scroll sideways; in the editor a finger drags and does not scroll; on a narrow canvas the editor shortens long names.
