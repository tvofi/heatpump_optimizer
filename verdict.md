Fix review: merge a6e7e8371fcc3b5970d6455da8b58fd449b2c28d
pending-ci: gate

Group R12-EVAL-COVERAGE-READ, round 2, a delta review: `git diff c670e34a02 a6e7e8371f` (tools/audit/seat/round_metrics.py and its self-test). Merge base 3ed506859c, main read at 638ef80fdb. No reason was found to widen it. The first round's harness was rerun; the other probes named here are the reviewer's own.

## Prior findings

- Blocking 1, a changed file's name with a trailing full stop or a leading `./` credited: resolved. The first round's end-to-end harness now reads 0.000 on all four lines that name a changed file, and still 1.000 on `src/same.py` alone. A word with a slash or a known extension that resolves to no file now refuses the cell.
- Blocking 2, the all-files rule unpinned: resolved. `any(` for `all(` now fails 2 of 93 cases, and it is a named mutant.
- Note 3, two surviving mutants: resolved. Closures read at the sweep fail 1 case, and so does keeping a seat's last row. Keeping its first row fails too.
- Note 4, the body's `inherited_excess_loc` paragraph: not settled, see note 3 below.

## Notes

1. Note: test-gap: making the extension match case-sensitive fails 0 of 93 cases. The one case-variant in the self-test, `src/Moved.PY`, has a slash, so the slash rule refuses it first. The code itself is right: `__INIT__.PY` beside an unchanged file is refused. Dropping any of the three look-arounds in `shaped`, or always stripping the word, also fails nothing; dropping a look-around can only refuse more, never credit more.
   Carry: dismissed: behaviour is correct and only a bare name in the wrong case depends on it
2. Note: claim-wording: the commit subject says "in any spelling". A changed module named without slash or extension (`__init__`, or a dotted module path), or as `.pyc`, beside an unchanged file is still credited. The module's docstring states the rule as it is: a slash or a known extension. No round-11 item has the shape: of 509 credited items out of 1805, the only word equal to a changed module's name is the English word "claims", in 18.
   Carry: dismissed: the docstring states the limit and no recorded item reaches it
3. Note: body-stale: no body for this head was found on a handoff-body ref; the one on handoff-wip/eval-coverage-read-body names c670e34a02. Its mutant and case figures need re-reading. Its account of a refusal for `inherited_excess_loc` was not reproduced: in a git checkout of this head merged with main 638ef80fdb, tests/structure.py exits 0 with STRUCTURE RATCHET PASSED and 810 <= 810.
   Carry: dismissed: paperwork that the body push for this head must redo in any case

## What held

- The self-test with its named mutants exits 0, 96 mutants killed. The 93 cases also pass in the tree merged with main.
- Line revert: removing the `coverage_lines` call in `main` fails "report: coverage prints once"; an inert edit fails nothing.
- The real tree, sweep commit to main: old and new rule credit the same 509 round-11 items, none lost and none gained. Of 3640 changed paths, 0 are credited when named alone.
- Over-refusal: "e.g.", "0.5 deg", "v11.6.0", "D1.M1" and "git blame" beside an unchanged file keep its credit. "I/O" and "and/or" lose it, the safe direction and the documented slash rule.
- Finder's prototype, coverage_read.py, against round 11: 18 of 19 dimensions agree after flooring; D3 reads unread because D3-s3 has no report. Both heads print the same coverage lines.
- `git merge-tree` with main is clean. The diff touches no VERSION, manifest, notes, claim, budget or closure file, and no policy text. The delta publishes no box path.

## Not run here

- The gate and mutant_run.py's drawn table; the body's drawn count is not re-derived.
- Live check runs and the red-check history: not read here.
- tests/entities.py: not run; the delta adds no file.
- carry_audit.py's closing self-audit: not run; the dispatch gave no review packet.
