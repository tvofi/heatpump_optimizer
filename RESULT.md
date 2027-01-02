INCOMPLETE
Live design review of R13-THERMOSTAT (design/r13-thermostat-wip at 831e49ed933b, prototype with the 01:19Z commit, draft note of 01:39Z). Not frozen. Every finding with its figures and its fix: FOUND.md on this ref.

As it stood at 01:39Z it would be `revise`: F6 (a kind of house gets worse), F1 (class open: a wish is kept, answered and dead), F2 (calls lost without a word). The rest are lines to write or one owner question.

By weight (who meets it; what happens; what should; how proven):
1. F6 Homes with room groups. One degree up at night takes a room set back to 17 to 20.5 with a floor of 20.0; one down takes a bathroom without set-back 2.5 K down. Should: the distance of the two schedules in that step; tried: up one gives the office 18.0, down one the bath 21.0. Run on `zone_configs`.
2. F1 Anyone who asks for the figure shown, with an end. Kept, answered "there, costs 0", and the plan falls to 20.1. Should: a floor of the wish less 0.5 K in every step unless it is a turn down; tried: 20.59, 20.52 and 20.81 instead of 18.64, 19.51 and 20.55; 1.5 up and 1.5 down unchanged (0.000 kW) in all three houses. The finding itself run in 4 houses and on the events rig.
3. F2 Automations at the schedule's switch, and anyone in the first minute after a start. The call is dropped without a word. Should: only a whole degree beside a shown half; that change is not tried. Run on the climate entity, both orders.
4. F12 A wish without an end: the card keeps the first day's cost for good. Three days run in a row, two heavy houses +94, +21, +12 and +96, +27, +20; a house with everything on +103, +41, +40. Should: say "the first day", price again each morning. One question for the owner.
5. F9 The thermostat shows 20.5 where the plan aims at 21.0 by day or 19.5 at night. Run on the configuration; the draft now names it as weak point 3.
6. F4 A heavy house: met seven hours after the end, the answer does not say so. The note's table and the code.
7. F3 The day of a turn up reads as a loss of 1 to 19. Run, with the other reference beside it.
8. F10 `tonight` said at 22:30 is tomorrow 22:00. Run.
9. F11 Budgets: settled in the draft of 01:39Z, except that the payments are not measured and two rows need the owner before the push.
10. F13, F14, F7, F5, F8: a valve set by hand at 21 gives 20.75 whether 21.5 or 23 is asked, for +29 to +52 until tonight, and the answer does not name it; the card shows a second heat pump's rooms; three shapes of `wishes.py`; the learner; the release note's first line.

Followed and found right:
- Ends are times of the schedule, kept over a restart; ended while down is dropped; none stays none; an unreadable one is dropped, not endless.
- What judges the house reads the schedule's own floor (shortfall 0, no slot taken back; the ablation shows both).
- Away hides a wish and gives it back; the last one who turned wins; the same figure again keeps its first end.
- A second turn cannot get the first one's price: the answer is kept under the whole wish. A group's press reads that group's own temperature.
- The coldest tank water does not move; compressor starts do not rise (27, 28, 30, 19 against 30 over seven houses).
- Moving the floor by the turned degrees is rightly refused: it moves nothing.

Left: the draft of 01:46Z, not read, which may answer some of these; F2's change tried on the entity; the card's pictures and words in other languages; the 56 houses read from the designer's table only; the tests being written now; the verdict, once the note is frozen.
