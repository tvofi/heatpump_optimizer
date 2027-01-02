partial — G13 Point 6 (`record_row.py` `GROUP_TAIL` -> `roster_lib.GROUP_NAME`)
Not done: `tests/entities.py` exited rc=1 (7 of 3532 failed, all outside `record_row.py`: 5 `STATS ROUNDS` / verdict-table checks, 2 coverage-lane checks); both `record_row.py` checks in it passed.
Base: `8f3e2766fc2307bee9cf8b0bd7a1b2dcde7e3348`
Commit: `18535ab8eedb8139f9af212533749773df6b7193` on `refs/heads/handoff-wip/r13-records-one-reader-p6`
Change: `tools/audit/seat/record_row.py` (`GROUP_TAIL = re.compile(rf" \({roster_lib.GROUP_NAME}\)\.")`; no second grammar).
Before (`python3 -I tools/audit/seat/record_row.py --self-test`): rc=1 (`logs/selftest-before.log`) — failed only `automerge: a roster-suffixed row with lower-case letters passes`.
After (`python3 -I tools/audit/seat/record_row.py --self-test`): rc=0 (`logs/selftest-after.log`) — `R13-LOOPS-end` accepted; null controls (`see notes`, edited title) refused; all old rows pass.
`python3 -I tests/structure.py`: rc=0 (`logs/structure.log`) — `STRUCTURE RATCHET PASSED`.
`PYTHONPATH="$PWD/tests:$PWD/tests/hastub" python3 tests/entities.py`: rc=1 (`logs/entities.log`) — 7 of 3532 failed (outside `record_row.py`).
`python3 -I tests/doc_claims.py`: rc=0 (`logs/doc_claims.log`) — `ALL 493 checks PASSED`.
`python3 -I tools/audit/seat/selftest_wiring.py --check`: rc=0 (`logs/selftest_wiring.log`).
`python3 -I tools/audit/seat/tmp_paths.py --check`: rc=0 (`logs/tmp_paths.log`).
Note: local filesystem paths in `logs/doc_claims.log` and `logs/entities.log` were redacted to `<WT>`, `<PY>`, `<HPO_STATE>`, `<TMP>`.
