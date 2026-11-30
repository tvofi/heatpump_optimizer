## Body delta for #3907 (repair of verdict/3907, blocked tests-lost)

Head: ad641aa4883457aa7ea18de700d295ccee9e1633 (handoff/r11-repair-3907c, parent 38a556747c).

- Restored to `tests/features_plan.py`, after main's #3805 span (kept verbatim): the commit-stage block as at 030f36576b
  (`_hdr_dsp_solve`, `_hdr_st_commit_calls`) with its two checks, "a solve that prices a stop commits both descents
  and ships the lower" and "and the choice is live". The hand merge 0318aa8141 had dropped them.
- `tests/features.py` held no copy at 030f36576b: 8c774127a2 had already moved the block to `tests/features_plan.py`.
  The merge changed 11 unrelated lines there, so `features.py` needs no restoration.
- Mutation proof: `_commit_runs` changed to ship the first descent's committed plan (`[*(...)][0][1:]` in place of
  `min(..., key=lambda c: c[0])[1:]`). features_plan.py: baseline 98/98 ok; mutant `1 of 98 FEATURE CHECKS (PLAN SEAM) FAILED`.
  The first check fails with scores `[[24.471349, 24.46469], [24.311061, 24.311061], [29.70709, 29.755027], [29.123383, 29.123377]]`.
  Optimizer restored afterwards.
- Budgets: features.py is untouched, so the freeze stays at `lines` 105802 (main 105871, a down move).
  structure.py: RATCHET PASSED and structure_budgets.json is unchanged by this repair. The PR still lowers
  class_excess_loc from 17091 to 17086 and in_function_copies from 11 to 10. No raise.
