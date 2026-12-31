DONE

# brc-body

BODY.md and TITLE.txt are ready for the batch's pull request, written for head f9ac98bb047ad7ae150b83c4545e603603d5f7bf (the brief's a924c3d201 plus tests/ only).

- Raise justification: **none**. No `*_budgets.json` value goes up against dfbf802919, so mandate 7995383668 is not needed.
- `node tools/policy/policy_lint.mjs --pr-body`: rc=0, 0 errors; the red history was not read here.
- `tools/audit/carry_audit.py check` (roster origin/handoff/audit-r12-roster): rc=0, 4 items routed.
- `tools/audit/archscore/gate.py` with this body: rc=0, base dfbf802919 dS +5.9158, base 91c379088d dS +5.8924 (the second run on an earlier draft with the same score section).

## To settle before the pull request is marked ready

1. `tests/setup_outcomes.py` is red at this head: 4 of 30 combi houses miss hot water (run here, rc=1). The body names it as not repaired.
2. `tests/card.mjs`: the drag check is red (seen here in a run cut at 120 s, so the whole file was not read).
3. Unpinned sites: 34 by matching the last list (66, at 4fed66ae6f) against ledger rows added since. Not a new mutation run. Replace with the run's list or "none".
4. "Mixed stores can take heat nobody asked for in mild weather" is stated from the brief; no report with a figure was found.
5. The four-day table and the evaluation list were measured at 948da55b12.
6. The licence box is ticked as in pull request 5031's body; untick it if the author has not certified.
7. Pull request 5031 was still open (head 9e0e1697e4) when this was written.
