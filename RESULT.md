# ciproxy-4921-2d615465-arch-score-live: result

head=2d61546575832f24fb19e2de2c0628cff9830853
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee (merged locally, already up to date; not pushed)
command: PYTHONPATH=tests/hastub python3 tests/arch_score.py (one run, detached, no rerun)
rc=0
seconds=2007

FAIL lines: none. The lines containing the word FAIL in the log are passing checks whose names mention it (ok lines), shown here as recorded:
    | ok   the gate turns that refusal into a named FAIL and rc 1, not a traceback
    | ok   arch-score.yml: a head edit to tests/structure.py is not what the gate loads (the #2068 plant)
    | ok   the #2068 plant's base worktree lands in its own RUNNER_TEMP, not the caller's
    | ok   and a base with no gate.py is the adoption: the head's copy runs once (null control)

Live calibration target line: NOT FOUND in the log. The brief asks for the target line verbatim (recorded 22.2). The string "22.2" does not occur anywhere in the log. The four "=== architecture score calibration (R9-EG-A1) ===" headers that appear (at lines 2, 331-335, 609-613 of the log) are each followed by blank lines or ok lines only, and no target value is printed.

Log summary: the run ends with "ALL 602 ARCHITECTURE SCORE CHECKS PASSED", exit 0.

Log: arch_score.log in this ref (host paths replaced).

VERDICT: FAIL (calibration target line absent from the log; expected the recorded target 22.2. The run exited 0 with all 602 checks passing, so the missing line needs an owner look at why the calibration printed no target.)
