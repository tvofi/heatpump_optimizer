Evaluation review: approve 72d095034914f2982d86bd4225fb00fd2540f544

Second-seat review of the addition to round 13's start evaluation: commit 72d095034914f2982d86bd4225fb00fd2540f544 (refs/heads/eval/r13-add) against its parent 33e2da68713ca20c1ddd967d29b511bd2b4ebfea. This seat wrote neither. Contract: `dev/governance/roles/evaluator.md` and decision 0018 at origin/main 9fdad610b6dde673db474719a0c1ba8b0383131c. The approve is of the two rows as a read of ad52e4eac46d552367e43d6f1be98c066fa14075, which is what they cite. Three things the owner or the orchestrator must know before merging are under "Before it merges"; two sentences that are wrong or will be are under "Notes on the rows".

## Before it merges

1. **Order.** On the join the brief names (origin/main, 33e2da6871, e588dfe3bf, 72d0950349) with no branch that carries the two workflows, `check_scopes.py --round 13` goes from `ok ... 0 gap(s)` to `FAIL ... 3 gap(s)`: the review sha, and `grades .github/workflows/ha-beta.yml, which is no object` and the same for ha-typing-bump.yml. Neither file is on origin/main. eval/r13-add passes only on a tree that already holds both files, so it merges with or after the pull request that adds them, never before.
2. **Merge commit, not squash.** With REVIEW-BLOCK.patch applied and eval/r13-add squashed in, the check prints `review sha '72d095034914f2982d86bd4225fb00fd2540f544' is not a commit in the ref's history` (run, control below).
3. **`objects` is frozen at 72d0950349 once `review.sha` names it.** The check compares the record's `objects` with the file at `review.sha`; any later edit of a row, the two corrections below included, needs a new reviewed commit and a new `review.sha`.

## 1. The rows against the files

Read at ad52e4eac46d552367e43d6f1be98c066fa14075 with `git show`.

`.github/workflows/ha-beta.yml`, keep, NO-READ of cost and yield: holds.

| claim | file | |
|---|---|---|
| started by `schedule` cron `23 3 1-7,24-31 * *` and `workflow_dispatch`, nothing else | `on:` has those two keys only | holds |
| no workflow calls it | `git grep -l workflows/ha-beta.yml <sha> -- .github/workflows` prints nothing; no `workflow_call` | holds |
| one job, `timeout-minutes: 45`, `contents: read`, no secret, no environment | one job `nightly-ha-beta`; no `secrets.` and no `environment:` in the file | holds |
| header: outside REQUIRED_LANES, no required context | header lines 3 to 7 | holds |
| absent at v11.0.0 and at `<T>` (v12.0.0) | `git cat-file -e` fails at both, and at origin/main | holds |
| 28 lines | 28 | holds |
| "14 or 15 firings in a 31-day month" | days 1-7 and 24-31 are 15 days in a 31-day month, 14 in a 30-day month, 12 or 13 in February | **wrong as worded**, note A |

`.github/workflows/ha-typing-bump.yml`, keep, NO-READ of cost and yield: holds.

| claim | file | |
|---|---|---|
| started by `schedule` cron `17 2,14 * * *` and `workflow_dispatch` with inputs target_version and dry_run | `on:` lines 31 to 44 | holds |
| no workflow calls it | grep prints nothing; no `workflow_call` | holds |
| four jobs, timeouts 5 (withdraw), 25 (prepare), 25 (check), 15 (publish), 70 minutes at most | lines 57, 92, 190, 235; 5+25+25+15 = 70 | holds |
| check and publish start only on `status=ready` | prepare's `check` step writes `action=publish` only when `check-release` prints `status=ready`; `check` has `if: needs.prepare.outputs.action == 'publish'`; publish needs `needs.check.result == 'success'` | holds |
| a firing with the lock current is withdraw and prepare alone | follows from the two `if`s | holds |
| header: not a GATE_FILE, never in REQUIRED_LANES | header lines 5 and 6 | holds |
| pushes chore/ha-typing-bump, opens the standing pull request, merges by API | publish job, header lines 16 to 25 | holds |
| absent at v11.0.0 and at `<T>` | `git cat-file -e` fails at both, and at origin/main | holds |
| 506 lines | 506 at ad52e4eac4; 512 at pr3b | holds at the ref cited, note B |

Both rows open with the same 588 characters as the ruled row for `.github/workflows/hassfest.yml` (the two NO-READ commands and "not `CI`'s called workflow"), byte for byte, so the NO-READ reads are the ones already reviewed and ruled; they were not re-run here. Term claims: 0018 defines `product_green` as the share of main's concluded `CI` push runs whose `gate` job succeeded; a workflow that is no `gate` check and no required context does not move it, as both rows say. No `change`, no `remove`, so no card to attack.

### refs/heads/handoff-wip/r13-ha-deps-pr3b

It did not exist when this review started and exists now: bafd9cb66cd229cf78d7c6b12f09ba438298e110, two commits on top of ad52e4eac4.

- `ha-beta.yml`: identical. No row changes.
- `ha-typing-bump.yml`: 7 lines added and 1 removed, all inside the publish job (a step that names main's head, an env `PINNED`, and `git show "$PINNED":...` in place of `origin/main`). Triggers, jobs, `if`s, timeouts, permissions, environments and the header are unchanged, so verdict, term, cost cap and trigger claims stand. **One number in the row changes: 506 lines becomes 512**, and the ref the row says it was read at is no longer the newest (note B).
- The check on the join with pr3b in place of pr3, patch applied: `ok start evaluation round=13: 0 gap(s), 17 card(s) beside the finders`.

## Notes on the rows

- **A.** ha-beta's "14 or 15 firings in a 31-day month" should read "15 firings in a 31-day month, 14 in a 30-day one". The cap it feeds (one job of 45 minutes a firing) and the verdict do not move.
- **B.** If pr3b is what lands, ha-typing-bump's "506 lines" and "read at refs/heads/handoff-wip/r13-ha-deps-pr3 (ad52e4e...)" describe a superseded read; the file on main will have 512 lines. The same sentence is in ha-beta's row, whose file is identical on both.
- **C.** ha-beta's row states "no secret, no environment"; ha-typing-bump's row is silent on the same point, where the file has `environment: record-writer` on withdraw and publish and reads four secrets. Not false, uneven.
- **D.** "it adds to both sides of `product_green`'s count": only its merges do, being pushes to main; the pull-request `gate` runs it causes are outside that term.
- **E.** "which joins main before the baseline" is a statement about the future; nothing in the tree answers it.

None of A to E moves a verdict, a tally or a card, which is why the verdict is approve. A and B are literal counts the tree answers; correcting them is a new commit and, by point 3 above, a new review sha, so the choice is made before the merge or not at all.

## 2. Tallies and shares, recomputed

`recount.py` (on this branch) classes each row by `dev/audit/config/objective.json`'s `objects` globs and counts from the rows: `python3 -I recount.py <parent's EVALUATION.json> <commit's> dev/audit/config/objective.json`.

| | objects | keep | change | NO-READ keeps | share |
|---|---|---|---|---|---|
| parent, recount = recorded | 233 | 220 | 13 | 208 | 208/233 = 0.8927 |
| commit, recount = recorded | 235 | 222 | 13 | 210 | 210/235 = 0.8936 |
| gate class, parent | 26 | 24 | 2 | 24 | |
| gate class, commit | 28 | 26 | 2 | 26 | |

Every `tally.by_class` and `tally.total` number equals the recount at both commits; `cards` 18 equals the card count; 13 rows carry a card at both. `unscored_share` prints 0.89 at both; the exact share rises by 0.0009 and stays under round 12's 212/232 (0.91), so "direction is down" still holds against round 12.

## 3. Nothing else moved

A leaf-by-leaf diff of the two JSON documents (974 leaves, 978): 4 leaves added (verdict and evidence of the two rows), 8 changed (`tally.by_class.gate` keep, objects, NO-READ; `tally.total` keep, objects, NO-READ; `tally.unscored_share`; `not_followed[0].why`). Every other top-level key is equal as a whole: `_rule`, `round`, `status`, `reads`, `evaluator`, `reviewer`, `review`, `graded`, `terms`, `term_summary`, `cards` (all 18, every `decision`, `ruling`, `gates_finders`), `e12_cards_after`, `not_read`, `check`, `helpers`. No other verdict or evidence in `objects` differs. The commit touches one file.

## 4. The sentences left as written

A search of every string in the record for 233, 208, 220 and the gate class's 26 finds four, all inside two cards: E13-TOKEN-LEDGER `for_the_owner` ("the 233 objects graded here: 208 of them") and `term` ("208 of 233"); E13-GATE-RED-CAUSE `for_the_owner` ("all 26 gate objects") and `term` ("26 objects NO-READ -> read"). Both cards carry `decision: accepted` and a `ruling` dated 2026-12-31. They are the text the owner ruled on, the evaluator may not rewrite a ruled card, and they were rightly left. They now read 235, 210 of 235 and 28; neither card's proposal, cost or null control depends on the count. No other sentence outside the changed keys names a moved count.

Not this commit's, seen in passing and unchanged from the ruled parent: `_rule` still says `ruling`, `decision`, `reviewer` and `review` are empty or null, `status` is `pending-review`, and `check.printed` quotes 20 gaps; all three predate the review and the rulings.

## 5. How the record names this review

`check_scopes.py` needs `review.verdict == "approve"`, `review.sha` a commit in the ref's history, and `objects` at that commit equal to the record's. REVIEW-BLOCK.patch is the smallest edit that does it: `sha` becomes 72d095034914f2982d86bd4225fb00fd2540f544, and `scope` keeps the first review's text and adds the commit it approved (39df9e3498359090889f76c38d31ca8b4080880b, 233 objects) and this review's ref. `verdict`, `round` and `reviewer` are untouched. It applies to the file as 72d0950349 has it (blob b2de3c2daa).

Throwaway worktree from origin/main 9fdad610b6, each branch joined with `git merge --no-ff`, `python3 -I tools/audit/check_scopes.py --repo . --round 13` after each step:

| tree | result |
|---|---|
| main + 33e2da6871 + e588dfe3bf | `ok start evaluation round=13: 0 gap(s), 17 card(s) beside the finders` |
| + 72d0950349 | `FAIL ... 3 gap(s)`: review sha 39df9e34 "graded other objects than this record", and the two files "no object" |
| + REVIEW-BLOCK.patch | `FAIL ... 2 gap(s)`: the two files "no object" |
| + ad52e4eac4 | `ok start evaluation round=13: 0 gap(s), 17 card(s) beside the finders`; `ok coverage tracked=25754 in_universe=2237 excluded=23517 unclassified=0`; rc 0 |
| + bafd9cb66c (pr3b) | the same `ok` line, rc 0 |
| control: main + 33e2da6871 + e588dfe3bf + ad52e4eac4, 72d0950349 squashed, patch applied | `FAIL ... 1 gap(s)`: review sha "is not a commit in the ref's history" |

No accepted card carries a `merged` commit, so the rule that a card's commit must come after the review binds nothing today; a card merged later is after 72d0950349 as it was after 39df9e34.

## Not done

- The two NO-READ commands were not re-run: `<produced>` is not in this container, and the text is the ruled hassfest row's.
- Neither workflow was reviewed as code, and none has run. No security or privacy finding was met.
- No token ledger in this container: the check prints `LEDGER unread`, so the seat-of-the-graded-round rule was not exercised.
- No test suite was run; nothing but this branch was pushed.
