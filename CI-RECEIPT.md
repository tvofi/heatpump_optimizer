PR: #batch-u-r3
Head: 2abde70f2c5017ade494749929a86b136db18d6d
Status: FAIL
Checks: selftest_wiring,install_replay,structure,closure_no_copies,comment_ratchet,ci_predict,entities
Main: b1664ef07e3fa44f15db86339a46a1a063e71bfd

## Stand-In CI Receipt (Batch U r3)

- Head: `2abde70f2c5017ade494749929a86b136db18d6d`
- Base: `b1664ef07e3fa44f15db86339a46a1a063e71bfd` (`origin/main`, merge-base `b1664ef07e3fa44f15db86339a46a1a063e71bfd`)
- Verdict: `FAIL` (6 checks passed; `tests/entities.py` failed 1 of 3487 checks)

## Check Results

| Check | Command | Exit Code | Verbatim Tally | Log |
|---|---|---|---|---|
| `selftest_wiring` (`--check`) | `python3 -I tools/audit/seat/selftest_wiring.py --check` | `0` | `185 self-testing, 185 wired, 0 unwired`; `5 control(s) that need a run line, 0 without one`; `0 index gap(s)` | `logs/selftest_wiring.log` |
| `install_replay` (`--self-test`) | `python3 tools/replay/install_replay.py --self-test` | `0` | `ALL 20 install replay checks PASSED` | `logs/install_replay.log` |
| `structure` | `PYTHONPATH=tests/hastub python3 tests/structure.py` | `0` | `30 ok` lines; `STRUCTURE RATCHET PASSED` | `logs/structure.log` |
| `closure_no_copies` | `python3 tests/closure.py no-copies` | `0` | `closure: no test file defines a symbol production also defines` | `logs/closure_no_copies.log` |
| `comment_ratchet` | `python3 tests/comment_ratchet.py --base b1664ef07e3` | `0` | `RESULT base=b1664ef07e3f files=262 long_units_base=1911 long_units_head=1910`; `comment_ratchet: OK` | `logs/comment_ratchet.log` |
| `ci_predict` | `python3 tools/pr/ci_predict.py --base b1664ef07e3` | `0` | `CI PREDICT: no closures, fast, governance or instrument red predicted against b1664ef07e3f (a data-file read is not seen)` | `logs/ci_predict.log` |
| `entities` | `PYTHONPATH=tests/hastub python3 tests/entities.py` | `1` | `1 of 3487 ENTITY CHECKS FAILED` (`FAIL every grader's copy of the barrier is the original, character for character  [original found: True; copies that differ or are missing: ['tests/coverage_ratchet.py']]`) | `logs/entities.log` |

## Failure Detail

- `tests/entities.py` failed at `every grader's copy of the barrier is the original, character for character` because `tests/coverage_ratchet.py` modified `cap_problem`'s docstring in `2abde70f2c5017ade494749929a86b136db18d6d` vs `b1664ef07e3`.
