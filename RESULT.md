COMPLETE: design-r13-help-page-v3
Design: 59620677ea2dcc8872d50afcf9adda8814984e2e

Note: `design.md` with `spike/` on refs/heads/design/r13-help-page-v3. Ground v12.0.0, d04c3bef186f3f4df0bc8d4eead12773a32b869c. Answers the review at fe46d025e7. No production code, no pull request.
28 rows as before, 11 symptoms, 158 texts; 17 rows can be Fine, 11 never are.
Both test files are all ok on v12 (`test_page.py` 30 checks, `test_v3.py` 25); each of the six mutants fails.

## The four revise points

1. **A dead sensor and Fine.** Answered in section 1 ("A plan's figure is only as good as its start") and section 2, rows 1 to 3; `start_read` and `keeps` in `spike/page.py`. `plan_cold` is proved by the house sensor (with two zones the lower floor too) or the room average, `plan_dhw` by the tank. Test: 72 solves, one sensor silent before each. The hot-water half is now reproduced: "Heating" is believed only from a select that lists its options. Beyond the review: a shortfall from a calculated start is Cannot tell too, because a full tank with a dead sensor "falls" 11.0 °C short and with the sensor alive 0.0.
2. **Fine when nothing was judged.** Answered in section 1 ("a verdict's default value is none"), sections 2 and 3. `setup` keeps how many comparisons were judged on readings; `learned` is Shown. The rule is held for every row: 43 proofs against a fresh coordinator in 23 houses, none present. It found more than the review named: the proofs of `your_choice`, `plan`, `obeyed`, `efficiency` and `notices` held defaults too, and are replaced.
3. **The known weakness.** Answered in section 5: the text, Look here in `hot_water`, no new row. Three two-zone combi houses are added. Group that removes it: R12-OWNER-COMBI-LAYERED, which has this weakness on the roster; no round 13 group names it, so the planner must confirm or move it.
   Carry: R12-OWNER-COMBI-LAYERED
4. **The card.** Answered at the head of the note and in section 4: the card tab leaves for `design/r13-help-card`, named and not written, with R13-CARD-HOUSE. The row `versions` ships with it, so 27 rows ship here.
   Carry: R13-CARD-HOUSE

## The review's notes

- Taken in the note and spike: one scale for the combi tank; a sensor on no list is Cannot tell; the efficiency refusal before the alarm; "upper" floor; the sentence on cooler rooms in combi houses; numbers rounded.
- The assistant's files are still in v12; their removal is ahead of step 1.
  Carry: R13-HELP-PAGE
- v12 does not publish which zone groups were read, so `plan_cold` is never Fine in such a house.
  Carry: R13-NZONE-FULL-MODEL
- A row that could go if one must: `valve`.
  Carry: dismissed: no point needed room

## Still open

- **Decision: owner.** Who may read the page. No ruling is on record in `dev/programme/RULINGS.md`; the note takes "every member reads, the administrator gets the report". It must be quoted before a fixer is dispatched.
  Carry: R13-HELP-PAGE

## Not done

- The shortage in the two-zone houses is planted in the tree, not brought about by a run over days.
- `brief_lint.mjs` reads JSON briefs only and could not check this note; its file names were checked against v12 by a script. The body lint was not run: there is no pull request.
- The note is about 2,000 words before its table, more than the contract's two pages.
- The routing guard refused some direct reads, so the old test file, the texts and the table script were edited by helper agents to a written order and checked here by running them. Helper agents used about 295,000 tokens; this seat's own count is not reported.
