# P-R11-99: judge a PR-local ratchet row by the PR's own delta, not by an absolute record

Source: `dev/audit/rca/R11-RCA-MODEX.md` (branch `handoff/rca-modex`). Prototype:
`~/hpo-orch/r10s6/r11/proto/RCA-MODEX/local_rows.py`, runs in `demo.sh` /
`demo.txt` beside it. Process state (d). Proposed for round-end triage; under the tooling
freeze nothing is built in round 11.

## The defect

A row of `tests/structure_budgets.json` that the merge base's table does not carry (a
PR-local row) is not bounded on main. Every merge of main into the PR, by the bot
(`ci: merge main`) or by a seat, carries main's movement of that measure under the
PR's absolute record. `tests/structure.py` then refuses the merged tree (exit 1 on growth,
exit 2 on a gain), which reddens `tests / fast` and, through `review_packet.py`'s
structure-at-merge refusal that `body_push.sh` runs, `governance / instrument-self-tests`.
On #3735 (`module_excess_loc`) this happened 6 times between 2026-11-19T05:51Z and
2026-11-21T23:03Z, with 7 re-record commits.

## The change

In `tests/structure.py`'s `ratchet()`: for each row absent from the budget table at
`git merge-base HEAD origin/main`, compare the PR's own delta, not the absolute value:

    own_delta = measure(HEAD) - measure(merge base)
    allowed   = recorded - measure(recorded_at)
    pass iff own_delta <= allowed

Both base measurements use HEAD's `tests/structure.py` on that tree; they are cached by
(tool blob, tree). A gain on a PR-local row owes nothing. Every row main carries keeps the
absolute check unchanged. An unmeasurable base fails the row, never skips it.

Rungs: delete (land a new row in its own pull request, ahead of any raise) shortens
the window but cannot close it; this proposal names it as a companion brief line. A bot
re-record was refused because it writes a budget file, moves the head, and is the
"re-record to make a failure go away" that `structure.py` forbids. No new refusal.

## Cost

Defect, measured on #3735: 7.2 PR-hours red (merge commit to re-record commit), 12 CI-code
runs on the six merge heads red on `tests / fast` and/or `instrument-self-tests`, at a mean
of 212 runner-minutes over the 8 runs whose job times read (about 42 runner-hours for the
12), 7 seat re-record commits (one duplicate: two seats recorded the same move).

Standing: 0 base measurements on a PR with no PR-local row (one `git show` and a key-set
difference); on a PR with one, at most two extra `measure()` runs per new merge base, about
84 s each on this box, the recorded_at one cached after its first run.

## Also owed at triage

- The same absolute-record shape may exist in the other `*_budgets.json` tables (14 row
  introductions since 2026-10-01 across six tables); not measured by the RCA.
- Main's own growth of a PR-local row is unpriced while the PR is open:
  `module_excess_loc` on main went from 21549 (`ae0ed64af8`) to 21779 (`4ebd430fbf`).
  Only landing the row stops that; the companion brief line serves it.
