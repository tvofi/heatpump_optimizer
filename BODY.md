Close four blind spots of the class ratchet: extend the P1 enumerator, add enumerators for P7, N-unreleased-hold and N-registry-leak, and move N-unreleased-hold out of `void`. No file under `custom_components/` changes and no new `tests/*.py` script is added.

**The P1 record rises from main's 51 to 93.** No new defect was added. On the same tree main's enumerator finds 51 seams and this one finds the same 51 plus 42 that it could not see before: `overflow-float` 25, `overflow-ts` 6, `attr-plausibility` 6, `bool-int` 3, `json-envelope` 2. The rise needs an explicit approval before merge.

| class | record on main | record here | what is new |
|---|---|---|---|
| P1 | 51 | 93 | five more shapes; every `bool-number` check in a function is read, not only the first |
| P7 | none | 22 | `<`, `<=`, `>`, `>=` between same-zone datetimes in the autumn fold (27 comparisons checked) |
| N-unreleased-hold | void | 1 | `pump_mode.py:378 write_mode`; 9 write sites and 9 exits checked |
| N-registry-leak | none | 0 | 7 strong and 33 weak registries checked |

This branch contains #4874 at `0279b5fcaf6012156a0341496c060f871e64d582` and lands after it; until then its diff shows that pull request's files too. Every other class keeps the record of main with #4874. `tests/class_ratchet.py` prints each seam by name.

## Head

75d03fb2d93255f587cba23a7593ada0f9cc94ec

## Mutation proof

Taken at `19eec901f69757f315f20889150bfdb6e1d94db9`; `tools/audit/classes/p1_nonfinite_input.py` is byte-identical at this head.

`python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'tools/audit/classes/p1_nonfinite_input.py:170 LINE_REVERT' --cmd 'python3 tools/audit/classes/p1_nonfinite_input.py --controls'`

```
PROOF tools/audit/classes/p1_nonfinite_input.py:170 LINE_REVERT: killed by tools/audit/classes/p1_nonfinite_input.py, which the diff changed; green on the head and on an inert edit
```

At the merged tree, `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py --self-test P1 P7 N-unreleased-hold N-registry-leak` ran all 25 planted perturbations (12, 4, 6 and 3) with rc 0.

## Null control

The same run read 0 on every null control:

- `CONTROL P1 null --null: seams_flagged=0 (want 0)`
- `CONTROL P7 null --null: seams=0 (want 0)`
- `CONTROL N-unreleased-hold null --null: seams=0 (want 0)`
- `CONTROL N-registry-leak null --null: seams=0 (want 0)`

## Figures

Measured with main at `e24da1b7f0` and #4874 merged in. The self-test, the full `class_ratchet.py` run and `structure.py` ran at `4d9728d7cb`; the head differs from it only in the figures quoted in `dev/audit/config/bugclasses.json`. The other rows ran at the head.

- `python3 tests/class_ratchet.py` -> `RESULT classes=21 controls_run=18 void=1 failed=0`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 tests/class_ratchet.py P1 P7 N-unreleased-hold N-registry-leak` -> `RESULT classes=4 controls_run=4 void=1 failed=0`
- `python3 tools/audit/fold_ledger.py check` -> `fold_ledger: 0 violation(s)`
- `python3 tools/audit/seat/ref_privacy.py --check` -> `0 refused`
- `python3 tools/pr/ci_predict.py --base origin/main` -> `no closures, fast, governance or instrument red predicted against e24da1b7f0dc`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
