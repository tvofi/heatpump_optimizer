Main is red: `tests/entities.py`'s freeze check reads `tests/features.py` at 106245 lines against the 106244 `tests/features_frozen_budgets.json` records. This pays the line; no budget moves.

Cause, from `git show <c>:tests/features.py | wc -l` and the manifest's `lines` at each commit: #4221's merge faedc1c7 joined main at 00464f7d (106244 lines, cap 106244) with #4221's head (106372, cap 106372), merge base 187d6b2c (106371, cap 106372). #4221's loader-check rewrites netted +1 line inside its base's one line of headroom; main's own deletions had meanwhile re-recorded the cap at 106244, and the merge kept main's manifest and the branch's +1. The span merge 51e847f8 is not the cause: it records 106244 lines at a tree of 106244 lines. The manifest is right; the file grew.

Fix (brief option a, paid in the hunk that grew): the #1518 comment #4221 rewrote above the leaf-quarantine check goes from four lines to three by dropping a clause that "quarantined alone" already states and its group tag, which `git blame` carries. Every fact the comment states stays. Alternatives: moving one of #4221's checks to `tests/finite_boundary.py` (its seam script) moves the check, its fixtures and the `_t3_` drivers for one line of payment; raising `lines` is refused by the brief absent a payment, and one exists.

## Head

4992abf0bd88fbca2ae6eed106837e90aa3330a5 (on origin/main fdb191b008458b883db67c305ad4d21565e58e38).

## Mutation proof

n/a: the diff changes a comment in `tests/features.py` and no production line; `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: nothing to pin`. The revert is the proof: at fdb191b0, which carries the old four-line comment, `dev/audit/harnesses/features_freeze.py`'s `tree_refusals` prints `lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records`, and at the head it prints `[]`.

## Null control

At fdb191b0 (origin/main), `PYTHONPATH=tests/hastub python3 tests/entities.py` fails the check "tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home"; at the head it passes. Both runs' rc are under Figures.

## Figures

- `wc -l tests/features.py`: 106245 at fdb191b0, 106244 at the head; manifest `lines` 106244 at both.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: rc 1, `4 of 3073 ENTITY CHECKS FAILED` at fdb191b0 (the freeze check and three null controls that drive the live text: "null control (seam home)", "null control (copy)", "null control (copy, aliases)"); rc 0 at the head, `ALL 3073 ENTITY CHECKS PASSED`.
- `python3 tests/structure.py`: rc 0 at the head.
- Scoped gate (`python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`): `MODE: SCOPED -- 3 script(s) run, 38 scoped out` naming tests/doc_claims.py, tests/entities.py, tests/features.py; at the head `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` rc 0 (`ALL 473 checks PASSED`), `PYTHONPATH=tests/hastub python3 tests/features.py` rc 0, entities.py as above.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body>`: rc 0 at the head (merged structure, ci predict, figure blocks ok).
- `vacuous_probe.py` (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

## Red checks

none of this pull request's own. Main's red `tests/entities.py` freeze check is what this repairs.

## Forward-carry

none

## Friction

- seat-identity: contradiction: the brief's standing terms name git user.name tvofi; the scheduled seat prompt pins hpo-fixer before any commit, which this commit follows. Carry: dismissed: the seat prompt binds the commit identity and the email is the same.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
