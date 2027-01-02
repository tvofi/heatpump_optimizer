Design done: a2e3bc40d3fdf25633b3fb9ed169538b6800c7af
Note: design/r13-caps-and-floors.md on design/r13-caps-and-floors, with prototype.patch and points.py (the new tests) in the folder beside it.
Measured on 1b13ad54476aba394f127d56ca594889b59ac83e, as before. R13-SOLVE-INPUTS has since moved to d5d752131fcc6bd834cc601ec1610dc3cc679909: the patch no longer applies in coordinator.py and solve_record.py, the shape holds, and the note names the three things that change.

## The three points
1. Blocked hot water lifts no ceiling for the rooms, and blocked heating none for the tank. Two lines in `ceilings.relieved`. `points.py blocked`: 6 of 18 rows fail on 9938aaf5c6, none now; the 12 controls are the same.
2. A source that writes every few seconds. The rule asked for (a step breaks the limit, or a limit that holds is lifted) is not enough: each plan takes the limit of its moment, the next write is lower, and the solver runs on. 120 solves in two hours, as with every change asking, where 4 are due. With the lowest limit of the last interval remembered: 5 to 20 by source and pump, and a limit set or lifted once is still answered at once. This is more than a line or two: a module of its own, `power_limit.py`, 97 lines. `points.py often`; on 9938aaf5c6 there is no listener to test, so the two older rules run beside it as arms.
3. The setting explained: the sentence, its place (help text of the temperature factor, and its row in docs/configuration.md) and an example at two factors. `points.py text` computes the figures from the floor's own function; it fails on 9938aaf5c6.

## The two rulings
- A person's boost passes another automation's limit; card and notice say so with what it costs; never the main fuse's, which is a kind of its own in the record. Today a boost passes the fuse too, at three sites the note names. Not prototyped.
- The pump may pass a limit it cannot run under only as long as rooms or tank would otherwise leave their floor: 21.5 of 48 hours, 83 to 112 SEK. Row added, two floors without a limit: 168 SEK, 37 hours (with it 179 SEK, 35.5 hours over the limit).

## The seven points carried on the roster (9336ab8f8b21)
1. The three changes: in the note and the prototype, above.
2. Boost over the limit: ruled, in the note and its list of decisions.
3. A held level over a limit: taken into the note as a rule with its measurement (`held_level.py`): read as the lowest level, a held 3 kW turns a limit of 2.5 kW into 0 and gives way over the limit. The code falls to whichever of this group and R13-SEAM-POWER-LOOP lands second.
4. The span written twice: carried to this group's fixer, in the note's list.
5. The notice's lifetime: carried to this group's fixer, with R13-SEAM-NOTICES and R13-MESSAGE-PATH.
6. The hygiene cycle under a standing limit: carried to this group's fixer.
7. A stored time ahead of the clock: carried to this group's fixer.

## Unchanged by this round
94 of 94 houses with the new fields unset; `relief`, `limits`, `night.py` and two closed loops print the same as at 9938aaf5c6. No structure budget breached, two improve. Architecture score +0.0035 against the base (0.0049 before this round: the listener costs 0.0014).

## Decided in the owner's place
- A limit broken by less than 0.1 kW waits for the next plan; a limit that is raised and not lifted waits too; a lift is answered at once, but once an interval.
- Where the fuse leaves less than the pump's lowest level, a boost waits and says so.
- The fuse holds a boost only with the fuse guard switched on, as it holds the plan.

## Not run
The boost's fuse ceiling and its message, the notice, the options page, the experiments' exit, no unit, a loop with failing solves, zone groups on an independent house model, a slow machine; the prototype on the predecessor's new head; the repository's suite on the prototype (tests/features_plan.py stops at the removed `_indoor_humidity_value`, whose tests move with it). `often` takes a solve as 60 s and holds the house still.
