# State, fix-r13-seam-pins (2027-01-02, written 05:05Z, cloud seat)
Code: refs/heads/handoff-wip/r13-seam-pins-wip, holding the base handoff-wip/r13-solve-record-wip at e3455b4659.

## Done since the pause
- Base merged. Its rows in `tests/guard_pins.py` that called `_safety_release_steps` ask `_release_pins`.
- The run-up line. `_room_over` walks the run-up in weather that gives 15 % more loss and holds it to floor + 0.15 K; a running pump runs on into a run-up at most 1 h ahead (`release_for(..., run_on)`), since each replan applies the whole order again.
- 58 ledger rows of code that is gone removed; the harness classified; three structure budgets recorded lower; dS +1.5850.
- F1 of the finder: 8.264 kWh on the base, 0.417 here (one house of six, -8 C, whose run-up begins inside the four hours).

## Running (07:20Z)
The scoped gate (GATE_SCOPE=auto), then the mutation pins against e3455b4659.

## Left
Mutation pins, prepr, BODY.md to its head, freeze. The null control is done: 0 of 208 plans moved; the replanned days are in BODY.md.

## Ruled out
- Line alone (+0.15 or +0.4 K without the extra loss): worst case 3.2 and 1.2 K h colder than the base. Loss 25 % instead of 15 %: no warmer, more starts, and the finder's F1 rises to 1.25 kWh.
