head=e6494df9f1ae41f006d10eac922fbf4f9bd0d47b

# Entity checks failing under the coverage tracer (interim)

Question: which four entity checks fail under the coverage tracer, and does the same script pass without it.

Status: Run 1 (plain) and run 2 (tracer, this commit) are complete. Run 3 (tracer, commit 2ac50c3b08) did not complete in either of two attempts; see its section.

## Runs

| run | command | result |
|---|---|---|
| 1 | `tests/entities.py` at e6494df9, plain, PYTHONPATH as tests/run.sh exports it | `ALL 3498 ENTITY CHECKS PASSED`, exit 0 |
| 2 | `tests/entities.py` at e6494df9, under the coverage_tree.sh environment (coveragerc, COVERAGE_PROCESS_START, PYTHONPATH with tests/hastub) | `4 of 3498 ENTITY CHECKS FAILED`, exit 1 |
| 3 | same as run 2 at 2ac50c3b08 | log has no summary and no exit line; it is not confirmed complete |

Run 1 was started first without PYTHONPATH and stopped at `ModuleNotFoundError: No module named 'homeassistant'`; it was rerun with PYTHONPATH="$PWD/tests:$PWD/tests/hastub", which is what tests/run.sh exports. Run 2 used the same PYTHONPATH.

## Checks that fail only under the tracer (run 2)

The four checks below are the ones the summary counts in run 2. They do not fail in run 1, which passes all 3498.

| # | check (name as printed, with detail) | runs failing | source line (tests/entities.py) |
|---|---|---|---|
| 1 | `the reach tracer reads a clean run's row: an executed line is reached, one no process executed is never, and a SIGKILLed child's line counts` — detail `rc=0 never={2: True, 6: True, 10: True} processes={'started': 1, 'recorded': 2} problems=[]` | run 2 only | 41916 |
| 2 | `and every way the row can be blind refuses the skip: a source read, a non-Python child (through subprocess or a bare os.posix_spawn), a Python child without the tracer's environment or its PYTHONPATH (started, never recorded), and a red run, which returns no row at all` — detail `(rc, has row, skipped) per arm: {'read': (0, True, True), 'git': (0, True, True), 'spawn': (0, True, True), 'strip': (0, True, True), 'path': (0, True, True), 'red': (1, False, False)}` | run 2 only | 41934 |
| 3 | `and a Popen child started through os.posix_spawn reads the same clean row` — detail `rc=0 problems=[] processes={'started': 1, 'recorded': 2}` | run 2 only | 41952 |
| 4 | `and a forked child's executed line counts, the row still clean` — detail `rc=0 problems=[] processes={'started': 2, 'recorded': 3}` | run 2 only | 41963 |

What the output shows, without interpretation:

- Check 1 expects `never == {2: False, 6: True, 10: False}` and `processes == {'started': 2, 'recorded': 2}`. Run 2 printed `never={2: True, 6: True, 10: True}` and `processes={'started': 1, 'recorded': 2}`. So under the tracer, lines 2 and 10 are reported as never reached, and the process count differs. Reason the tracer changes the answer: reason not shown.
- Check 2 expects `skipped` to be False for every arm. Run 2 printed `skipped` True for read, git, spawn, strip and path, and the red arm returned no row as expected. Reason the tracer changes the answer: reason not shown.
- Checks 3 and 4 print `problems=[]` and a clean `rc=0`; the failing part is the `never_reaches` clause, which the detail line does not break out. Reason not shown.

## Other FAIL-tagged lines (not counted by either total)

Runs 1 and 2 both print 71 lines tagged `FAIL` at the same line numbers with the same names (a3:roster, a3:orjson, a3:finite, a3:device_class_state_class, a3:no_constructor_defaults, a4:*, a5:*, a6:*, a8:*, a9:*, a10:*, a11:invalid, a12:migrates, a13:currency, hb:changed_save, hb:positive_control, pub:*). Run 1's total says all passed, so these lines are not counted in run 1. Whether they are deliberate red controls or real failures is not shown by the output; they are not in the four counted failures and are not claimed harmless here. The reader decides.

## Run 3

Run 3 was run twice (first attempt, then a rerun from a fresh worktree of 2ac50c3b08). Both logs stop at line 3575 with the last line an `ok` check, and neither has an `ENTITY CHECKS` summary or an `exit=` line. Run 2 does not stop there, so the stop is specific to this commit under this environment. Reason not shown; I did not check for the process or the cause.

Up to line 3575 the 71 FAIL-tagged lines match run 2's. The four counted tracer-only checks lie past line 3575 and were not reached in run 3, so whether they fail at 2ac50c3b08 is not established.

## Not done

- A complete run 3, so the 2ac50c3b08 comparison is open.
- A process or cause check for run 3's stop at line 3575.
