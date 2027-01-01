# State, review-design-r13-speed
Done: own solve harness (`harness/mysolve.py`), eight houses at predecessor and prototype, each also with the starts side by side (`harness/beside.py`).
Found: a 96-step solve runs its starts one after another (`_with_continuation`, `run_sequentially`), so a higher `MAX_BATCH_ROWS` alone does nothing. Side by side every plan digest is equal and the time falls 2 to 3 times.
Also: two tanks at 60 l cost as much as at 35 l, and 200 l is over the limit too; the note lists only 35 and 100.
Next: equality on the kinds the note leaves out (three zone groups, bent emitter, COP map, learned derate, second source); kinds the free walk makes slower; the verdict.
