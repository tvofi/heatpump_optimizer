Design review: revise d2a98ca118b9f49d5d9e09982b4886ade5db1777 architecture-unsound

Reviewed design/R11-CI-CASE-SELECT-P2 at d2a98ca118 (round 2), against base b0a4ae22de, in a detached worktree, with the diff ae96c033fb..d2a98ca118. Sibling notes read: design/R11-CI-CASE-SELECT 25fa1f76, design/r11-ci-3885-rest f139601cee, design/r11-ci-3885-queue 43ff5ae6c1.

## Confirmed at the base

- R1 and R2 are answered by cutting the gate. The cut removes both defects, and section 4 records the alternative.
- G7: `_automations_hay`, `_cfgref_hay`, `_hra_tariff` and `_unnamed_fields` occur only at tests/entities.py:871-965. The next `R.section` after `Sensors` (543) is at 2687, so none is read after the span. Moving the F1 saving to P2a holds.
- C5: `case_select.split()` gives `header_hash` equal to the table at f184477ba8 and different at b0a4ae22de, for both scripts. f184477ba8 is an ancestor of the base. Span counts are 65 and 66 for entities and 248 and 252 for features. `git grep -- --cases .github` is empty at the base.
- G8: `git rev-list --first-parent --count 658fcae30b..b0a4ae22de -- tests/entities.py tests/features.py` gives 22.

## Revise points

1. design.md:63-65 (section 3 item 4), 72 and 127. **Item 4 puts a new write path into main, and the precedent it cites does not exist.**
   - `closures-autofix` (.github/workflows/tests.yml:2525) runs only on `github.event_name == 'pull_request'` for same-repo heads (tests.yml:103-105). It checks out `github.head_ref`, so it commits to the PR branch, never to main. No job at the base pushes to main.
   - Under decision 0011 (CLAUDE.md, Identity), only stamps write to main, over the deploy key. A CI job committing the table on every main push that touches a script is a new writer and a new identity on a protected branch. It also adds a self-triggering push, because the table is in `files`.
   - Sections 1-3 make items 1-3's value depend on item 4. The stop rule says items 1-3 ship only with it.
   - Fix wanted:
     - Design freshness on the PR side, the way `closures-autofix` and 3885-rest's P2a re-record already work. Show that item 2's validity rule (merge base against `recorded_at` and `header_hash`) still holds for a table recorded at a PR head and merged under `merge_tables`, including after a concurrent PR moves the header.
     - Price that design per PR, not per main push, in the stop rule.
     - Or keep the main-side writer, but mark it `decision: owner` (0011 and branch protection), drop the `closures-autofix` analogy, and say what P2 ships if the owner refuses.

## Decisions routed (not revise points)

- decision: orchestrator, unchanged from round 1 and still open: plan ownership against design/r11-ci-3885-rest f139601cee, which still has no design-verdict ref. The stepping fixer's `handoff-wip/r11-ci-case-select-p2` 395ab196f5 should not hand off.
- decision: orchestrator: whether item 4, re-cut per point 1, rides in P2 or as its own part (design.md:129).

## Notes for the fixer (carried)

- Carry: R11-CI-CASE-SELECT-P2 (item carry-grammar): design.md:166-167 write `Carry: R11-CI-CASE-SELECT-P2 | dismissed: ...`. `carry_audit.py`'s grammar is `Carry: dismissed: <reason>`. Respell both lines before the note's lines are copied into a PR body.

Seat token count: not reported by this harness.
