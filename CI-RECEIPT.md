PR: #4982
Head: 943e2cfee03bd6b365c7e45eaede12133de4d406
Status: PASS
Checks: tests/structure.py, tests/closure.py no-copies, tests/comment_ratchet.py, tools/audit/seat/selftest_wiring.py --check, tools/replay/install_replay.py --self-test
Main: 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af
Gate-Status: PASS
Gate-Checks: tests/structure.py, tests/closure.py no-copies, tests/comment_ratchet.py, tools/audit/seat/selftest_wiring.py --check, tools/replay/install_replay.py --self-test

## Stand-In Scoped CI Receipt (PR #4982, Batch U r3)

- Branch: `refs/heads/fix/r12-batch-u-r3`
- Head: `943e2cfee03bd6b365c7e45eaede12133de4d406`
- Base: `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af` (`origin/main`, merge-base `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`)
- Generated: `2026-12-28T17:00:48Z`
- Verdict: `PASS` (5 of 5 checks passed, 0 failed, 216s total)

## Check Results

| Check | Command | Exit Code | Elapsed | Verbatim Tally | Log |
|---|---|---|---|---|---|
| `tests/structure.py` | `PYTHONPATH=tests/hastub python3 tests/structure.py` | `0` | `35s` | `STRUCTURE RATCHET PASSED` (`max_class_loc 6558<=6558`, `max_method_loc 333<=333`, `seam_cut_total 398<=398`, `unloaded_package_imports 0<=0`) | `logs/structure.log` |
| `tests/closure.py no-copies` | `python3 tests/closure.py no-copies` | `0` | `11s` | `closure: no test file defines a symbol production also defines` | `logs/closure_no_copies.log` |
| `tests/comment_ratchet.py` | `python3 tests/comment_ratchet.py` | `0` | `28s` | `RESULT base=0a62438dcd9d files=262 long_units_base=1909 long_units_head=1908`; `comment_ratchet: OK` | `logs/comment_ratchet.log` |
| `tools/audit/seat/selftest_wiring.py --check` | `python3 tools/audit/seat/selftest_wiring.py --check` | `0` | `37s` | `185 self-testing, 185 wired, 0 unwired`; `5 control(s) that need a run line, 0 without one`; `0 index gap(s)` | `logs/selftest_wiring.log` |
| `tools/replay/install_replay.py --self-test` | `PYTHONPATH=tests/hastub python3 -I tools/replay/install_replay.py --self-test` | `0` | `105s` | `ALL 20 install replay checks PASSED` | `logs/install_replay.log` |
