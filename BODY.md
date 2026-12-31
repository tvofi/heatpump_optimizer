`tests/features.py` and `tests/features_plan.py` are the longest scripts of the `coverage` job that cannot be divided. `tools/ci/blocks.py` runs such a script as lanes: each section in one lane, together with the statements it needs. No CI job uses it yet; putting it to use in `coverage` is the next change. This one also carries three notes from the review of the `closures` split.

**How it works**

- `record` runs the script whole once and notes which statement changed what, the seconds, and every check line.
- `lane K/N` draws the lanes from those seconds, so a section that grows moves by itself at the next recording. A statement the head edited is linked to everything it can reach.
- `join` refuses unless the lanes are the whole script, once: a lane missing or doubled, a section without its end, a lost check line, a red lane, another text of the script.
- **A lane is also red when a statement reads another input than in the whole run**, even if every check passes. Two things are not compared: inputs that differ between two whole runs as well (the clock), and nine names listed in the program with the reason for each.

**What this shows about the two scripts**

- `tests/features_plan.py` can be cut.
- `tests/features.py` keeps all its checks in lanes, but `join` refuses it, rightly: three places work with what an unrelated earlier section left behind. They are listed under Forward-carry.

**The review's notes**

- `tests/closure.py`: the join's refusal of a folder that already holds recordings has a case.
- `tests.yml`: a dispatched run whose case is `skip` no longer stops at `HEAD: unbound variable`.
- `ci-autofix.md`: one sentence says what to do when a `closures-shard` job fails.

## Head

12b9456800e8289e0aa52a8afc2672ef95ec4d27

## Mutation proof

- `tools/ci/blocks.py`: 29 one-line mutants, one or more for each linking rule and each refusal. Its selftest is red on all 29.
- `tests/closure.py`: with the refusal removed, `closure.py selftest` is red on the new case only.
- `tests.yml`: the reviewer's program for the dispatched run is red before and green after.

## Null control

Whole runs against four lanes, on this branch joined with main:

| run | `tests/features_plan.py` | `tests/features.py` |
|---|---|---|
| check lines, whole and lanes | 690 and 690, none lost | 6597 and 6597, none lost |
| ten known faults planted: checks that turn red | 15 and 15, the same ones, at least one in each lane | 27 and 27, the same ones, at least one in each lane |
| lines covered | 4 files differ | 47267 and 47267, none differ |
| inputs that differ, before the named ones | one, a clock value | 15 names: 9 listed by hand, 3 clock values, 3 real leaks |

- The covered lines of both scripts together: 48954 whole, 48955 in lanes, none lost. Alone, `tests/features_plan.py` loses one line (a cache that is emptied at 64 entries, which only a long process reaches; `tests/features.py` covers it) and gains 134, mostly from a helper process whose data the whole run did not save.
- The lanes ran in other orders too, with the same checks.
- An earlier version of `tests/features_plan.py` (112 statements not in the recording) cut with today's recording: 702 checks whole and in lanes, none lost.
- A recording made in another hour than its twin leaves two clock values of `tests/features_plan.py` uncompared; its four lanes then pass `join` with no difference.
- Main without this change behaves the same in CI: no job calls the program but its selftest.

## Figures

- Four lanes hold 0.257 of `tests/features.py` each; for `tests/features_plan.py` the longest holds 0.304, one section that cannot be divided.
- Replayed for the next change (cut in `coverage` only), median time to the gate: 80.9 to 68.1 minutes on one sample of 30 runs (15.7 %, 95 % of resamples 0 to 23.5 %) and 55.6 to 50.6 on the reviewer's (9.0 %, 0 to 30.1 %). No run ends later. Runner minutes: 3.1 more and no change. A replay, not a CI run.
- Cutting the scripts in `closures` as well gains nothing.
- This change by itself saves no time.

## Red checks

`none`

## Forward-carry

- Use in the `coverage` job, and three leaks in `tests/features.py` to close first: the logger level set at line 1508, the heat-curve restore switched off at 44814 and 45562, and files stored under the shared entry name `test_entry`. Carry: R13-OWNER-CI-TIME

## Friction

`none`

## Approval

`.github/workflows/` and `dev/governance/rules/ci-autofix.md` (one sentence, with its generated copies) need the owner's approving review. Pending.

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`
