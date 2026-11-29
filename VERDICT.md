Fix review: merge e06c0943cb8228d2f3fae82589404653e5839a1a

bus-nonce: 1b00afd9613a1623e87f32d189defc15

## Summary

Round 1, full scope. This is a root-cause record: one new detector under dev/audit/rca/, its evidence files and one delivery row. It changes no file under custom_components/, tests/, tools/, .github/ or the policy set. The detector's self-test, the six mutants the body names, the 11-dispatch replay, the 20-head null control and the repaired-head read all reproduce at this head. CI is GREEN and the head merges cleanly with origin/main.

## Evidence

- Head reviewed: e06c0943cb8228d2f3fae82589404653e5839a1a, from a detached worktree (ev/HEAD.txt). It matches the body's `## Head` line. The role diff against origin/main under dev/governance/roles/ is empty, so the contract is current.
- RESULT merge-tree: `git merge-tree --write-tree origin/main e06c0943` exits 0 (tree f577ef52e0), so there is no conflict.
- RESULT CI: `merge_train.py classify e06c0943... --pr 3959` prints `GREEN e06c0943cb8228d2f3fae82589404653e5839a1a pending: none red: none` (ev/classify.txt). The packet's one red, `tests / nightly-status`, is not in the `owed-reds` set (ev/owed_reds.txt), so no `## Red checks` answer is owed.
- RESULT self-test: `inherited_red.py --self-test` prints 13 ok and `inherited_red self-test: OK` (ev/selftest_head.txt).
- RESULT mutation proof: all six named mutants are killed with rc 1 (ev/mutants.txt):
  - `reproduced` returning True: 2 checks fail.
  - The scope miss ignored: 1 fails.
  - Main reads ignoring `--at`, as `family_states` with `late=False`, or as `reproduced` reading with at=None: 1 fails.
  - In-flight head units not counted: 5 fail.
  - `family` keeping the matrix suffix: 4 fail.
  - An unreadable base skipped: 1 fails.
  - My extra mutants `>=1`, WALK=1, tip read as a constant and `main_at` ignoring time are also killed. Three extra mutants survive; see Findings.
- RESULT replay (finder's harness = the record's `replay.sh`, live reads at the dispatch times): `blocked.in` gives output byte-identical to the committed `blocked.out`. That is INHERITED on 7 of 9 inherited dispatches, CLEAR on #3940's own red and on #3946 (ev/blocked.rerun.out).
- RESULT null control: `null20.in` gives output byte-identical to the committed `null20.out`, 20 of 20 CLEAR (ev/null20.rerun.out).
- RESULT repaired head: a86080e7 reads CLEAR at 02:10:04Z and at 02:45:00Z (ev/repaired_head.txt).
- RESULT figures I re-derived (ev/figures.txt):
  - mean turn 33.34 min;
  - each of the 7 dispatch-to-verdict minutes from the table's times;
  - cycle 1.131 d (13 tags v10.0.0..v10.1.8, 12 intervals);
  - 7.91 turns per cycle, about 263 min per cycle;
  - lower bound 0.171 per cycle, 5.68 min;
  - 47 x 6.4 s = 5.01 min;
  - episode 295 min = 4 h 55 m.
- Not re-derived: the 3.8 s and 6.4 s overlay timings. These are machine-specific, and I did not time them.
- Not re-derived: the "without scope read 6 of 20" and "without reproduction 2 of 20" narrowings. These are live replays of mutated variants, and I did not re-run them. The self-test's #3952 and dbdc71fa-shape checks kill the corresponding mutants.
- RESULT VERSION, manifest version, RELEASE_NOTES.md heading, both claim files and every `*_budgets.json`: untouched in the three-dot diff. No golden fixture moved, so env_drift has nothing to compare.
- Steps 6, 14 and 16: not applicable. There is no production or actuator diff, and no metric, budget, closure or ledger moves. The detector's class reach is the record's section 5; I judged it as a record, not as a fix.
- carry_audit at the head, from the packet: `CARRY-AUDIT: 0 finding item(s)`. Body Forward-carry: none. The proposal goes to round-end triage, as the record states.

## Findings

- Three mutants of the detector survive its self-test (ev/mutants.txt):
  - `base_state` reading main with at=None. This is masked by the at-filter in `reproduced`.
  - `judge` not filtering the head's runs by `--at`.
  - `reproduced` not filtering its window by `--at`.
  None of the three is among the six the record claims, and the claim is true as stated. Each is an `--at` replay-honesty guard with no self-test check of its own. Carry: dismissed: the detector is this record's evidence, not a landed instrument; landing it under P-R11-CIRED-INHERITED at round-end triage owes its own mutation proof, where these three are the first mutants to pin.
- Census rule 1 (`inh_census.py`) is not stable over time. It keys each (pr, head) to the newest blocked subject on `--all` (setdefault over newest-first log). Re-run now, it prints `1048; attributed to main: 26`, not the committed `1046; 28` (ev/inh_census.rerun.out). The cause: #3949 78d4d9d0 and #3950 02f40172 took later blocks at 02:36Z (`test-gap`, `mutation-vacuous`) that hide their earlier inherited `ci-red` subjects (ev/census_3949_3950_subjects.txt). Carry: dismissed: the record already states rule 1 as a lower bound, and both lost pairs are counted from section 1's directly read table, so no figure the cost test uses depends on it.

## Notes

- Note: figure: the record's section 7 says arm 2 weighs seconds against "2 refused turns (30.7 min)". 30.7 is 15.0 + 15.7, the two arm-2 `ci-red` blocks at 01:10Z. The two refused merges sum to 36.8 + 35.2 = 72.0 min. The verdict (build) is unchanged either way.
