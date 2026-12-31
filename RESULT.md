Fix review: merge 0f51f23936bd5d9ccafdd516d6064daf71faf68e

Job review-trial-lint-brief-symbols, round 1. Base 112bd310b5b679d64438fc0fd9a51d33cde693bb.
Start: 2026-12-31T17:27:19Z
End: 2026-12-31T18:03:49Z

## The fault is repaired (trial.py `greps 20`, at 6a1c65f79576, both ends)

| tree | git greps | OUT | exit | seconds, beside six other runs on 4 cores |
|---|---|---|---|---|
| base | 507 | 94311c409cdb47c2 | 1 | 160 |
| head | 10 | 94311c409cdb47c2 | 0 | 19 |

## The test fails without the repair (reviewer's mutants, `node tools/policy/brief_lint.mjs`)

| mutant of the head | exit | named check |
|---|---|---|
| base's symbolInTree put back | 1 | SYMTREE VACUOUS: 'dot.ted' should be found; a tree changed between two calls was answered from the older read |
| one read kept for every directory | 1 | the same two |
| word boundary dropped | 1 | 'ot.te' should not be found |
| `-I` dropped (binary files read) | 1 | 'in_binary' should not be found |
| `.claude` exclusion dropped | 1 | 'only_in_brief' should not be found |

Null control: the unmutated head exits 0 with the base's output hash.

## Same meaning of a match

Reviewer's throwaway comparison, not committed: 250 symbols (193 identifiers, 57 other strings), base's `git grep` against head's symbolInTree on the head's tree. Found 121, not found 129, one disagreement: `--flag`, which the old call handed to git as an option and so never found. It cannot be reached: both production callers take their symbols from SNAKE_RE, SCREAM_RE and DOTTED_RE, which yield identifiers only. policy_lint.mjs imports the function and does not call it.
The fixer's "214 symbols, 0 disagreements" was not re-derived (its script is not committed); the comparison above stands in for it.

## Nothing else changed

One commit, one file, +71 -3. VERSION, manifest, notes, budgets and claim files untouched. No box path in the added lines. Merges cleanly with origin/main at 3080188d9268. Class: one seam, symbolInTree; symbolInRefTree greps a named ref, is outside the task and is unchanged.

## Checks at the head

- closure.py select names tests/class_ratchet.py and tests/entities.py.
- tests/structure.py: STRUCTURE RATCHET PASSED. tests/class_ratchet.py: failed=0, exit 0 (void=1, the same at the base).
- tests/entities.py: 3497 of 3498 passed, exit 1, in one full run. The one failure came from this review's shell, not from the change: it exported PYTHONDONTWRITEBYTECODE=1, and the stale-bytecode check ("a mutant swapped into a worker tree within one mtime second ...") has a control that needs cached bytecode. That check's own functions, cut from entities.py and run alone: with the variable set the control fails at base and head alike; without it, it holds at both. The full script was not run again without the variable, so no exit-0 run of it exists here; CI owes that.
- policy_lint --pr-body on BODY.md of refs/heads/probe/pre-t-trial-seat-lint-brief-symbols: 0 errors. It skipped red-history (UNCHECKED), so no red history was read here.
- No pull request exists, so there are no CI runs and no bus nonce.

## Findings

Note: figure: the body does not name the `--flag` difference above.
Carry: dismissed: unreachable from every caller

## Tokens (token_ledger.py collect, then summary; this session with its one subagent, read just before this file was finished)

input 41, cache creation 115362, cached input 1939372, output 18495. The publishing steps after this reading are not counted.
