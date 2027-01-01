# State, design-r13-quick-solve
- Measured on design/r13-speed at 8b92cfbe50e8 (round2.patch on 7cff53f5ae), its list of houses and some of my own, 74 in all; the deciding kinds first.
- Prototype: a solve told the plan in hand descends from it alone, with the several-zone continuation, no second solve for a valve target and no extra arm for a priced stop.
- First tank houses, 35 and 100 l: whole 27 to 80 Pi s, quick 6 to 33, its objective at most 0.6 % worse. Without the continuation 4 to 13 s, up to 4 % worse. More starts cost more and find no better plan.
- Owner's goal, 1 January: every solve below 60 s on a Pi 4 in all houses. The note shows quick and whole solve apart, per kind, and names the kinds above.
- From the review of the base: starts side by side must be held to one BLAS thread; a shortened solve's budget must not come from a speed it does not reach.
- Next: the other kinds, the finders' harnesses at both ends, the note.
