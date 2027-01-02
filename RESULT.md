INCOMPLETE
# R13-SAFE-STOP, the design

The note is whole and under live review: `refs/heads/design/r13-safe-stop-wip`. It rests on a prototype over the hold ledger at `01e5fb170141`, run minute by minute through simulated days; no test was made on a real relay or pump.

**What it gives.** A house enters after how many minutes its switch comes on by itself. From then on the off is sent again in time, and the pump's own mode and set-points are put back before each off. If Home Assistant dies in a pause, the pump is on and set to heat again after that time at the latest: in 660 of the day's 660 paused minutes, where today a house steered by mode and set-point gets 0, even with such a relay. Without the entry every order of the day stays as it was, in all twelve kinds of house.

**Decided in the owner's place**
1. The worked example of #4243 is not printed, with or without a name, until its author answers. The order said "without a name until its author agrees"; the owner's own comment there of 1 January says nothing is printed before the answer. The stricter word holds. *Pending owner confirmation.* No answer had come at 00:51Z.
2. The off is checked every minute but sent every quarter of its time: 22 orders a day at 120 min, as many as today, not 660.
3. The time is 30 to 240 min, 120 suggested: the accepted card says "within 2 hours".
4. The switch must be seen to come on once before it is relied on. The first long pause is that test and costs one start of the pump; after 60 days it is repeated.
5. "Not covered" is a line in the settings check, never a warning. Only a switch that did not come back as entered raises a repair.
6. Ten more writes a day to the pump in a house that enters the time. Without them the pump comes on and does not heat the rooms.
7. A switched heating circulation pump is off in most mild pauses and stays off. We say "not covered" and give a recipe; we do not keep it running through every pause.

**Weakest point.** We see the switch come on, not the house grow warm. And no maker says for certain that a repeated off starts a running timer anew; the first weeks at home show it, and the settings check then asks.
