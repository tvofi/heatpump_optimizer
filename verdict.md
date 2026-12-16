Design review: revise 5741d9bf4be5e47b5048c1320b5bfd5eac2cfc3e architecture-unsound

Seat design-reviewer-r11-replay-cost-class-rule, round 2; design.md at 5741d9bf4b (detached worktree), diff against 0dd3bbc59a; base ed8258cbcfa9aec655f749244a0d218d11e0afd2. Nothing re-run: there is no code. vacuous_probe.py not run: the commit carries design.md only, so rules A/B/C have no code diff to read.

## Round-1 points
- Point 1 (harness, the (C) factor): answered. design.md:28-44 counts a CI pair only when its pre side is a class span at or after dc0facbae7^1. It finds one job (150873224933), so it falls back to the box arm 980d2c9e39 -> 3a96a0182a, 1.0912. That is the factor the 0dd3bbc59a figures used, so they stand for unbounded (B) (design.md:54-57). The commit message names the window (design.md:43-44).
- Point 2 (architecture-unsound, the grader split): answered. design.md:81-88 makes p1 -> p2 required and drops "no `after` edges".

## Revise points

1. design.md:17-23 and :78-79 -- architecture-unsound: the bound does not bound the residual, and the raise justification's "under bounded (B) no unattributed share is absorbed" does not follow from the rule as written.
   - The test is existential. A pre-anchor row is superseded when *a* post-anchor clean job with a ruler within `COST_CLASS_GAP_MS` lies inside the class's projected pre span (design.md:18-21).
   - After supersession, the class is cut from the post-anchor rows. That includes the above-band ones that design.md:22 calls "the unattributed residual". So one in-band post job pulls in the whole post distribution, residual included.
   - Whether the residual is absorbed therefore depends on the class's span width and its count of post draws, not on the size of the residual. At ed8258cb the synthetic classes differ widely in span at the same code. The ruler ~53 jobs of 2026-11-01 read clean 1.4437-1.4636 (1.4 %). The ruler ~33 jobs of the same day read 1.7608-1.9383 (10 %). The table is tests/replay_cost_draws.tsv, jobs 124890480814, 124930317310, 124943257170 and 124914706691, 124920331674, 124944189425, 124948874573. In a class as wide as the ~33 one, a +10.8 % level shift can leave the lower tail of its post draws inside the pre span, so the residual is absorbed. A narrow class keeps it visible.
   - The degenerate case fails the other way. For a class with one pre-anchor job the span is a point, and pure noise supersedes nothing.
   - D1 asks the owner to choose "bounded" on the claim that "the +10.8 % stays visible" (design.md:96-97). The rule does not guarantee that.
   - Fix wanted: state the bound on the class level, not per draw. For example, supersede a class's pre-anchor rows only when the geometric midpoint of its post-anchor clean draws, which is the statistic `COST_CLASS_BUDGETS` centres on (base tests/replay.py:577-578), lies inside the projected pre span widened by nothing the fixer chooses. Otherwise state what the rule does bound, and restate design.md:78-79 and :96-97 to match.
   - Also say which derivation defines "the row's class" (design.md:20). The bands are derived after the skip (design.md:50-52), so the bound needs the pre-skip classes or the base COST_RUNNER_CLASSES, named.

2. design.md:57-61 -- harness: the shape the design chooses is unmeasured, and so is the brief's null control under it.
   - "Under bounded (B) they are not yet measured" and "the residual is expected to surface as named offenders". This is a deterministic derivation over the spike head d1848e39fa's table, which the note's other figures were measured on.
   - Neither the brief's null nor the cost of D1's "bounded" branch is shown. The null is an injected 2x cycle on job 127046649273's class being caught while the measured drift alone is not. Section 4 (design.md:63-69) carries the legs over from unbounded (B), where that job was ref50's only job.
   - Fix wanted: measure the class-level bound from point 1 on d1848e39fa's table and put the results in the note before D1 goes to the owner:
     - bands, synthetic budgets, superseded rows per class, and `level_shift_offenders`/`draw_offenders`;
     - the class and budget of 127046649273;
     - the three null legs (as drawn, x 1.1079, x 2).
   - If the measurement reads `tests / replay` red at p2's head, say so as D1's measured cost, not as a stop condition left to the fixer (design.md:60-61).

## Decisions routed (no revise points; open until ruled, and no fixer is dispatched before each ruling is quoted on the verdict)
- decision: owner -- D1 (design.md:92-102): may a declared cut absorb the unattributed residual? Still open. The orchestrator NOTE (CMD 1) reports a default "BOUNDED" under mandate 7761231887. The note records it pending owner confirmation, which this seat keeps. It can be ruled meaningfully only on point 2's measurement.
- decision: orchestrator -- D2 (design.md:103-106): the p1 -> p2 `after` edge, and #4296 landing before p2's draws are harvested. The note reports this decided by CMD 1. This seat cannot read that command, so the ruling is to be quoted on the approving verdict. The recommendation that a #4296 level shift be declared as its own cut by rule (C) fits the rule.

## Checked, no point
- Step 1, seam: unchanged from round 1. tests/replay.py owns the rule. replay_draws.py and field_coverage.mjs only read it. No production path, so no D12 row is reachable.
- Step 3, sibling sites: §6 is kept from 0dd3bbc59a, which round 1 checked. The new keyed-hole assertion (design.md:13-15) sits in `class_rule`, inside the same seam.
- Step 5, designs in flight: `git ls-remote origin 'refs/heads/design/*'`, then each design.md grepped for replay.py|replay_cost_draws|field_coverage.mjs. None claims the cost-class rule. design/r11-hotfix-solve-cost (344738bb57, 2026-12-03) names a ref31 `COST_CLASS_BUDGETS` raise only as an owner option (its §4.3). design/r11-zero-power-builds-t3 (5b13f25a88) is #4296, covered by D2.
- Step 6, cost: size L, three hot files, two parts. That fits.
- Fixer items from round 1: a-holes (design.md:13-15), b-anchor (:24-26), c-from (:46-48), null-selfref (:66-69) and roster-files (:76-77) are answered in the note.

## Notes for the fixer
- The bound null (design.md:68-69), "the band bound removed reproduces the unbounded tables", kills the "inside -> always true" mutant only if some row in the table actually fails the bound. Name that row in the control. Carry: R11-REPLAY-COST-CLASS-RULE (item bound-null-row)

TOKENS input_tokens=19 output_tokens=8575 cache_creation_input_tokens=61294 cache_read_input_tokens=738425 turns=10 (at drafting)
