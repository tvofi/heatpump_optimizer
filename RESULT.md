Design ready: 8c7c8e0912835851806e6505d922fbb642552a33

Note: design.md on refs/heads/design/r13-seam-objective, fast-forward from 6f20c0ac05, 10105 bytes (was 10124). Answers refs/heads/probe/pre-t-review-design-r13-seam-objective. Commits 1, 3 and 4 are built as drawn.

1. Commit 2 is the review's line, `np.minimum(comfort_targets, DEFAULT_COMFORT_TEMP_DAY)`; `_band_targets` is gone from note and prototype. The two-sided form is worse at 19.5 and away, better only at 20. Carry: dismissed: done in this head
2. Run on SOLVE-RECORD's newest head 393ba9020c with that one line, 10 houses x cold and moderate day (runs/): the same plans to the bit in 20 of 20 cells each at 20, 21, a weekend day of 19.5, a holiday at 18, away with a return and without. Carry: dismissed: confirms the note
3. Against 21 °C: 22 °C 15 of 20 cells warmer, +0.26 K, +2.7 % (now 0.00 K); 23 °C 15 of 20, +0.52 K, +7.4 % (now -0.01 K). None cooler. Carry: R13-WHAT-IF-DAY-WARMTH
4. Its price, stated in the note: below 21 today's fault stays, 8 of 68 cells at 20 °C are 0.06 to 0.14 K warmer than at 21. Carry: #4451
5. Failing tests named: 22 and 23 by day on the steep cold day. Away without a return, a weekend day of 19.5, and 20 and 21 are nulls: under this form they are green before and after, so they guard and do not fail first. Carry: R13-SEAM-OBJECTIVE
6. Commit 4's text corrected: cold day 9 of 34 kinds further off, spring overstates (+2.16, was +1.77), derate 0.3 worst 8.9 SEK. Recomputed from both seats' stored rows; they agree. Carry: dismissed: done in this head
7. Commit 3's second reader is `_settlement_schedule`'s `stored_at`, test "settlement row" in tests/features_model.py. Run on today's code: a tank that is no store books 0.20 to 2.90 kWh for 5 K there; after commit 3 it books 0. Carry: R13-SEAM-OBJECTIVE
8. What SOLVE-RECORD gives up: nothing of it belongs in these commits, they touch no descent; its cure takes 1.9 to 2.2 times v12.0.0's work, and smoothed peaks cost 4.6 SEK more a lived day here. Carry: #5088
9. Its 8 to 12 % more solver rows. Carry: R13-SEAM-SPEED
10. Its one two-zone house 0.42 K h colder: no kind is colder in the mean. Carry: dismissed: one house and no rule to build from
11. The old note named a file tests/work_budgets.json, which is on neither main nor 393ba9020c; replaced by the work count in lived.py's rows. Carry: dismissed: done in this head

Not run: 23 °C on the 68 cells; commits 1, 3 and 4 on 393ba9020c (their rows are from 7638c5c400); the prototype as a whole there; tests/structure.py, tools/audit/archscore/. Carry: R13-SEAM-OBJECTIVE
