Visual review: revise 5f34c4dd35ed13869f174331deaf0b61a053b0e5 6 blocking

The new drawing is a clear step up from the merge base: running and standing parts can be told apart at a glance, text is 12 px or larger where the merge base went down to 9.7 px, and tank sizes are honest. What blocks is wrong or cut wording around the drawing. Five of the six also exist on the merge base; the sixth (3) exists there in German and is new here in Finnish. This part ends the overhaul, so they are listed rather than excused.

Method: 144 renders at the head (24 plants and states, light and dark, 1280, 768 and 375 px), 66 more for targeted cases and languages, all from a harness of this review that loads the card, the theme colours and the payload builder of the repository. Positions are page boxes; contrast is the text colour against the pixels left when the text is hidden (1280 px).

## Findings

### 1. Blocking: a cooling heat pump is shown as a heating one
- Reader sees: "Heat output 7.4 kW", "running", and a box titled "Cooling" with no state, while the house is being cooled. The fresh reader given this picture answered "cannot tell" to "heated or cooled?".
- Where: two zones, 200 L buffer, heat pump mode entity `cool`, supply 12 °C, return 17 °C; every width, both themes.
- Measured: the same payload with the mode set to `heat` gives a pixel-identical picture. The mode is never read. The design's parity matrix (section 5) lists `heat_pump_mode_entity` for the heat pump's status, so this is also a missing fixed requirement.
- Picture: `01-cooling-vs-heating.jpg`
- Repair: when the mode reads cooling, write "cooling" as the heat pump's status, mark the Cooling box as active, and name the tile for what it shows.

### 2. Blocking: a program key is printed when the heat pump is switched off
- Reader sees: "Heat pump 0.0 L/min (0.00 kg/s) process.label_set".
- Where: every plant whose heat pump switch reads off; every width, theme and language.
- Measured: `process.label_set` has 0 entries in the six languages; the other three provenance words have one each per language. The pull request's matrix never turns the switch off, so its pictures do not show it.
- Picture: `02-switched-off-raw-key.jpg`
- Repair: add the word "set" in all six languages, and a check that each provenance label resolves.

### 3. Blocking: the "to taps" label is cut off in every language but English
- Reader sees: "zu den Zap", "vesipisteille" missing its end.
- Where: any plant with a hot-water circulation pump entity; every width, both themes. Without that pump the label fits (German checked).
- Measured past the drawing's right edge, in drawing units (about 1 px each): German 38 of 98, Norwegian 15 of 75, Swedish 13 of 73, Danish 2 of 62, Finnish 1 to 2 of 62. English has 24 to spare. Scrolling does not reveal the rest.
- Picture: `03-taps-label-cut.jpg`
- Repair: take the label's width from the localized text when the drawing's width is set, instead of the fixed 52 units.

### 4. Blocking: a sensor that is assigned but silent is called "not configured"
- Reader sees: "Heat output — not configured", "Hot water — not configured", so goes looking for a setup mistake that is not there.
- Where: two tanks with wood, all sensors assigned, all but outdoor and indoor `unavailable`; every width, both themes.
- Measured: the two tiles read word for word the same as with nothing assigned. The Stored and COP tiles vanish without a word.
- Picture: `04-unavailable-sensors.jpg` (left assigned and silent, right not assigned)
- Repair: say "no reading" when the slot has an entity, and keep "not configured" for an empty slot.

### 5. Blocking: the figure on the heat pump changes meaning without saying so
- Reader sees: "2.1 kW" on the heat pump and "Heat output 7.6 kW" above it.
- Where: any plant with an electricity meter and no heat meter; every width, both themes.
- Measured: the figure is heat (7.4 kW) when a heat meter reads and electricity (2.1 kW) when it does not, in the same place, size and unit, with no word for either.
- Picture: `05-electric-kw.jpg`
- Repair: draw the same heat figure as the tile, or name the electric one on the cabinet.

### 6. Blocking: a negative COP during defrost
- Reader sees: "COP now -1.5 calculated".
- Where: defrost on, a heat meter that reads -3.2 kW, 2.1 kW electric; every width, both themes. A meter that stops at zero does not trigger it.
- Measured: -1.5. A COP read from a sensor is already dropped unless positive; the calculated one is not.
- Picture: `06-defrost.jpg`
- Repair: leave the COP out unless the heat is positive. The word "Defrost" under "running" is good and should stay.

### 7. Not blocking: hot-water alerts run into the pump's name
- Reader sees: "BoosterHot-water circulation".
- Where: booster active and a circulation pump assigned, English, 200 L hot-water tank; every width. The boxes overlap by 1 px after 0.5 px is trimmed from each side (5 px on the merge base).
- Also tight: with a 300 L tank, "Hot-water circulation" starts 0.4 px from the tank wall, and "Charging pump" ends 1.9 to 2.1 px from the wood tank.
- Picture: `07-alerts-and-fault-values.jpg`, `02-switched-off-raw-key.jpg`
- Repair: put the alerts left of the cold-water pipe, or lower the pump's name by one line.

### 8. Not blocking: on a phone the first screen can hold no heat pump and no house
- Reader sees: with every optional part, only the wood boiler, its pump and the wood tank. 804 px of drawing lie to the right (364 to 409 px on small plants).
- The hint "Scroll sideways" stands under the drawing, after about 600 px of it. It is also shown when nothing scrolls: at 768 px on a plant without hot water the overflow is 0 px.
- Picture: `09-phone.jpg`
- Repair: put the hint above the drawing, and only when it overflows.

### 9. Not blocking: tile text leaves its tile on a phone
- Where: 375 px, tile "Stored". Swedish "Ackumulatortank" needs 154 px of 149 (163 with a wood tank), Finnish 153 of 149. At 768 px Swedish with a wood tank needs 168 of 163.
- Picture: `09-phone.jpg`, right
- Repair: let the caption wrap onto its own line.

### 10. Not blocking: standing pipes are faint
- Measured from the tokens at 45 % opacity: grey 1.83:1 light and 2.29:1 dark; blue 2.04:1 and 2.52:1. The mark limit is 3:1. Running pipes sit at a median of 4.1:1 light and 4.6:1 dark.
- Not counted as blocking because the design fixes the 0.45 for idle parts. The lines can still be followed.
- Picture: `04-unavailable-sensors.jpg`
- Repair: keep the opacity and give a standing pipe a thin outline in the equipment colour, or have the owner move the value.

### 11. Not blocking: an unread hot tap pipe looks cold
- Reader sees: "to taps" in the same blue as "cold in" when the hot-water sensor reads nothing. Blue is also 10 °C on the legend. The body says a pipe with no temperature is neutral grey; the tap and mains pipes are not.
- Picture: `04-unavailable-sensors.jpg`
- Repair: draw the unread hot tap pipe grey.

### 12. Not blocking: the tank gauge looks like a fill level
- Reader sees: a wood tank at 76 °C on top and 41 °C at the bottom with its gauge completely full. The bar follows the top sensor alone, from 10 °C to the legend's maximum.
- Picture: `11-merge-base-and-head.jpg`
- Repair: use the mean of the two sensors, as the Stored tile does.

### 13. Not blocking: nothing tells the reader where the size scale stops
- Reader sees: 50 L and 200 L drawn equal, and 1500 L and 3000 L drawn equal. The printed litres prevent a wrong reading, but neither the legend nor the card's guide names the limits.
- Picture: `08-tank-sizes.jpg`
- Repair: one clause in the guide or the legend: "drawn to scale from 200 to 1000 L".

### 14. Not blocking: long names and fault values cross lines
- "Huonelämmönlähde" and "Raumwärmequelle" cross the house wall by up to 2.8 and 1.3 px (3.7 to 4.6 px on the merge base).
- A failed sensor's -127.3 °C covers the wall and the gauge of a 200 L tank by up to 2.4 px, and the minus sign sits on the wall. A five-digit kW figure leaves the heat pump.
- Picture: `03-taps-label-cut.jpg`, `07-alerts-and-fault-values.jpg`

## What held

- First look: a fresh reader with no design knowledge named the heat sources, the destination and the running parts for wood firing, for hot-water charging and for all pumps still.
- Text contrast: at least 4.56:1 light and 4.83:1 dark on every normal payload. The only lower values were a fault reading of 1023.4 °C lying on its gauge.
- Text size: 12.0 px or more at every width.
- Overlap: no text on text and no text on a pipe in the 144 main renders, impossible values aside; the exceptions with other lines are finding 14.
- Marks inside the tanks: coil 3.7:1 light and 4.1:1 dark; gauge filled against empty 4.1:1 and 4.5:1.
- Without colour: in grayscale and in red-green simulations, pumps, boiler and heat pump were still read correctly from filled or hollow symbols, dashes, arrowheads and words. Tank temperatures needed the numbers, which are there.
- Tank sizes, width by height in drawing units: 50 L and 200 L 72 x 79, 300 L 83 x 91, 750 L 112 x 123, 1500 L 123 x 136. The same for buffer, wood and hot-water tanks, in every plant.
- All pumps still: no dashes, no arrowheads, hollow symbols, "idle".
- Unwatched circulation pump: runs, marked "assumed" in the flow strip.
- Reduced motion: no animation, with dashes and arrowheads still drawn; without the preference only `pv-flow` runs.
- No console error in any render.

## Null control

- Planted label: one label moved 12 drawing units onto its pipe on three plants. Reported in 18 of 18 renders (2.3 to 6.0 px), and absent from the same renders unmoved. `12-planted-label.jpg`
- Merge base 733cc7fc7f: the same measurements ran on 120 renders. They report its smaller text (9.7 px) and its larger overlaps. `11-merge-base-and-head.jpg`
- The measurement reports the "M" on every valve as crossing the valve's lines, on both versions. That is a false alarm: the plate behind the letter covers them.

## Compared with the pull request's pictures

Set beside `volume-and-unwatched-pump.jpg` and `before-after_light_1280.jpg`, the layout, tank sizes, flow marks and provenance words agree with these renders. No difference beyond the sensor values fed in. The pictures' states include no cooling mode, no switched-off heat pump, no silent sensors and only Finnish besides English, which is where findings 1 to 4 lie.

## Notes

- The mixing valve has no visible name: "AB" over "Manual" says little to a home owner, and the name exists only as a hover title.
- "tee dot: junction · bridge: crossing" and "Δ = 0.00 kg/s" were not understood by the fresh reader.
- The series source reuses the wood boiler's picture, chimney included.

## Not looked at

- A real Home Assistant frontend, other themes, browsers other than Chromium, and touch or keyboard use.
- Contrast at 768 and 375 px, and contrast of the buttons above the tiles.
- The remaining layouts (`no_valve`, direct slab, slab shunt), the custom combi tank, and readings in °F or K.
- Animation as motion: only its computed style was read. The "fresh reader" was a separate model given pictures only, not a person.
- Code, tests and mutants, which the fix review covers. Finding 3 was not run on the merge base in Swedish, Norwegian and Danish.
