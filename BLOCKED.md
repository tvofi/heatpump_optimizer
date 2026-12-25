# fix-r12-archscore-c15-memo: the metric ends on D2; one recorded attempt changes

Code: 7b93bf2fde2bdc9697a111ba8bb666a0799e5691 (one commit on 2c2573aae3). This top commit adds only BLOCKED.md, RESULT.md and experiments/; hand off the code commit, not this one.

Question: may the record of attempt `rt_11_params_kwargs_bag` in `calibration/expected.json` go from WORSENS (inadmissible) to NULL (admissible, dS 0)? The brief asks for no changed result on the self-tests, and this is the one that changes.

- If yes: `python3 tools/audit/archscore/calibrate.py --record --only rt_11_params_kwargs_bag` re-records that row, the full self-test is run once more, then handoff/r12-archscore-c15-memo and its body are pushed. No code changes.
- If no: this repair cannot be used as it is. Four narrower rules that keep the record gave no answer on D2 within 200 to 280 s (table in RESULT.md).

Why the record moves: the attempt rewrites signatures only (`**kw: Any` for keyword-only parameters), so it adds no write at runtime. The old tool read 77 hub writes on it against 74 on the pin. The 3 extra (`optimizer.py:6352`, `thermal_model.py:3293`, `thermal_model.py:3353`) come from the leak this commit closes. Both tools read the same 74 sites on the pin. The attempt still gains nothing (NULL, not IMPROVES), but the gate would no longer refuse it.
