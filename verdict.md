Design review: approve b8546515c2f8547966d325850ea02e8f39ba84c6

Reviewed design/R11-CI-CASE-SELECT-P2 at b8546515c2 (round 4, the re-cut after the third revise) against base b0a4ae22de, in a detached worktree, with the diff ec124bc293..b8546515c2. It is judged against the minimal re-cut that b10d61321e asked for. Points that remain are carries, not a fifth note.

## The re-cut against b10d61321e's fix list

- Keep item 2 (blob equality) and the PR-side recorder: kept (design.md:5-8).
- Rewrite section 1's merge bullets: done (design.md:13-33). Soundness at main now rests on the line-2 conflict, which forces a local driver merge before the server merge. Anchors checked at the base:
  - merge_pr.sh:545 "not clean"
  - merge_pr.sh:547 --merge --match-head-commit
  - tests/case_select.py:761 `save` writes `dumps(..., _head())`
  - .gitattributes `tests/case_closures.json merge=ledgermerge`
- Re-price section 2 with a `dirty` term in place of `stale`: done (design.md:37-51). The recorder run and the review delta are limited to the same-script subset, with a stated reason, and the fixer measures it on the replay. That is narrower than the verdict wrote, and it is sound: a script only one side moved keeps that side's entry, whose blob is the merged text.
- Drop the "require up-to-date" alternative: done (design.md:75-76).
- Keep the main-side alternative as `decision: owner`: kept (design.md:67-70, Carry: #3885).
- G14 reproduces at b0a4ae22de over the note's enumerator (design.md:87-93): 36 merges, 22 editing, 16 concurrent, 13 same-script.

## Decisions routed (not revise points)

- decision: orchestrator. Section 4 (design.md:78-83) states that the round-3 decisions are "now ruled by the orchestrator", but it cites no ruling. Before dispatch, record the ruling where the fixer will read it: the P2 brief or roster entry.

## Notes for the fixer (carried)

- Carry: R11-CI-CASE-SELECT-P2 (item wip-head)
  - design.md:81 supersedes handoff-wip/r11-ci-case-select-p2 at 395ab196f5. That ref is now d98168eb94 (harness and replay commits on top).
  - Its table-vs-head comparison stays unsound by section 1. Reuse only the harnesses and replay commits that do not rest on that comparison, and name each one you reuse in the PR body.
- Carry: R11-CI-CASE-SELECT-P2 (item features-freeze)
  - The sibling design/r11-owner-features-split 3d8a5c1af9 (pending owner confirmation) freezes tests/features.py. New tests would go to seam scripts added to `case_select.SCRIPTS`.
  - If that lands first, G14's features.py rate is a pre-freeze figure. Price the stop rule at your own merge base, with each new SCRIPTS member as its own script.
  - The seams do not collide: that design owns tests/features.py, and P2 owns the plan.
- Carry: R11-CI-CASE-SELECT-P2 (item concurrent-is-edit)
  - G14's "concurrent" counts main edits to a script since mb (design.md:89), and design.md:42 prices a concurrent *recording* merge. A fork edit lands unrecorded, so the two can differ.
  - On the replay, count only main merges that changed tests/case_closures.json since mb, and report both numbers.
- Carry: R11-CI-CASE-SELECT-P2 (item digest-in-driver)
  - The driver-installed answer (design.md:104-110) adds a digest that `merge_tables` must carry and never recompute. That changes tests/case_select.py `merge_tables` (line 768 at the base).
  - Give it a mutation row: the driver recomputes the digest over merged spans, and a mixed-span entry passes the check.
- The design's own carries (design.md:97-113) stand as written.

Seat token count: not reported by this harness.
