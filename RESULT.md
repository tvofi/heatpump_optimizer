INCOMPLETE
# Result, job b-text-tests-1: R12-TEXT-comments-tests, first third

Read at main 33fe6194ce6a. [M] I checked it against the code there. [F] it rests on the finder's reason at its baseline. [U] a round-12 reason not re-checked. Nothing has been run: no test, no ratchet, no probe.

## Findings, by weight

1. [F] Whoever stamps a release. tests/delivery_status.py --check --require-rows prints EMPTY and exits 0 when git cannot resolve --head or --since. It should exit 2. Cause: gather() ignores git's exit status. r13 D5-s8-01.
2. [F] Whoever trusts tests/guard_pins.py. Seven pins cannot fail: a getattr or hasattr guard skips them when the function is gone, and one is a bare True. r13 D5-s10-02.
3. [M for the pattern] Whoever reads the coverage ratchet. PRAGMA in tests/coverage_ratchet.py demands a colon; coverage also accepts "# pragma no cover". Such a line leaves the measure uncounted, and the comment calls the pattern coverage's own. r13 D5-s8-03.
4. [F] tests/cycle_lane.py counts 0 of 34 descent starts, because it looks for the wrong caller. r13 D5-s8-02.
5. [F] tests/features_model.py has a check after a return; it never runs. r13 D5-s10-01.
6. [F] tests/features.py has two refill-coil checks that compare one call with itself. r13 D5-s7-02.
7. [M] The group has two lists: 84 round-12 findings in the live roster, 80 round-13 findings in the plan. Some id strings are in both. A builder who reads only the roster misses half.
8. [M] Comments in the eight files no branch touches: the patch corrects them, the code is unchanged (syntax tree compared). Two of them call 2025.2.0 the declared floor; hacs.json says 2025.6.0.
9. Some 300 units of comment text are false or stale, most of them line numbers that have moved. PREP.md gives the sentences I have.

## Followed and found right

- r12 D5-k1-36 (gate_lock.py) and r12 D5-k3-138 (stub config_entries.py) are already corrected at main.
- Eight files of the share are touched by no branch in flight: the patch can go in without waiting. All others wait; PREP.md has the table.

## Unread

- The sentences for features.py, features_inputs.py, most of features_model.py and 82 units of guard_pins.py.
- Whether the branches in flight already change the comments listed.
- Whether another group owns the code faults 1 to 6.

Left: env_drift items 5, 13 and 14 and one gate_lock comment; the fixes for the code faults; the unread sentences; the requirements-CI carry.
