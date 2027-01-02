INCOMPLETE

# Live design review of R13-SAFE-STOP

Read: the note and prototype of 01:17Z, not frozen. Run: the prototype of 00:55Z on the same base `01e5fb170141`, with the real cycle, minute tick, arbiter pass and ledger and a simulated relay. "Read" marks a point without a run. Points 1, 3, 5 and 6 are run again on the newer one and still there.

Design review: none yet, the note is not frozen. Leaning: revise, for 1 to 4. Each has a small change; none needs another shape.

## Findings by weight (details in FOUND.md)

1. **An on that is refused once is followed by an off (F7, second half).** Who: any house with the field whose relay misses one order at a start between two cycles. 45 of 60 min heated, 59 without the field. Should: no renewal while an order is owed. Run. Its first half, the late reading, is answered by S4.
2. **An orderly stop leaves mode and set-point (F1).** Who: a house without a timed relay whose host stays down. The note: "An orderly stop switches the pump on". 0 of 660 paused minutes heat afterwards, 660 with the field; a stop in a hot-water run heats no room in either. Should: both values given back at a stop too. Run with a real stop; the change was tried and works, and `_row_waits` must let a stop pass where the switch's reading is late. `decision: owner`: the ledger's docstring gives the ruling of 2026-12-24 as the power switch only. Until then the note says what a stop leaves.
3. **A relay that refuses the off (F2).** Who: any house with the field that steers a set-point. In 3 h 43 writes to the heating set-point and 41 to the tank's, against 1 and 0. Should: lend once until an off has landed. Run.
4. **The two nights the clock changes (F3).** Who: any house with the field. Autumn, N 60: renewed after 75 real minutes, too late. Spring, N 30 and 60: a good relay is noted as "did not come back". Should: elapsed time in UTC. Run on the prototype's own function.
5. **A mode or set-point call that does not return holds the off back (F4).** Without the field the off goes at its minute; with it none goes. Should: a time limit. Run.
6. **After a self-made start the pump stays on until the next cycle (F9).** First day: N 30 with a cycle of 120 min, 90 min on in the pause; N 100 with 30 min, 20. The note says "at least 10 min". Should: the tick asks for the off again after the minimum run. Run.
7. **The renewal runs on after Off is chosen (F8),** where the relay was away at the press: four offs before the on, none without the field; the on comes at the same minute. Should: ask the mode too. Run.
8. **The place** names neither R13-PAUSE before it in `off_restore.py`, nor R13-SEAM-STEP-PASS and R13-HYBRID-SOURCE after it in `pump_arbiter.py`. Read.
9. **"Covered" must look at the value that is lent (F5):** a mode before that does not heat rooms, or a hold with no value before, brings no heat. Read.
10. Small, read: the recipes say the first long pause shows whether a repeated off restarts the relay's time, but S7 repeats none in that pause (F6). The disinfection switch is outside `HOLDS` and gets no line (F10). A hung solver in a house without a timer never ends; no group is named for it.

## Followed and found right

- With the field, a stop in any of the 660 paused minutes leaves a pump that heats: 660 of 660 in "mode and water" and in "mixed". Run.
- The lent mode is not taken for a person's choice and does not block hot water in the plan. Read.
- The lend opens no episode in the learner of the duty switch. Read.
- A reload that forgets the time of the last off does no harm. Read.
- A switch marked unavailable causes no lend: it is checked first. Read.
- No line in common with the design of R13-SEAM-POWER-LOOP. Read.

## Left

What the lend does to the kept stop value of the power loop; the designs of R13-HYBRID-SOURCE, R13-NZONE-BARE-VALVES, R13-THERMOSTAT and R13-SETTINGS-TABLE beside this one; the verdict on the frozen head.
