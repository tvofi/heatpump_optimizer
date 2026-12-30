COMPLETE

design: r13-one-date-v3. Read design.md; it is the note. Base `origin/main` dfbf802919299ce411797f86236c64797bddbb83; answers the review 9690d57c46 of 471e94ebb5d.

A list of what is left, with no date, no range and no refusal. `replan.py` writes the facts into `plan.json`, `plan_page.py` alone draws them, `plan_public.py` publishes the same bytes.

## The four revise points and the two notes

1. Derived reading: no range is shown; the list reads the roster through `show_roster`, which carries that reading from round 13.
2. "Not checked": no refusal; the number of open batches without `resume.checked` is shown.
3. Carry refusal: gone; the counts are shown, closed batches and `carries-open` batches apart, because the derived reading moves carries from the first to the second.
4. `done` without a commit: derived-done owns the repair, in the review's order; until it is repaired such a batch stands in the list as `carries-open`.
- Note show-roster: done; the round-13 fixture holds a `done` with no commit and fails under main's reader.
- Note metrics-guide: `round_metrics.py.md:15` changes one term, and the parser at `round_metrics.py:145` must read the old and the new wording, or `closure_slip` loses rounds 10 to 12.

## Measured

- `facts.py --self-test` with derived-done's reader (fef53619c5): 15 of 15 cases; under main's reader the same fixture fails 6. `--mutants`: 7 of 7 refused.
- Round 12's newest roster (073e388475fb): 14 open batches, chain 5, 73 open 72 h before, 36 finished, 25 moved out, 51 unmarked carries on closed batches. All equal version 2's `points.json` row for the first point after that roster commit. New: 242 unmarked carries on `carries-open` batches; 2 came in.
- One more roster read under the round-13 rule: 2.4 s.

## For the reader

- The page's own schedule for the same roster ends on 13 January 2027 and its closing stamp stands on 5 January. The first counts what follows the stamp, the second does not. This is why both are renamed and the header says what is counted.
- The count of unchecked batches says "N of N" until seats write `resume.checked`. Nobody is named to write it; drop the line if nobody will.
- One rule is added: `plan_phases.py` refuses a `forecast` on the phase `closure`, so that a date stated by hand has one place.
- The inbox note of 30 December (both plan pages, one producer, the refresh, what the public page leaves out) is answered in design.md under "Shape", "The public page" and "Evidence plan".

## Limits

- The byte-identity case wraps the block in a small page and runs the real `plan_public.stage` over a faked git. The real `render` does not hold the block yet; evidence plan item 2 asks for that.
- Not checked: whether `roster_sync.py` keeps an unknown top-level roster key through a merge. The fixer tests it for `closing_estimate` first.
- The page was drawn without a capacity record and without GitHub state, so the lines for pauses and the issues chart were found by reading the code only.
- Not run: archscore, the structure ratchet, the gate (no production code changed), `brief_lint.mjs`.
- `facts.py` needs a whole `tools/` folder of fef53619c5: `git archive fef53619c5 tools | tar -x -C <dir>`, then `SEAT=<dir>/tools/audit/seat python3 facts.py --self-test` from the root of a full clone.
- The note is longer than one page and a half would be without its table: every site by line was asked for in it.
- `ref_privacy` does not know people's names, so a name typed into the words of a hand estimate would pass.
- Seat token count: not reported by the harness.
