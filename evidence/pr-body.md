Main red: selftest-absorb.yml run 47301135812 at db1bf0b2 ended `SELFTEST-ABSORB PUSH-REFUSED git commit rc=1` (`LAND push-refused`). `selftest_scope.py absorb` reported `1 read(s) added to 1 step(s)` (`step post-merge-bookkeeping: probes tools/audit/seat`), but `write_table` compacts a probe whose ancestor directory the step lists (`dirs` holds `tools/audit`), so the table it wrote was byte-identical to the committed one and the standing commit had nothing to commit. Not a flake: the pass reproduces locally from the same eleven artifacts.

The fix makes `absorb_entries` count an addition only in the written form: the per-entry normalisation `write_table` applied inline is now `written_entry`, shared by `write_table` and by the diff, taken once per touched step after every source is unioned. Both consumers of `absorb_write` (the selftest-absorb `land`/`beat` pass and main's drift step `check --absorb-out`) now see no phantom read, so the pass reads CLEAN when the committed table already covers every measured read.

## Head

`0bc01ce527d0a08f502044b828988e0438cb55a9` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

6dbf0a78dae76a62dd7b9ec75d2156206aaa2457

## Mutation proof

Hand mutation (the line is a restructure, not a 1:1 revert): the added-reads comprehension diffing the raw union again, `for x in wrote[k]` replaced by `for x in entries[sid][k]` in `absorb_entries`. `python3 -I tools/ci/selftest_scope.py --self-test` then prints `FAIL absorb: a read the written table compacts away (...) is not added (the 47301135812 phantom)` and `FAIL absorb: a table that holds every read adds nothing (null control)`, `166 checks, 2 failed`; restored, `166 checks, 0 failed`.

## Null control

At the merge base db1bf0b2f51f3321200f430551e20f8193f6d1df (db1bf0b2), the new check fails (`166 checks, 1 failed`, the phantom check), and the real-artifact harness below prints `1 read(s) added` and writes a table `cmp`-identical to the committed one. At the head the same harness prints `0 read(s) added` and writes nothing.

## Figures

- base: `python3 -I tools/ci/selftest_scope.py absorb --from <11 artifacts of runs 47269493861..47102857464> --out base.json` in a db1bf0b2 clone: `1 read(s) added to 1 step(s)`, `0 refusal(s) remain`; `cmp base.json tools/ci/selftest_closures.json` identical; 12.7 s wall.
- head: the same command at the head: `0 read(s) added to 0 step(s)`, `0 refusal(s) remain`, no file written; 23.2 s wall (the diff now normalises each touched step twice).
- `python3 -I tools/audit/seat/selftest_absorb.py beat --repo-dir . --at db1bf0b2f51f3321200f430551e20f8193f6d1df --run <the same eleven>` at the base: `SELFTEST-ABSORB OWED 1 read(s), 1 step(s)`, rc 1.
- `python3 tests/closure.py select --diff db1bf0b2f51f3321200f430551e20f8193f6d1df`: `MODE: FULL` (`tools/ci/selftest_scope.py` is a gate file); left to CI.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

selftest-absorb on main (run 47301135812): the cheaper detector is the `selftest_scope.py --self-test` case this diff adds, run in `instrument-self-tests`; no absorb self-test case paired an addition with a compacting `dirs` entry before.

## Forward-carry

none

## Friction

none

