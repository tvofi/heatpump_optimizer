Evaluation: 72d095034914f2982d86bd4225fb00fd2540f544

Addition to round 13's start evaluation: one commit on 33e2da68713ca20c1ddd967d29b511bd2b4ebfea, refs/heads/eval/r13-add. No `change`, no `remove`, no new card; no ruling, card or other verdict touched.

## Added rows

- `.github/workflows/ha-beta.yml` — **keep**, NO-READ of cost and yield: absent at v11.0.0 and at v12.0.0, so no run of the graded window is its; started by cron `23 3 1-7,24-31 * *` and `workflow_dispatch` only; cap one job of 45 minutes, no secret; advisory and outside REQUIRED_LANES, so no layer-1 term is read through it (its reds would be gate yield where `escapes` would fall); 28 lines.
- `.github/workflows/ha-typing-bump.yml` — **keep**, NO-READ of cost and yield: absent at v11.0.0 and at v12.0.0; started by cron `17 2,14 * * *` and `workflow_dispatch` only; cap 70 runner minutes a firing over four jobs (5, 25, 25, 15), two of them only when a new stable release is ready; its lock pull requests and merges add runs to `gate` and to main's `CI` without it being a `gate` check; no layer-1 term is read through it, the lead time of a hand-made lock bump being what it would remove; 506 lines.

Both read at refs/heads/handoff-wip/r13-ha-deps-pr3, ad52e4eac46d552367e43d6f1be98c066fa14075 (refs/heads/handoff-wip/r13-ha-deps-pr3b does not exist on origin).

## Counts moved

- `tally.by_class.gate`: keep 24 -> 26, objects 26 -> 28, NO-READ 24 -> 26, change 2.
- `tally.total`: keep 220 -> 222, objects 233 -> 235, NO-READ 208 -> 210, change 13.
- `tally.unscored_share`: 208/233 (0.89) -> 210/235 (0.89).
- `not_followed[0].why`: `208 of the 220 keeps` -> `210 of the 222 keeps`.
- `term_summary`: unchanged; it names terms and holds no object count, and neither file moves a term's read.
- Left as written, being the owner's ruled cards: E13-TOKEN-LEDGER (`for_the_owner`, `term`) says `233 objects` and `208 of 233`; E13-GATE-RED-CAUSE (`for_the_owner`, `term`) says `26 gate objects`. They now read 235, 210 of 235 and 28.

## check_scopes on the joined tree

Joined: origin/main 9fdad610b6dde673db474719a0c1ba8b0383131c, 5044 at 33e2da68713ca20c1ddd967d29b511bd2b4ebfea, 5037 at e588dfe3bf94f291dd7bde63097a0c6310eb1753, ad52e4eac46d552367e43d6f1be98c066fa14075, merged in a throwaway worktree.

- Before this commit: `python3 -I tools/audit/check_scopes.py --repo . --round 13` -> `FAIL start evaluation round=13: 2 gap(s), 17 card(s) beside the finders`, the two gaps being the two files above; `ok coverage tracked=25754 in_universe=2237 excluded=23517 unclassified=0`.
- With this commit merged in: `FAIL start evaluation round=13: 1 gap(s), 17 card(s) beside the finders` — `dev/audit/yardstick/round13/EVALUATION.json at review sha 39df9e3498359090889f76c38d31ca8b4080880b is missing or graded other objects than this record`. That is the review's commit and the only gap.

## Further objects

None: the joined tree's check named no object without a verdict but these two.

## Not done

- No run of either workflow exists to read; the cost lines are the files' own timeouts and triggers, not measurements.
- The files were scored on trigger, cost and term, not reviewed as code; no security or privacy finding was met.
- No full test suite, by instruction.
