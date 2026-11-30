Fix review: merge 34d18b80a1f704bb2b38a54b728b900be7cf581a

bus-nonce: 1ccc4d2b28bfcfbf8e7965554723e6d6
pending-ci: gate

## Scope

Round 2. Round 1 blocked c6143b080de1 as `mutation-vacuous` (M6, `fresh()` ordering by this run's own names, survived 137/137). This round reviews the delta `git diff c6143b080de1 34d18b80a1f7`: one hunk in `tools/ci/gate.py`'s `self_test`, adding two checks (the #3975 late-red/early-green pair and its null). No production line moved since round 1. The head merges the code head e6180cd0f6. I also re-ran the full mutant set at this head.

## Evidence

- RESULT head self-test: `gate self-test: 139 checks, 0 failed` (ev/selftest-head.txt).
- RESULT prior finding resolved. M6 (`names = owes(r, unit)` -> `owes(me, unit)` in `fresh()`) is now KILLED: `139 checks, 1 failed`, on "#3975: the run whose red fast shard started last is the review gate's source: red, never green", `got []` (ev/mutants-own.txt). The check discriminates on start order and not on id: the red run is id 91, below the green run's 92, so id order alone would pick the green run.
- RESULT body mutants M1 to M5, re-run by my own driver (ev/mutant-driver.py, ev/mutants-own.txt): all KILLED, failing at least the checks the body names. M1 fails 4, M2 2, M3 6, M4 4 and M5 4.
- RESULT `python3 dev/audit/harnesses/r10_ci_gate_core.py mutants` at the head: `RESULT mutants=22 survivors=0`, M27 KILLED (ev/r10-mutants-head.txt).
- RESULT neighbour self-tests at the head: prelude 168/0, shards 28/0, sweep 147/0 (ev/neighbour-selftests.txt). These match the body.
- Null control: round 1 measured base code under the head's tests at `137 checks, 2 failed`, with the live message. The delta does not change production code, so that result carries.
- Class: every reader of the owed fast names in `gate()` goes through `owes()`: `fresh()`, the source pick and the verdict loop. `standing()` (gate.py:351) already read `shards.owed_fast`. No other reader exists in `gate()`.
- Not re-derived: the live replay of review run 46327988009, and the `r10_ci_gate_core.py replay` IDENTICAL claim. Neither was re-run, in either round.
- Merge: `git merge-tree --write-tree origin/main 34d18b80a1f7` exits 0 (tree 19f246248176). origin/main is at da9dee363d, the merge base.
- Role drift: the `dev/governance/roles/` diff from the merge base to origin/main is empty.
- VERSION, the manifest version, RELEASE_NOTES.md and tests/golden/ are untouched. The three-dot diff has 3 files: gate.py, r10_ci_gate_core.py and delivery/3975.md.
- Finder's harness: the packet names none. The finder evidence for this hotfix is the live #3974 runs the body cites.
- Red checks: `tests / nightly-status` reads failure. It is not in the owed-reds set (ev/owed-reds.txt), so no answer is owed. The body answers it anyway, as inherited from main's Nightly.
- CI: `merge_train.py classify 34d18b80a1f7 --pr 3975` printed `WAIT 34d18b80a1f704bb2b38a54b728b900be7cf581a pending: gate red: none` on every poll, from 01:08 to 01:37 UTC (ev/classify-log.txt). Waiting stopped at about 30 minutes, so this verdict carries `pending-ci: gate`. The packet's `introduced-red` refusal was `governance / instrument-self-tests` in_progress at render; it was still in progress at the last check-run read.
- Red at the head: `tests / fast (3.14, 2/4)` failed (job 141566378570) with `1 of 2821 ENTITY CHECKS FAILED`. The one check is "RUN_PART=fast skips the arch pair by name and RUN_PART=arch runs only it; dropping the fast skip is refused (U5, null control)" (ev/head-fast-2of4.txt, log tail in ev/fast-2of4-head.tail.log). main's own push run 46314014720 at da9dee363d, the merge base, fails the same single check in its `tests / fast (3.14, 2/4)` job 141506904252 (ev/main-fast-2of4.txt). The red is inherited from main, as the body's `## Red checks` states, and this diff touches neither tests/entities.py nor the RUN_PART runner. classify reads `red: none`.
- Head reviewed: 34d18b80a1f704bb2b38a54b728b900be7cf581a (ev/HEAD.txt). It matches the body's `## Head`.
