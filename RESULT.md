Design review: revise ea37d07963c89fa2a4b2757acb62217c725e5ecc
Class: architecture-unsound (1). One point, in the new rule of one try a day; the rest of the note stands. R13-HYBRID-SOURCE may not be built yet.
The three points before: 1 answered (`test_charge.py` 10 ok, 4 red with `--old`; real coordinator, houses `duty`, `no switch`, `hyst`, all four tracks: all 72 rows as the designer's). 2 answered for a source that is out and returns, and a new fault came with it (below). 3 answered.
## Blocking
1. `design.md` section 2 items 4 and 5, section 5: a source that burns part of the day only. It rises 3 K in the evening, is trusted again, and the next morning the tank falls short. The note names no such house, and calls 0.31 K h a day the price.
   Measured with `spike/tank30.py`'s plant, 12 days, no supply switch, source lit 15:50 to 22:05 each day. K h a day under the minimum in the use windows, today / first round / this design, coldest tank now:
   the note's house 0 / 0.37 / 1.28, 33.2 C; 120 l and 1.4 times the draws 0.29 / 0.55 / 1.90, 32.9 C; set-point 50 C 0 / 1.69 / 1.86, 33.9 C; 300 l, minimum 40 C, source 44 to 54 C 0 / 0.11 / 0.88, 32.6 C. Second price and draw pattern, first and last house: 0.73 and 1.40, today 0.
   Such a house does what the texts ask: the source heats by 8 K or more and starts 3 K above the minimum, and the season switch's help says it is "not that the burner is firing".
   Fix, either: (a) end the tries: after three hand-backs or failed tries with no two days of trust between, the tank stays the pump's until the season switch, the option or a restart; or (b) name the house and its price in section 5, and say in the option's text that a source which does not burn all day is not one that keeps the tank warm.
   (a) tried on the same plant: evening source 0.45, 1.07, 1.03, 0.59 over the 12 days, and no tries after that; out for one day the same to the digit in all four houses. Its cost: a source out for four days stays handed back in three of the four (pump 1.87 to 3.62 kWh a day in the note's house). Carry: R13-HYBRID-SOURCE
## The price asked about: a source dead for good
- One try a day is right for a short outage, not without an end. Dead from day 2, K h a day, today / now / with (a): the note's house 0 / 0.33 / 0.07; 120 l 1.06 / 1.86 / 1.40; set-point 50 C 0 / 0.40 / 0.40; 300 l 0 / 0.27 / 0.22. A try every 2 days: 0.36 and 1.40 in the first two; every 7 days: 0.11 and 1.30, but one day out then leaves it trusted 37 % and 28 % of the time, for 79 % and 62 %. So a longer pause is no better rule; an end to the tries is. Carry: R13-HYBRID-SOURCE
- Is a person told? Only by `hot_water_reason` on a diagnostic sensor and one log line; no notice. With (a), the moment the tries end is the one to raise a repair notice. Carry: R13-HYBRID-SOURCE
## Nothing changes elsewhere: holds
- Eight kinds of house of my own, without a source or with the option off (one and two zones, tank 44 C, no tank sensor, no cost, combi, wood with two tanks): payload the same to the digest on base and prototype. The new zero cooling rate is out of reach there: form and learner stop at 0.05. Carry: dismissed: no fault found
## Notes
- One pass that reads "heating" inside a boost's charge still makes the rest of it unasked: `pump_heats`, then trusted again at the next 3 K rise, about two hours of plan. "defrost" there does no harm. Carry: R13-HYBRID-SOURCE
- The prototype applies to 758ead2decd7 and 463533c559, no longer to main 8cc5845e0b (`coordinator.py`, the `_solve_record` hunk). Carry: R13-HYBRID-SOURCE
Not run: any suite, the 30-day rows, the tracks of house `none`. The base ec1084575a6c is not on origin; 758ead2decd7, the tip of its branch, stood in.
