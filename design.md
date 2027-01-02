# R13-FAMILY-VIEW: draft design note

A draft, not reviewed. The reasons, traps, tests, open questions and heads are in RESULT.md beside this.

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
2. From the top: title, the line, the buttons, what was asked and until when with *Undo* beside it, the house, *Show more*. The buttons stand above the house because with large text both do not fit on one screen. The icon stands above its word, so that two buttons fit side by side.
3. One rule decides what belongs here: whatever a family button starts ends by itself and can be taken back in the same place.
4. So never shown: *Always* and the offer after the third press, modes, schedule, boost and block, manual plan, what-if, the setup, advisor and health pages, the chart, price, energy, savings and score. The cost in the answer to a press stays; it was accepted with those buttons.
5. A press on the house or the line opens nothing. Only *Show more* opens the full card's dialog. R13-ALL-WELL gives its line a press of its own (Repairs or the Health page), so the line needs a way to be drawn without it.
6. In a pause: "Paused until 14:00. The heat pump runs on its own." with *Start again*, and no other button.
7. A press that fails shows the reason in the card.

## Measured

Drawn in headless Chromium at 320 px: nine homes, six languages, text at 100, 150 and 200 %. A script summed up the numbers; nobody has looked at the pictures yet.

| home | buttons | 100 % | 150 % | 200 % |
|---|---|---|---|---|
| one zone, tank | cold+warm+water+pause | 276 / 344 | 476 / 544 | 659 / 728 |
| one zone, no tank | cold+warm+pause | 258 / 326 | 396 / 464 | 551 / 620 |
| asked and wish | cold+warm+water+pause | 276 / 492 | 476 / 760 | 659 / 1017 |
| paused | no button | 186 / 254 | 293 / 361 | 433 / 502 |
| off | no button | 94 / 162 | 155 / 223 | 236 / 305 |
| three rooms, asked | cold+warm+water+pause | 276 / 510 | 476 / 786 | 659 / 1059 |
| three rooms, pressed | cold+warm+water+pause | 276 / 500 | 476 / 770 | 659 / 1010 |
| eight rooms, pressed | cold+warm+water+pause | 276 / 656 | 476 / 926 | 659 / 1310 |
| hot water pressed | cold+warm+water+pause | 276 / 396 | 476 / 676 | 659 / 874 |

Each cell: height in px without the house picture, down to the last button / of the whole card, the largest of the six languages. For one zone with a tank this leaves 228, 28, -155 px for the house on a 320 x 568 screen under a header of 56 px (assumed). 0 of 162 drawings had something past the card's edge. The lowest control is 44 px high. Words of price, energy or score: 0; parts of the full card: 0. Control, the same search in the full card: 8 words, 5 parts. Control for the text size: a button's label is 19, 28 and 76 px high. Script errors in the page: 0. A press on the house opens the dialog: no; *Show more* opens it: yes.

With the icon beside its word instead, *hot water* does not fit half the width in Swedish, German and Norwegian: three rows of buttons with normal text, 346 px instead of 276.

Scripts beside this: `family_patch.mjs` puts the view into a card that already has the line (all-well's own `card_patch.mjs`), `homes.mjs` holds the nine homes, `draw.mjs` measures and draws them.
