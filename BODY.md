Decision 0018 names `coverage`, and no tracked instrument read it. `round_metrics.py report --round N` now prints it, one line per dimension: the least examined/universe over the steps `rotation.json` lists, from the round's `reports-*.json` on `origin/main`. A step with no row and a dimension not run read 0. This is card E12-N-COVERAGE-READ; ADR-R12-025 on `plan/r12` is its approved shape.

For a trimmed round it applies 0018's amendment (card E12-TRIM-COVERAGE, option (b), already on main): a cell a seat left counts as examined when the r12pre intake sweep examined its step whole and neither its file, nor any file its `tests/closures.json` closure reads, changed since. Round 11 is untouched.

**The sweep's record.** The sweep's 54 seats wrote free-form summaries, so no parser can read them. `dev/audit/rounds/round12/sweep_coverage.json` states which steps they examined whole: 25 steps, each with the slice's own words and the commit they stand in. Every other step is listed with the gap that keeps it out. A step is in only when every slice that owned it states counts that close and states no gap. Most of D3, D4, D5, D6, D8, D10, D14, D15, D16 and D17 stays out, so the carry is a floor.

**Where it differs from the prototype** (`dev/audit/rounds/round12/evaluation/coverage_read.py`):

- D3 at round 11 reads `unread`, where the prototype prints 0.089. Seat D3-s3 is listed as missing and no report holds it, and a partial ledger is a no-read in this instrument.
- It reads every `reports-*.json`, not only `reports-B*`. The seat D3-s1 stands in seven of them; its fullest row counts once.
- Shares are floored, so 0.9999 never prints 1.000. The other 18 dimensions agree with the prototype to that rounding.

**What it does not see.** A `not_reached` item that names no file, or a bare name several files share, is never carried. If a seat narrows its own universe to the trim, the cells it dropped are not in the report; the line then says `fewer cells than the sweep's`. No round-12 report is on main yet, so round 12 reads `unread` and the carry is proven on planted reports and on the real tree's file set.

**Main's own unrecorded row.** The review packet refuses this head for `inherited_excess_loc`, 810 against a budget of 811. An export of main alone (88b4b39842) prints the same refusal, and this branch's base does not hold the row, so it cannot record it without merging main. `handoff/gov-metrics` and `handoff/gov-merge-classes` both record it; once either is on main the refusal is gone. This diff touches no budget.

Alternatives: parsing the summaries at read time was dropped, since 15 of the 48 summaries of the credited dimensions hold no table at all. Crediting by file alone, without the step, would credit cells the sweep left.

No production file changes; every install behaves as on main.

## Head

`c670e34a0278830c6de5d57fa1c1915388de4830`

`PRE-PR: c670e34a0278830c6de5d57fa1c1915388de4830 000000000000000000 rc=0 elapsed=310s` (scoped: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`; its log lists those steps as skipped)

## Mutation proof

`PROOF tools/audit/seat/round_metrics.py:786 LINE_REVERT: killed by tools/audit/seat/round_metrics.py, which the diff changed; green on the head and on an inert edit`

Every mutant `mutant_run.py --list` draws in `round_metrics.py` was run against the self-test, not only the first 40: 84 drawn, 83 killed (2 of them by a module that no longer runs), 1 survived. The survivor sets a step with no row to 1 examined of 0; its universe is 0, so it reads 0 either way.

The self-test's own list grows from 62 to 87 named mutants, one per new predicate, all killed.

## Null control

- A report set whose every row examined its universe reads 1.000 in every dimension; dropping one step's row reads 0.000 for that dimension alone. These are the card's own controls.
- Without the ledger, for a step the sweep left partial or did not run, and for a whole-scope dimension, nothing is carried.
- On the real tree the carry credits no file of `cut.py`'s changed set `W`: 0 of the files credited at this base are in it.
- At the merge base the same command prints no `coverage` line.

## Figures

- round 11: `python3 -I tools/audit/seat/round_metrics.py report --dir <empty dir> --repo . --round 11` prints 20 `coverage` lines, 3 of 19 dimensions at 1
- the prototype beside it: `python3 -I dev/audit/rounds/round12/evaluation/coverage_read.py --repo . --ref HEAD --round 11 --steps`
- cases and named mutants: `python3 -I tools/audit/seat/round_metrics.py --self-test`
- drawn mutants: `python3 tools/audit/seat/mutant_run.py --diff <merge base>...HEAD --list`
- unpinned production sites, before and after: 0 and 0; `python3 tests/mutation_table.py` prints `no production file in scope`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
