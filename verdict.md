Plan review: approve db1021c431c6735b2a52201064d4bcda599586d1

Delta review of 7f2d990d..db1021c4, read 2026-12-24 against main d46b45d3 and 7fb57fa3, the live roster at f86e15e7, the judge's ref c906a7af and GitHub. Group names drop the `R12-` prefix. The five surviving findings are each placed once, in a live group that has not handed off. The notes do not block.

## The five placements

| finding | group | stage, plan and live | owns the file |
|---|---|---|---|
| D14-s2-82 (production, listed first) | SEAM-learners-admission-F | not started in both | coordinator.py, which holds `_curve_day` and `_curve_day_worst` at main |
| D14-s1-82 | GOV-metrics | design in both | bus.sh and r12_d14_gh_inputs.py; see note 1 |
| D14-s1-83 | GOV-metrics | design in both | r12_d14_gh_inputs.py and r10_rca_flush_dispatch.py, both added by this move |
| D14-s1-84 | GOV-metrics | design in both | r12_d14_gh_inputs.py |
| D14-s2-81 | GOV-scan-coverage | not started in both | bugclasses.json |

- None of the three groups has a pull request, a `fix/` branch or a `handoff/` ref on origin.
- The two departures from the judge's carries are right: INSTR-OWED-LINES is done (#4829), and SEAM-learners-admission has handed off (#4843).
- The briefs carry the judge's numbers, controls and fix notes. That includes the refusal of the finder's fix for D14-s1-83 and the dropped run-name half of D14-s1-84. The two step names and `MAIN_GRADED_CHECKS` were read in the files.
- The duplicate D14-s1-81 has one `merge` row, into SEAM-cycle-lifecycle, which holds #4462 (open). The judge's addition is a carry there.

## Notes

1. **D14-s1-82 needs a file that no group lists.** The brief says that tools/audit/seat/topic_grammar.py owns the families. At main that file knows only the `-p<N>` suffix, and has no `audit-` or `prepr-` family, so the fix has to edit it. Add it to the files of GOV-metrics. No other group lists it, so no order changes.
   Carry: R12-GOV-metrics
2. **SEAM-learners-admission-F has reached the live roster since the plan was read, without D14-s2-82.** It holds the other ten findings. The plan's sentence that the group is not there was true at ea06b2ed. The live roster needs the finding, not the group.
   Carry: R12-SEAM-learners-admission-F
3. **The body of #4843 still says `Closes #4760`.** The plan says so too. The line has to go before that merge, because D14-s2-82 is a member of the class and is still open then.
   Carry: R12-SEAM-learners-admission
4. **The lint count depends on the checkout.** `brief_lint.mjs` gives me 23 errors where the plan states 20. All 23 are cited paths not found in the tree or at a cited commit. The list is the same before and after this move, which is what the plan claims.
   Carry: dismissed: no error comes from this move

## Checked and holding

- **Nothing else changed.** PLAN.json and the roster were compared field by field. Besides the five findings and the duplicate, the changes are: the file, class and brief lines of the three groups; the roll-up line of #4760; the carry in SEAM-cycle-lifecycle; CATCHUP-D14-M3M4 set to done, leaving the objective block with its 14 edges; and the pinned roster blob. No `after` list and no size changed.
- **Register.** The five new rows equal the judge's rows. 1061 rows.
- **Counts.** 1048 finding ids became 1053; none was lost and none is in two groups. The 444 issues are the same. 135 groups, 89 open. PLAN.json and the roster agree on the findings of all 89, and no `after` edge dangles.
- **Time: reproduced.** `replan.py` at coordinator cap 3 from 2026-12-24T01:30Z, run in the plan's checkout: closure 2027-01-04T03:00Z before and after; 69 batches and 22 stamps before, 68 and 21 after. The start and finish of every open group are the same. My output equals the published PROJECTION-r11.json outside its `generated` block. Cap 2 gives 242.82 h and 2027-01-07T08:08Z. Main's copy of the tool gives 23 stamps after the move, with the same closure and batches.
- **`objective-check`: OBJECTIVE PASS** on a local commit over d46b45d3 and on one over 7fb57fa3: critical path 242.82 h, floor cost 0.0 h on both.
- **Shared file.** GOV-metrics and GOV-scan-coverage both list r10_rca_flush_dispatch.py with no edge between them. Both briefs say that the one that merges second re-measures.
- **Private items: none found** in the added lines, by a pattern scan and by reading the prose, the briefs and the register rows.

Not run: the suite, `prepr`, mutation, and the finder's, verifier's and judge's harnesses. The figures of the findings are the judge's.
