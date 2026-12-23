Fix review: merge fb195609936596a491227f07e533ac34cc68254a

Round 1, full review. Merge base `ed93672c04138000de371b57df5c5c09f228bab3`, which was also main's tip. pending-ci: gate

## What was checked and holds

- **The card, in substance.** It asks that each instance carry the date of the merge that introduced it and that each rule name the class it bars. The dates are derived from git instead of stored, and an instance of rounds 1 to 8 is dated by the commit its round was judged at. That is an upper bound on the introducing merge, not the merge itself; the docstring and the body say so and say which way it can err. Every rule now names a class or records why it bars none.
- **The eight baselines are the rounds' own.** R1 and R2 match `docs/audit-2026-09.md` (v6.2.0 at `4bf3d7d`, v6.2.14 at `c398fc8`). R6 and R7 match the baseline line of their `BASELINE.md`, and R3 the baseline named in its harness headers. R4, R5 and R8 are cited in their round directories. All eight are ancestors of main: five by local history, R1 to R3 through the compare API, since this clone is shallow. (ev/baselines.txt, ev/reachability.txt; the first file's three "False" entries are the shallow clone's cut, answered by the second.)
- **`fold_ledger.py check`**: 0 violations. The new refusals are for a rule file with neither class nor reason, a rule with both, a reason naming no file, and a baseline that is no full SHA of a round holding an instance. Each has a self-test arm asserting its own message and that it is the only violation.
- **`fold_ledger.py --self-test`**: exit 0. (ev/fold-ledger.txt)
- **`unread` in place of `no-class`**: nothing under `tools/`, `tests/` or `dev/governance/` reads the old word.
- **With #4888**, which edits the same two files: they merge without conflict and the merged self-test passes. `check` on the merged tree prints only the violation #4888 is already blocked for. (ev/with-4888.txt)
- No budget, `VERSION`, manifest version, notes heading or claim file is touched.

## Notes

- Note: policy-row-stale: decision 0018's rule row still says the register records no instance date. It is policy outside this group's files, and the body leaves it for the owner without naming where it goes. Carry: R12-0018-TRIM-DEFINITIONS
- Note: new-duty: a pull request that adds a rule file must now also edit `bugclasses.json`. The refusal names the file and what is missing, so a seat meets it with its own repair. Carry: dismissed: the refusal states the duty where it binds
- Note: carry-not-built: D14-s2-04 is left to #4870, which already edits the two functions it names. I did not check #4870. Carry: #4870

## Not run

- `fold_ledger.py yield` refuses a shallow clone, as designed, so the per-rule before and after counts in the body are the author's and not re-derived here.
- The body's mutants, `check-wave-script.mjs`, `tests/entities.py` and the full gate: not run. pending-ci: gate

RESULT fold_ledger_violations_head=0
RESULT baselines_on_main=8
