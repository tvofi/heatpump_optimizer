Fix review: merge 79812ef908502e624bc8e22b814004ea48f789af

bus-nonce: f542e13be0895fcabc0aed267ae2d34c

## Summary

Later round over 604a0cbefcc15928767ba5f3551fb7c403de5615, whose verdict blocked on a `tests/guard_pins.py` merge conflict and ran no other step. The delta (3860049175, 79812ef908) is two merges of origin/main. The PR's own three-dot diff is unchanged apart from the conflict resolution: `main()` now runs main's `_lgm_pins()` loop and then this PR's `_topology_pins()` loop. That block is resolved. Because the earlier round reviewed nothing, I reviewed the PR's whole tests-only diff at this head. The diff changes no `custom_components/` line, so nothing widens the scope.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main 79812ef908` rc=0, tree 969f971486 (ev/merge-tree.txt).
- RESULT classify: `GREEN 79812ef908502e624bc8e22b814004ea48f789af pending: none red: none` (ev/classify.txt). The packet's digest shows `tests / nightly-status` failing. It is not in the `owed-reds` set (ev/owed-reds.txt), so it is owed no answer.
- RESULT guard_pins at head: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` rc=0, `ALL 465 GUARD PIN CHECKS PASSED`, and all 7 `R11-MUTPIN-topology` checks are `ok` (ev/guard_pins_head.txt).
- RESULT mutation proof: I applied each of the 9 pinned mutants by hand to topology.py at this head's lines (766, 769, 812, 833, 873, and 915 three times: GUARD_OFF plus a CMP_BOUND on each operand; then 1037). Each one took guard_pins from rc 0 to rc 1, and the FAIL lines are the checks the body names for that mutant: 766 fails the place and two-zone checks, 833 fails the valve and setpoint checks, and every other mutant fails its own single check (ev/mutants1.txt, ev/mutants2.txt). The tree was restored and clean after each run.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT figures re-derived at head: `mutation_table.py --list` finds 0 UNPINNED topology.py sites under every operator. `grep -c` finds 0 topology.py rows in `tests/mutation_survivors.json`. `STRUCTURE RATCHET PASSED`. `MODE: SCOPED -- 3 script(s) run, 37 scoped out` (doc_claims, entities, guard_pins). `FEATURES FREEZE: HOLDS (0 refusal(s))` (ev/figures.txt). The base-side counts (20 sites, 2 rows) were not re-run; the base's alive state is covered by `tests / mutation` being green and by the ledger diff.
- RESULT equivalence triages read against the code: in `_window_peak` (topology.py:883/888), an empty series with the first guard off reaches `tariff.metering_windows`, which returns the size-0 input at tariff.py:605. The second guard then returns the same 0.0. A non-empty input never yields an empty array: tariff.py:608-624 return the input itself, the pieces, or `[mean]`. Both `equivalent` records hold.
- RESULT D12: the diff changes no `custom_components/` or `www/` line, and the body's matrix names the axes the pinned lines read (zones 1/2, valve manual/none, house-meter absent with a priced gap, Pulse candidate with and without an id). No reachable row is unenumerated.
- Note: paperwork: the `_topology_pins()` comments in `tests/guard_pins.py` cite the reviewed head's topology.py line numbers (726 … 997). After main's +40 shift these are 766 … 1037. The body explains the shift, and anchors are by hash, so no check depends on these numbers.
