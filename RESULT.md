INCOMPLETE

# R13-FAMILY-VIEW: what is known before its design starts

The draft design, the table of homes and buttons and all measures are in `design.md` beside this. What is not marked as drawn or run was read in the code, the design notes and the roster, at the heads listed at the end.

## Most important: two of the four buttons have no owner

The group is planned as "the house, the line, and the buttons this house has": size S, one file, nothing carried. Two of its parents leave it more than that.

- **Hot water by a time.** Its note says: "Carries out: R13-FAMILY-VIEW, the card's button and the chart's mark".
- **Pause.** Its note leaves the sentence and the choice of ends to a card, and names R13-CARD-HOUSE and R13-FAMILY-VIEW.
- Too cold and too warm are covered: R13-THERMOSTAT draws its own row in its second pull request. The all-well line draws itself too.

Is the card in the group's file list, in the roster at `9a6fa3a5d829`? R13-HOT-WATER-WISH no, R13-PAUSE no, R13-THERMOSTAT no, R13-ALL-WELL yes, R13-FAMILY-VIEW yes. R13-FAMILY-VIEW: size S, carried parts 0.

So this group would build two controls with their fields, refusals and texts in six languages, and the mark in the chart. That is more than S. If they exist only in the family view, the full card has neither of them.

**Smallest change:** R13-HOT-WATER-WISH and R13-PAUSE each draw their own row in the card, as R13-THERMOSTAT does, and all three get the card in their file lists and a place in that file's order. This group then only arranges rows that exist, and S holds. Otherwise plan it as M and write both parts into its carry list. This is wrong as soon as one of the notes takes its card part back, or R13-CARD-HOUSE builds the pause.

## Its place in the plan

It holds. R13-ALL-WELL already waits for R13-CARD-HOUSE, so the line and the house are there first. With the change above, the group would no longer have to wait for hot water, pause and thermostat: a row that does not exist is left out, as in a house without a tank. That would take it off the plan's longest chain. This is reasoning, not tried.

## How it looks at 320 px

Drawn in headless Chromium for a house with one zone and a tank, in six languages, with text at 100, 150 and 200 %. The last button ends at most 276, 476, 659 px below the card's top when the house stands under the buttons. A 320 x 568 screen shows about 504 px of it under a header of 56 px (assumed). So with normal text the house has room above the buttons, with text at 200 % the buttons alone fill the screen. That is why the draft puts the buttons first. On a phone 390 px wide the figures are 276, 368, 589 px. Nothing runs past the card's edge (0 places), once the line's figures may wrap. Every control is at least 44 px high. The words on the buttons are this trial's own translations; longer words move these figures. The lowest contrast of any text is 4.8 to 1 in light and 6.1 to 1 in dark.

## Traps

- **A pause reads as "off" in the line.** The all-well note asks each group that adds a state of the house to add its row there. The pause note does not list R13-ALL-WELL among its neighbours. Whichever lands second adds the row.
- **A pause pressed in Off ends in Auto** (`comes_back` in the pause prototype), so the button must be gone in Off. The pause's own review has run this and asks that the press is refused there.
- **The figures of the all-well line do not wrap.** With large text they run out of the card at 320 px, in Swedish by 13 px at 150 % and 102 px at 200 % (drawn). `white-space: normal` on `.aw-fig` repairs it, tried here. The newer all-well head still has the rule that stops the wrapping. It belongs to R13-ALL-WELL, whose line stands in the full card too.
- A wish for warmth waits while Off, away, a boost or a block is in force (`asked_waits_for`). The answer must say so, or the press looks dead.
- In Comfort mode the answer has no time, so the sentence must work without one.
- Hot water by a time can only be asked with the action `set_hot_water_by`. Setting the temperature on the water heater asks for it now.
- "Until further notice", in the accepted pause idea, does not end by itself. It belongs in the full card.

## First failing tests

1. Home with a tank: too cold, too warm, hot water, pause and *Show more*, nothing else. Without a tank: no hot water. In Off: no button but *Show more*.
2. No chart, tile, price, energy, saving or score in the family view. Control: the same search finds them in the full card.
3. A press on the house or the line opens nothing; *Show more* opens the dialog.
4. 320 px, six languages, text at 150 and 200 %: nothing past the card's edge, every control at least 44 px high. `tests/card_browser.mjs` has no check with large text today.
5. Two heat pumps: a card never presses the other pump's button.
6. A press that fails shows its reason, and the button can be pressed again.

## Open

- Does *Away* belong among the buttons? It is none of the four parents. This draft leaves it under *Show more*.
- Which published value tells the card that the program controls nothing, so that *Pause* is left out?
- How large is the house picture? No branch draws it yet, so the throwaway card holds an empty frame of 180 px.
- What a guest or a child may do with the buttons was part of the task. That answer is not kept here; it goes to the orchestrator.

## Heads

Card blocks `4fca91e5d502`; all-well `f42d3fac787c`, its newer `27e9a17063cd` read only for the line's style and its press; hot water `f43e4d25e1d9`; pause note `169c0d1ff64d`, its prototype read at `60e249c98d76`; thermostat `831e49ed933b`; timed wish `4cc350532583`.

Left to do: look at the pictures, which `draw.mjs` makes again; read all-well at `27e9a17063cd` and the pause prototype after `60e249c98d76` in full; settle the open questions; turn `design.md` from a draft into the design note.
