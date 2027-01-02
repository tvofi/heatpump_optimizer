INCOMPLETE
Live review of R13-WRITE-DOOR. Read and run up to e36625c8885d; base 4989674191b5. The branch is not frozen, so there is no verdict.

Ten findings, W1 to W10 in FOUND.tsv: each is settled by my own run or, for W4 and W6, by the body's text. None that blocks is open.

Run at e36625c8885d:
- W10-TABLE.txt: outage, change by hand and restart in 37 orders, for thermostat, mixing valve and pump. 66 judged rows, all right; base 40. 36 restart rows as base or better.
- MATRIX.txt, last part: every output against every case. Against ef20ecc172 only the three W10 rows differ, and they are now right.
- The houses of W1, W2, W3 and W7: as at 9dc5479681 (5 valve writes in 24 h, a person's target left alone, 111 raised and regular calls in 24 h, a late cut-off booked).

Owed before a verdict:
- Text, body and docs: a change made while the entity was away is written over (base leaves it); one made ahead of a restart or a reload is written over, as on base.
- Body: Refs #5237, not Closes; the 90 s grace as a limit; no placeholder left.
- At the frozen head: features_actuation whole, structure.py, the scoped gate, the closures, the mutation ledger, the null control, the finders' harnesses, and my eight mutants (mutants.py), which are running at e36625c8885d.
