INCOMPLETE
Live review of R13-WRITE-DOOR. Code read and run up to e36625c8885d; base 4989674191b5. The newest head, a278a0e0cd84, adds two docs lines only, read. The branch is not frozen, so there is no verdict.

Ten findings, W1 to W10 in FOUND.tsv: each is settled by my own run or, for W4 and W6, by the body's text. None that blocks is open.

Run at e36625c8885d:
- W10-TABLE.txt: outage, change by hand and restart in 37 orders, for thermostat, mixing valve and pump. 66 judged rows, all right; base 40. 36 restart rows as base or better; 9 rows that nobody can judge.
- MATRIX.txt, last part: every output against every case. Against ef20ecc172 only the three W10 rows differ, and they are now right.
- The houses of W1, W2, W3 and W7: as at 9dc5479681 (5 valve writes in 24 h, a person's target left alone, 111 raised and regular calls in 24 h, a late cut-off booked).
- Text: the docs and the body (limits 1, 2 and 9) name what the table shows: a change made while the entity was away, one ahead of a restart or a reload, the 90 s grace, and Refs #5237.

Mutants, each against the whole of features_actuation:
- At 55db8fafbc: no-cap killed; person-any-touch killed; night-in-c survived, equivalent (the hour and minute registers have no temperature unit).
- At e36625c8885d: two were started, late-call-ever and held-clears-theirs; neither ended, both stopped. No result for any of the eight in mutants.py at this head: late-call-ever, held-clears-theirs, unheard-never, pump-owed-lost, supply-not-owed, valve-by-hand, valve-drift, curve-resend-miss.
- features_actuation whole without a mutant: last seen by me at 9dc5479681, 801 passed; not at e36625c8885d.

Left: the delta from e36625c8885d to the frozen head; there features_actuation whole, structure.py, the scoped gate, closures, the mutation ledger and pins, the null control, the finders' harnesses, the eight mutants above; and the body's @HEAD@, @PINS@ and @RED@.
