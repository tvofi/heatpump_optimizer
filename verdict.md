Fix review: blocked c670e34a0278830c6de5d57fa1c1915388de4830 carry-overcredit: a not_reached cell naming a changed file is credited when that name ends in a full stop or starts with ./, and no self-test case pins the all-files rule
pending-ci: gate

Group R12-EVAL-COVERAGE-READ, round 1. Merge base 3ed506859c, main read at 88b4b39842. The harnesses under ev/ are the reviewer's own. The finder's prototype, coverage_read.py, was also run.

## Blocking

1. **The carry credits cells that name a changed file.** `unchanged_cells.held` (tools/audit/seat/round_metrics.py) drops every token that is not exactly a tree path, and judges only the rest. A name with a trailing full stop or a leading `./` is not recognised, so an unchanged file beside it decides the cell alone. End to end through `coverage_lines`, with src/moved.py changed since the sweep and src/same.py not (ev/carry_e2e.py):
   - `src/moved.py and src/same.py`: 0.000, correct
   - `src/same.py and src/moved.py.`: 1.000, wrong
   - `src/same.py, read with ./src/moved.py`: 1.000, wrong
   - `src/same.py (see src/moved.py.)`: 1.000, wrong

   Decision 0018's amendment credits a cell "if and only if" its file is unchanged, and the module's own text says "no file it names". The error goes upward and prints nothing. Reach: no round-11 item has this shape (1805 items read), and no round-12 report is on main yet, so it is latent. `not_reached` is free text and round 12 is the first round to use the carry.
   Fix tried: `if (t := w.removeprefix("./").rstrip(".")) in paths`. All four lines then read correctly and all 88 cases pass.
   Carry: R12-EVAL-COVERAGE-READ

2. **The rule that every named file must be unchanged is unpinned.** Changing `all(` to `any(` in `held` fails 0 of 88 cases (ev/mutants.py). No case holds an item naming one changed and one unchanged file. The body says every new predicate has a killed mutant; this one has none. Add that item, with the punctuated forms above, and a named mutant.
   Carry: R12-EVAL-COVERAGE-READ

## Notes

3. Note: test-gap: two more hand-made mutants survive all 88 cases. One reads tests/closures.json at the sweep instead of the baseline (0018 says at BASE). The other keeps the last row of a seat instead of its fullest: the planted second report is always the fuller. One planted case each closes them.
   Carry: R12-EVAL-COVERAGE-READ
4. Note: body-stale: the body says main and this head are refused for `inherited_excess_loc`. Not reproduced here: in git checkouts of main 88b4b39842 and of this head merged with it, tests/structure.py exits 0 with STRUCTURE RATCHET PASSED and the row 810 <= 810. The refusal was reported on an export, which I did not run. Re-read it at the next handoff.
   Carry: R12-EVAL-COVERAGE-READ

## What held

- Line revert: removing the `coverage_lines` call in `main` fails "report: coverage prints once"; an inert edit fails nothing. The full self-test with its named mutants exits 0.
- Finder's prototype against this head at round 11: 18 of 19 dimensions agree after flooring. D3 reads unread because D3-s3 has no report, as the body says. The merge base prints no coverage line; round 12 reads unread.
- Sweep ledger: every quote stands in the SUMMARY.md at its pinned commit, every pin is that slice's current ref, all 25 sums close, and I read scopes.json's step owners at the sweep commit against the credited slices and found none missing.
- Null control: with cut.py's W recomputed by my own code, 0 files of W are credited, at main (W 2731) and at the merge base (W 1854).
- Files: `git merge-tree` with main is clean. VERSION, manifest, notes, claim files, budgets and closures are untouched. The new JSON is INERT. No policy text is in the diff; round_metrics.py.md is an instrument guide.

## Not run here

- tests/entities.py: it stopped on a missing `homeassistant` import in my call, on main and head alike, so it gives no result.
- The gate and mutant_run.py's drawn table: the body's 84 drawn, 83 killed is not re-derived.
- The red-check history and live check runs were not read; no pull request exists for this head.
