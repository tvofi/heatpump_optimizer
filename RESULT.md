INCOMPLETE

# R13-FAMILY-VIEW: what is known before its design starts

Apart from the section *Measured*, everything here was read in the code, the design notes and the roster at the heads listed at the end. It was not run.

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

## Which home gets which button

| button | comes from | left out (proposal) |
|---|---|---|
| Too cold, Too warm | `button.<name>_too_cold`, `_too_warm`; they work without a room sensor too | in Off, in a pause |
| Hot water | `water_heater.<name>_hot_water`, enabled only where hot water is set up | no tank, Off, pause |
| Pause | `switch.<name>_pause`, made in every home | Off; homes where the program controls nothing, as the accepted idea says |
| Show more | the card itself | never |

- **Houses with zone groups have no button for the whole house.** The thermostat prototype makes one pair for each group instead: six buttons for three groups, sixteen for eight. Four large buttons still work if *Too cold* then asks "Where?" and lists the rooms by name. The accepted idea says "with zones the press belongs to the room". One press for the whole house would need a house pair from R13-THERMOSTAT.
- **Two heat pumps.** When the prototype's room row does not find its own rooms, it takes every room button in Home Assistant, the other pump's too. Look them up from this card's own plan sensor (`planTwin`).
- **A renamed or disabled entity** is not found, and its button is missing without a word.

## Draft of the design

1. One new key in the card's own settings, `view: family`. Without it the card is the full card. An older card ignores the key and shows the full card. The editor gets one more field.
2. From the top: title, the line, the house, the buttons, what was asked and until when with *Undo* beside it, *Show more*.
3. One rule decides what belongs here: whatever a family button starts ends by itself and can be taken back in the same place.
4. So never shown: *Always* and the offer after the third press, modes, schedule, boost and block, manual plan, what-if, the setup, advisor and health pages, the chart, price, energy, savings and score. The cost in the answer to a press stays; it was accepted with those buttons.
5. A press on the house or the line opens nothing. Only *Show more* opens the full card's dialog.
6. In a pause: "Paused until 14:00. The heat pump runs on its own." with *Start again*, and no other button.
7. A press that fails shows the reason in the card.

## Traps

- **A pause reads as "off" in the line.** The all-well note asks each group that adds a state of the house to add its row there. The pause note does not list R13-ALL-WELL among its neighbours. Whichever lands second adds the row.
- **A pause pressed in Off ends in Auto** (`comes_back` in the pause prototype), so the button must be gone in Off.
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

## Measured

Drawn in headless Chromium at 320 px: nine homes, six languages, text at 100, 150 and 200 %. A script summed up the numbers; nobody has looked at the pictures yet.

| home | buttons | 100 % | 150 % | 200 % |
|---|---|---|---|---|
| one zone, tank | cold+warm+water+pause | 346 / 414 | 403 / 471 | 512 / 581 |
| one zone, no tank | cold+warm+pause | 256 / 324 | 305 / 373 | 405 / 474 |
| asked and wish | cold+warm+water+pause | 346 / 562 | 403 / 687 | 512 / 877 |
| paused | no button | 186 / 254 | 293 / 361 | 433 / 502 |
| off | no button | 94 / 162 | 155 / 223 | 236 / 305 |
| three rooms, asked | cold+warm+water+pause | 346 / 580 | 403 / 713 | 512 / 982 |
| three rooms, pressed | cold+warm+water+pause | 346 / 570 | 403 / 697 | 512 / 863 |
| eight rooms, pressed | cold+warm+water+pause | 346 / 726 | 403 / 853 | 512 / 1163 |
| hot water pressed | cold+warm+water+pause | 346 / 466 | 403 / 603 | 512 / 727 |

Each cell: height in px without the house picture, down to the last button / of the whole card, the largest of the six languages. For one zone with a tank this leaves 158, 101, -8 px for the house on a 320 x 568 screen under a header of 56 px (assumed). 84 of 162 drawings had something past the card's edge. The lowest control is 44 px high. Words of price, energy or score: 0; parts of the full card: 0. Control, the same search in the full card: 8 words, 5 parts. Control for the text size: a button's label is 19, 56 and 38 px high. Script errors in the page: 0. A press on the house opens the dialog: no; *Show more* opens it: yes.

Scripts beside this: `family_patch.mjs` puts the view into a card that already has the line (all-well's own `card_patch.mjs`), `homes.mjs` holds the nine homes, `draw.mjs` measures and draws them.

## Open

- Does *Away* belong among the buttons? It is none of the four parents. This draft leaves it under *Show more*.
- Which published value tells the card that the program controls nothing, so that *Pause* is left out?
- How large is the house picture? No branch draws it yet, so the throwaway card holds an empty frame of 180 px.
- What a guest or a child may do with the buttons was part of the task. That answer is not kept here; it goes to the orchestrator.

## Heads

Card blocks `4fca91e5d502`; all-well `f42d3fac787c`, its newer `27e9a17063cd` not read; hot water `f43e4d25e1d9`; pause note `169c0d1ff64d`, its prototype read at `60e249c98d76`; thermostat `831e49ed933b`; timed wish `4cc350532583`.

Left to do: look at the pictures, which `draw.mjs` makes again; read all-well at `27e9a17063cd` and the pause prototype after `60e249c98d76`; settle the open questions; write the design note.
