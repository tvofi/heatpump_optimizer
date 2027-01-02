INCOMPLETE: the note is pushed, not ready for a fixer. Design note: 79231c5831f3912708f1d8b1546280e6c0dda4c5 on design/r13-seam-objective

Measured on 7d8f81fc2e against the prototype in the same branch.
- Peak smoothing (#5088) is refused: score -105 over 32 houses, but 11.0 dearer in money over seven replanned tariff days (4.5 with stored heat settled; 1 zone without a tank +8.59 of 99.1).
- The end-of-plan credit (#4658) is refused: tests/backtest.py 25 of 25 before and with the set, 24 of 25 with the credit.
- Second descent: cold day 2 of 4 houses better, none worse; tariff day 1 of 5 worse by 0.34 settled. Blocker: with hot water pinned off the plan is dearer, 112.82 to 115.54.
- Reference house (#5234): equal energy saves 0.00 %, was -27.91 %; over the pump 0.00 kWh, was 7.41.
- Four refined (#5329): the finder's gap 0, was 0.52 mean; 14 of 32 better, none worse. Not read in a replanned day with a priced start.
- Starts inside the pins (#5087): moves no plan alone.
- Cold and missed hot water: 0 before and after in every replanned row.

Owed, with commands: the last table of design.md. Next step: the pinned day, then the shape on R13-SEAM-SOLVE-RECORD's head (live review F1, F4), one list of stores (F6).

Still running on the servers, nobody needs to start them:
- second server, folder dob in shared memory (lost at a reboot): loop_base.json, loop_set.json, loop_nohinge.json; read with lshow.py
- first server, this job's -x folder: fh-set/, fh-base/ (#5253, #5089), out/more_base.json, out/more_set.json; read with show.py
