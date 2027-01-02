Fix review: merge 512df56888d5ffb882c6e9a288238815ca29b830

R13-CARD-HELPERS, delta review over the approved 4fca91e5d5025e: both commits read, 35a397450c2 and 512df56888d. It merges without conflict into main 4a56951fdb7.

## Run at this head by this seat
- card.mjs, features_surface.py, structure.py: pass. features_surface.py compares the card's CHANNEL_ACTIVE_KW with thermal_model's value and refuses a planted 0.1.
- archscore's clone_copies: 8 pairs at the approved head, 9 at 35a397450c2, 8 here; the budget's 16 holds. meanOf gives what the two written-out means gave.
- 400 pairs of draws (null, missing, empty, text, NaN, just under, at and over 0.05 and 0.1) agree with the rule of channel_heating_steps, read from the source.
- Draft slots and cost are right for: heating only, hot water only, a 0.4 kW floor shared 0.33/0.07, a missing key, a forecast sent as text, UTC times, plans starting a step apart, one sensor unavailable. Two zones, a bathroom floor and cooling publish one space_power; no own run of them. Combi and a circulation pump alone were not driven either.
- v12.0.0 publishes the two draws under the same names, by source; the delta changes no payload, so an old card with the new program reads what it read. Neither pairing was run.

## Mutants, one per changed rule
- 16 of 16 caught, in an extract of card.mjs holding the changed block. At 35a397450c2 three survived the whole card.mjs (hatched band, hot water's side of the tooltip, last and next run); 512df56888d adds a check for each.

## The four notes
- 1 and 2 resolved: each fault turns its own check red in the whole card.mjs (run at 35a397450c2). 3 resolved: caught in the extract. 4 resolved by reading: 8 px asked, 9 measured in Roboto; card_browser.mjs was not run again.

## Notes, none blocking
1. The typical power now averages in small shares: four quarters at 2 kW and four at 0.07 kW give 1.04 kW, before 2.0, so the editor prices an added slot lower. Carry: the next group on the slot editor.
2. Saving an edited plan now sends the small shares as slots, which the optimizer holds at the pump's least power; before, they were sent as off. It follows the plan's own slots. Carry: same group.
3. Draws are published to two decimals: 0.052 kW runs in the program and reads 0.05, idle, in the card. Carry: same group.

Docs: when a circuit counts as running in the slots, hatching and tooltip | 0.1 kW, 0.05 kW, hatch, hover, shared step, idle, both circuits | none (docs/dashboard-card.md, "Why a step is idle", already states this rule)
