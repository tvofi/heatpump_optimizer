Question: tests/guard_pins.py is red at the PR head 4c14696d (KeyError 'Buffer tank: 35 L'), so mutation_table.py --pin-killed refuses (INCONCLUSIVE) before pinning sysid.py:2173/:2174. The brief forbids any code/test change; who repairs the guard_pins red (the PR's fixer, or this seat with a widened brief)?

Seat: fixer-r11-owner-flow-meter-heat-p2-4200-pins, head 4c14696d9de6cc95c48ad99faabc8708f60c1a51, no commit made.

Refusing command (worktree at 4c14696d, toolchain check OK):
  python3 tests/mutation_table.py --pin-killed --base origin/main
Last lines:
  PIN KILLED -- 2 new unpinned site(s) against 025e1231ea06937cd3ccfc1f6f82264e136f9465 to drive
  baseline tests/guard_pins.py: rc=1 failed=1 11s
  MUTATION TABLE INCONCLUSIVE
    - the baseline is already red in tests/guard_pins.py, so no mutant's verdict means anything. Fix the suite first.
        tests/guard_pins.py: KeyError: 'Buffer tank: 35 L'

Direct reproduction at the head:
  PYTHONPATH=tests/hastub python3 tests/guard_pins.py
    File "tests/guard_pins.py", line 6459, in _topology_pins
      and "Mixing valve" in one_sec["Buffer tank: 35 L"],
  KeyError: 'Buffer tank: 35 L'
  (_topology_pins, check "a throttling valve is named with its mode and its slots": the PR's render_text_summary no longer emits a section headed "Buffer tank: 35 L" for the one-zone fixture.)

Null control: the same command at origin/main 12c3eaaad8 prints "ALL 576 GUARD PIN CHECKS PASSED".
CI agrees: check-run "tests / fast (3.14, 4/4)" (job 148910400054) at 4c14696d logs "FAILED python3 tests/guard_pins.py (9s)". So the red is in the PR's code, not this environment, and has to be fixed before the two pins can be measured.
